"""Agent 1 - SQL Generator.

DEMO MODE (default): deterministic rule/template-based NL->SQL over the sample
schema. This is NOT an LLM and makes no claim to be one.
LLM MODE: set LLM_API_KEY (+ LLM_PROVIDER) and plug a provider into
`llm_generate()` - the reviewer/safety layer downstream stays identical."""
import os, re
CITIES=["hyderabad","bengaluru","mumbai","chennai","pune","delhi"]
def llm_generate(question, schema):  # pragma: no cover - integration point
    raise NotImplementedError("Set a provider implementation here; key via LLM_API_KEY env only.")
def generate(question):
    q=question.lower().strip()
    if os.getenv("LLM_API_KEY"):
        from .schema import schema_text
        return llm_generate(question, schema_text()), "llm"
    city=next((c for c in CITIES if c in q),None)
    limit_m=re.search(r"top\s+(\d+)",q); limit=int(limit_m.group(1)) if limit_m else 10
    if "revenue" in q and ("category" in q):
        sql=("SELECT p.category, ROUND(SUM(o.quantity*o.unit_price_inr),2) AS revenue_inr\n"
             "FROM orders o JOIN products p ON p.sku=o.sku\nGROUP BY p.category ORDER BY revenue_inr DESC;")
    elif "revenue" in q and ("city" in q or city):
        where=f"WHERE LOWER(c.city)='{city}'\n" if city else ""
        sql=("SELECT c.city, ROUND(SUM(o.quantity*o.unit_price_inr),2) AS revenue_inr\n"
             "FROM orders o JOIN customers c ON c.customer_id=o.customer_id\n"+where+
             "GROUP BY c.city ORDER BY revenue_inr DESC;")
    elif "top" in q and ("customer" in q):
        sql=(f"SELECT c.name, COUNT(*) AS orders, ROUND(SUM(o.quantity*o.unit_price_inr),2) AS spend_inr\n"
             f"FROM orders o JOIN customers c ON c.customer_id=o.customer_id\n"
             f"GROUP BY c.name ORDER BY spend_inr DESC LIMIT {limit};")
    elif "top" in q or "best" in q:
        sql=(f"SELECT p.product_name, SUM(o.quantity) AS units_sold\n"
             f"FROM orders o JOIN products p ON p.sku=o.sku\n"
             f"GROUP BY p.product_name ORDER BY units_sold DESC LIMIT {limit};")
    elif "repeat" in q:
        sql=("SELECT customer_id, COUNT(*) AS orders FROM orders\n"
             "GROUP BY customer_id HAVING COUNT(*)>1 ORDER BY orders DESC;")
    elif "count" in q and "customer" in q:
        sql="SELECT COUNT(*) AS customers FROM customers;"
    elif city:
        sql=f"SELECT customer_id, name, city, signup_date FROM customers WHERE LOWER(city)='{city}' LIMIT 50;"
    else:
        sql=("SELECT order_id, customer_id, sku, quantity, order_date, status\n"
             "FROM orders ORDER BY order_date DESC LIMIT 20;")
    return sql, "demo-rule-based"
