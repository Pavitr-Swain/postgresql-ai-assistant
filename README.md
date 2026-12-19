# PostgreSQL AI Assistant (Prototype)

A two-agent SQL assistant for PostgreSQL-style schemas:

1. **SQL Generator** — turns a natural-language question into SQL.
2. **SQL Reviewer** — a safety/quality gate that statically analyses *any* SQL
   (generated or hand-written) before it could ever run.

> **Honest status: prototype.** Demo mode is deterministic and rule-based over
> a sample schema — it is **not** an LLM and does not claim to be. The code is
> structured so an LLM provider plugs into `app/generator.py:llm_generate()`
> via an `LLM_API_KEY` environment variable (never committed). The reviewer
> layer is provider-independent and is the point of the design: **generated
> SQL is never trusted; destructive SQL is blocked, never auto-executed.**
> Personal project by [Pavitr Kumar Swain](https://github.com/Pavitr-Swain).

**Live demo (static, rule-based):** https://postgresql-ai-assistant-demo.vercel.app

## Architecture

```mermaid
flowchart LR
  U[User question] --> G[Agent 1: SQL Generator<br/>demo rules / LLM plug-in]
  G --> R{Agent 2: SQL Reviewer<br/>static safety analysis}
  R -- BLOCKED --> X[Rejected with reasons]
  R -- APPROVED --> E[Explanation + SQL<br/>human runs it]
```

## Safety design (reviewer rules)

| Rule | Action |
|---|---|
| `DROP/TRUNCATE/ALTER/GRANT/CREATE` | **Block** |
| `UPDATE/DELETE` without `WHERE` | **Block** |
| Injection patterns (`OR 1=1`, `UNION SELECT`, stacked queries) | **Block** |
| `SELECT *`, missing `LIMIT`, `JOIN` without `ON` | Warn |
| `LOWER(col)=` filter | Index hint |

## Run it

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload     # UI at http://127.0.0.1:8000
pytest -q                          # tests
```

Try: `revenue by category`, `top 5 customers`, `customers in Hyderabad`,
or review hand-written SQL: `GET /review?sql=DELETE FROM orders` → BLOCKED.

## Roadmap

Real LLM provider behind the same reviewer, read-only DB role + `EXPLAIN`
preview, schema introspection from `information_schema`, audit log.
