"""Offline browser-test transport: real FastAPI routes over stdio, not a mock API."""
import base64
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import app
from fastapi.testclient import TestClient
app.DB=str(Path(__file__).resolve().parents[1]/'test-results/browser.sqlite3')
client=TestClient(app.app,base_url='http://127.0.0.1:8000')
for line in sys.stdin:
    try:
        data=json.loads(line)
        r=client.request(data['method'],data['path'],headers=data.get('headers'),content=data.get('body'))
        print(json.dumps({'id':data['id'],'status':r.status_code,'headers':dict(r.headers),'body':base64.b64encode(r.content).decode()}),flush=True)
    except Exception as e:
        print(json.dumps({'id':data.get('id'),'status':500,'headers':{'content-type':'application/json'},'body':base64.b64encode(json.dumps({'detail':str(e)}).encode()).decode()}),flush=True)
