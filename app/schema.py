"""Sample schema the assistant reasons about (demo data model, not real data)."""
SCHEMA={
 "customers":["customer_id","name","city","signup_date"],
 "orders":["order_id","customer_id","sku","quantity","unit_price_inr","order_date","status"],
 "products":["sku","product_name","category","price_inr"]}
def schema_text():
    return "\n".join(f"{t}({', '.join(cols)})" for t,cols in SCHEMA.items())
