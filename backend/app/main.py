import json
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .config import FRONTEND_ORIGIN
from .database import init_db, connect
from .schemas import AnalyzeRequest, StatusUpdate
from .analyzer import analyse

app=FastAPI(title='CivicDesk AI API',version='1.0.0',description='AI-assisted civic report triage. Human review is required.')
app.add_middleware(CORSMiddleware,allow_origins=[FRONTEND_ORIGIN,'http://127.0.0.1:5173'],allow_credentials=True,allow_methods=['*'],allow_headers=['*'])
@app.on_event('startup')
def startup(): init_db()
@app.get('/api/health')
def health(): return {'status':'ok','service':'CivicDesk AI API'}
@app.post('/api/analyze')
async def analyze_report(payload:AnalyzeRequest):
    result=await analyse(payload.description.strip(),payload.location.strip()); created=datetime.now(timezone.utc).isoformat()
    with connect() as db:
        cur=db.execute('''INSERT INTO reports (description,location,reporter_name,category,urgency,severity_score,recommended_department,summary,reasoning,missing_information,suggested_next_steps,safety_note,analysis_mode,status,created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
        (payload.description.strip(),payload.location.strip(),payload.reporter_name,result['category'],result['urgency'],result['severity_score'],result['recommended_department'],result['summary'],result['reasoning'],json.dumps(result['missing_information']),json.dumps(result['suggested_next_steps']),result['safety_note'],result['analysis_mode'],'Needs review',created))
        db.commit(); rid=cur.lastrowid
    return {'id':rid,**result,'description':payload.description,'location':payload.location,'reporter_name':payload.reporter_name,'status':'Needs review','created_at':created}

def serialize(row):
    d=dict(row); d['missing_information']=json.loads(d['missing_information']); d['suggested_next_steps']=json.loads(d['suggested_next_steps']); return d
@app.get('/api/reports')
def reports():
    with connect() as db: rows=db.execute('SELECT * FROM reports ORDER BY id DESC LIMIT 100').fetchall()
    return [serialize(x) for x in rows]
@app.patch('/api/reports/{rid}/status')
def update_status(rid:int,payload:StatusUpdate):
    with connect() as db:
        cur=db.execute('UPDATE reports SET status=? WHERE id=?',(payload.status,rid)); db.commit()
        if not cur.rowcount: raise HTTPException(404,'Report not found')
        row=db.execute('SELECT * FROM reports WHERE id=?',(rid,)).fetchone()
    return serialize(row)
@app.get('/api/stats')
def stats():
    with connect() as db:
        total=db.execute('SELECT COUNT(*) FROM reports').fetchone()[0]
        cats=db.execute('SELECT category name,COUNT(*) count FROM reports GROUP BY category').fetchall()
        urg=db.execute('SELECT urgency name,COUNT(*) count FROM reports GROUP BY urgency').fetchall()
    return {'total':total,'by_category':[dict(x) for x in cats],'by_urgency':[dict(x) for x in urg]}
