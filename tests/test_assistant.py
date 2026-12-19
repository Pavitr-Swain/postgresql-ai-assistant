import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__),".."))
from app.generator import generate
from app.reviewer import review
def test_generate_revenue_by_category():
    sql,mode=generate("show revenue by category")
    assert mode=="demo-rule-based" and "GROUP BY p.category" in sql
def test_generate_city_filter():
    sql,_=generate("customers in Hyderabad"); assert "hyderabad" in sql
def test_reviewer_blocks_drop():
    r=review("DROP TABLE orders;"); assert r["blocked"] and r["verdict"]=="BLOCKED"
def test_reviewer_blocks_delete_without_where():
    assert review("DELETE FROM orders")["blocked"]
def test_reviewer_warns_select_star_and_no_limit():
    r=review("SELECT * FROM orders")
    rules={f["rule"] for f in r["findings"]}; assert "select-star" in rules and "no-limit" in rules
def test_reviewer_approves_clean_query():
    r=review("SELECT order_id FROM orders WHERE status='paid' LIMIT 10")
    assert not r["blocked"] and r["verdict"]=="APPROVED"
def test_reviewer_blocks_injection():
    assert review("SELECT * FROM users WHERE id=1 OR 1=1")["blocked"]
def test_api_ask():
    from fastapi.testclient import TestClient
    from app.main import app
    c=TestClient(app); d=c.post("/ask",json={"question":"top 5 customers"}).json()
    assert "LIMIT 5" in d["sql"] and d["review"]["verdict"].startswith("APPROVED")
    assert c.get("/health").json()["status"]=="ok"
