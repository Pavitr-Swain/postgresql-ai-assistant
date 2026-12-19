"""FastAPI backend: POST /ask {question} -> generated SQL + reviewer verdict.
GET /review?sql=... reviews hand-written SQL. Nothing is executed against a
real database in demo mode."""
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from .generator import generate
from .reviewer import review, explain
from .schema import schema_text
app=FastAPI(title="PostgreSQL AI Assistant (prototype)")
class Ask(BaseModel): question: str
@app.get("/health")
def health(): return {"status":"ok","mode":"demo-rule-based unless LLM_API_KEY set"}
@app.get("/schema")
def schema(): return {"schema":schema_text()}
@app.post("/ask")
def ask(a:Ask):
    sql,mode=generate(a.question)
    return {"question":a.question,"mode":mode,"sql":sql,"explanation":explain(sql),"review":review(sql)}
@app.get("/review")
def review_sql(sql:str): return {"sql":sql,"explanation":explain(sql),"review":review(sql)}
@app.get("/",response_class=HTMLResponse)
def home():
    import pathlib; return pathlib.Path(__file__).with_name("ui.html").read_text()
