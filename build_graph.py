"""Import one frozen OSDB challenge graph into a fresh Neo4j database."""
import argparse
import base64
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from itertools import islice
from pathlib import Path
from helpers.osdb_record_layer import extend_nodes

HERE = Path(__file__).resolve().parent

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def source_bytes(raw_root, layer, filename, expected, supplement):
    path = raw_root / layer / filename
    if path.is_file():
        data = path.read_bytes()
    elif layer == 'repos_GH_CoRE_ref_node_agg' and supplement:
        with zipfile.ZipFile(supplement) as z:
            data = z.read(layer + '/' + filename)
    else:
        raise FileNotFoundError(path)
    if digest(data) != expected:
        data = data.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')
    if digest(data) != expected:
        raise ValueError('Source digest mismatch: ' + filename)
    return data

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for flag in ['graph','raw','questions']:
        p.add_argument('--'+flag,required=True)
    p.add_argument('--supplement')
    p.add_argument('--url',default='http://localhost:7474')
    p.add_argument('--verify-id')
    p.add_argument('--scoring')
    a=p.parse_args()
    if bool(a.verify_id)!=bool(a.scoring):
        p.error('--verify-id and --scoring go together')
    with zipfile.ZipFile(a.questions) as z:
        graphs={r['graph']:r for r in map(json.loads,z.open('graph_sources.jsonl'))}
    graph=graphs[a.graph]
    gold=None
    if a.verify_id:
        with zipfile.ZipFile(a.scoring) as z:
            gold=next(r for r in map(json.loads,z.open('references.jsonl')) if r['id']==a.verify_id)
        if (gold['graph'],gold['snapshot'])!=(a.graph,graph['snapshot']):
            raise ValueError('Verification question belongs to another snapshot')
    def query(statement,params=None):
        req=urllib.request.Request(a.url.rstrip('/')+'/db/neo4j/tx/commit',data=json.dumps(
            {'statements':[{'statement':statement,'parameters':params or {}}]}).encode(),headers={'Content-Type':'application/json'})
        if os.environ.get('NEO4J_PASSWORD'):
            auth=os.environ.get('NEO4J_USER','neo4j')+':'+os.environ['NEO4J_PASSWORD']
            req.add_header('Authorization','Basic '+base64.b64encode(auth.encode()).decode())
        with urllib.request.urlopen(req,timeout=300) as response: obj=json.load(response)
        if obj['errors']:raise RuntimeError(obj['errors'])
        return obj['results'][0]
    if query('MATCH (n) RETURN count(n)')['data'][0]['row']!=[0]:
        raise RuntimeError('A new empty database is required')
    def batches(iterator):
        while batch:=list(islice(iterator,1000)):yield batch
    def name(label):return '`'+label.replace('`','``')+'`'
    csv.field_size_limit(100_000_000)
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)
        if 'pair_definition' in graph:
            spec=graph['pair_definition'];count=0
            files=[]
            for repo in spec['repositories']:
                filename=repo['name'].replace('/','_')+'_2023.csv'
                hits=[f for f in (Path(a.raw)/'repos_GH_CoRE').glob('*_2023.csv') if f.name.casefold()==filename.casefold()]
                if len(hits)!=1:raise ValueError('Missing or ambiguous source: '+filename)
                raw=source_bytes(Path(a.raw),'repos_GH_CoRE',hits[0].name,repo['sha'],None)
                path=work/(repo['id']+'.csv');path.write_bytes(raw);files.append((repo,path))
            for repo,path in files:
                with path.open(encoding='utf-8-sig',newline='') as stream:
                    def rows():
                        for i,r in enumerate(csv.DictReader(stream)):
                            if '2023-01-01'<=r['event_time']<'2024-01-01':
                                item={k:r[k] or '' for k in spec['fields'] if k not in ('record_id','source_repo_id')}
                                yield dict(item,record_id=repo['id']+'/'+str(i),source_repo_id=repo['id'])
                    for batch in batches(rows()):
                        query('UNWIND $rows AS row CREATE (n:OSDBRawRecord) SET n=row',{'rows':batch});count+=len(batch)
            for idx,prop in [('pair_items','src_entity_id'),('pair_roles','relation_label_repr')]:
                query(f'CREATE INDEX {idx} IF NOT EXISTS FOR (n:OSDBRawRecord) ON (n.source_repo_id,n.{prop})')
            query('CALL db.awaitIndexes()');counts=[count,0]
        else:
            pin=json.loads((HERE/'projection_pins.json').read_bytes())[a.graph]
            if pin['snapshot']!=graph['snapshot']:raise ValueError('Snapshot mismatch')
            s,=graph['sources']
            path=work/'source.csv';path.write_bytes(source_bytes(Path(a.raw),s['layer'],s['filename'],s['sha256'],a.supplement))
            subprocess.run([sys.executable,str(HERE/'project.py'),'--csv',str(path),'--out',str(work/'projection')],check=True)
            export=work/'projection/execution_csv'; nodes=work/'nodes.csv';edges=export/'edges.csv'
            extend_nodes(path,s['sha256'],export/'nodes.csv',nodes)
            for f in (nodes,edges):
                if digest(f.read_bytes())!=pin['csv'][f.name]:raise ValueError('Projection mismatch: '+f.name)
            query('CREATE CONSTRAINT osdb_uid IF NOT EXISTS FOR (n:OSDBNode) REQUIRE n.__uid IS UNIQUE')
            for f in (nodes,edges):
                with f.open(encoding='utf-8-sig',newline='') as stream:
                    for batch in batches(csv.DictReader(stream)):
                        grouped={}
                        for r in batch:
                            props=json.loads(r['properties_json'])
                            if f==nodes:
                                stmt='UNWIND $rows AS r CREATE (n:OSDBNode:'+name(r['label'])+') SET n=r.props SET n.__uid=r.uid'
                                item=dict(props=props,uid=r['node_uid'])
                            else:
                                stmt='UNWIND $rows AS r MATCH (s:OSDBNode {__uid:r.s}),(t:OSDBNode {__uid:r.t}) CREATE (s)-[e:'+name(r['native_rel_type'])+']->(t) SET e=r.props'
                                item=dict(props=props,s=r['source_node_uid'],t=r['target_node_uid'])
                            grouped.setdefault(stmt,[]).append(item)
                        for stmt,rows in grouped.items():query(stmt,{'rows':rows})
            counts=pin['counts']
    actual=[query(stmt)['data'][0]['row'][0] for stmt in ['MATCH (n) RETURN count(n)','MATCH ()-[r]->() RETURN count(r)']]
    if actual!=counts:raise RuntimeError(('Graph counts mismatch',actual,counts))
    if gold:
        result=query(gold['reference_query'],gold['parameters'])
        projected=[r['row'] for r in result['data']]
        if result['columns']!=gold['columns'] or json.dumps(projected,sort_keys=True)!=json.dumps(gold['rows'],sort_keys=True):
            raise ValueError('Reference answer mismatch')
    print(json.dumps(dict(graph=a.graph,snapshot=graph['snapshot'],nodes=actual[0],edges=actual[1],verified_question=a.verify_id)))
if __name__=='__main__':main()
