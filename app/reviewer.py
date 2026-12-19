"""Agent 2 - SQL Reviewer: static safety + quality analysis. Runs on ANY SQL,
generated or hand-written. Destructive statements are BLOCKED, never executed."""
import re
DESTRUCTIVE=["drop","truncate","alter","grant","revoke","create"]
def review(sql):
    s=" "+re.sub(r"--.*","",sql.lower())+" "
    findings=[]; blocked=False
    first=s.strip().split()[0] if s.strip() else ""
    for kw in DESTRUCTIVE:
        if re.search(rf"\b{kw}\b",s):
            findings.append({"level":"block","rule":f"destructive:{kw}",
              "message":f"{kw.upper()} is blocked. Schema/permission changes never run through an assistant."}); blocked=True
    if first in ("delete","update") and " where " not in s:
        findings.append({"level":"block","rule":"missing-where",
          "message":f"{first.upper()} without WHERE would affect every row. Blocked."}); blocked=True
    if first=="delete":
        findings.append({"level":"warn","rule":"delete-review",
          "message":"DELETE via assistant requires human approval + a SELECT preview of affected rows first."})
    if "select *" in s:
        findings.append({"level":"warn","rule":"select-star",
          "message":"SELECT * pulls unnecessary columns; list columns explicitly."})
    if first=="select" and " limit " not in s and "count(" not in s and "group by" not in s:
        findings.append({"level":"warn","rule":"no-limit",
          "message":"No LIMIT: add one to avoid unbounded result sets."})
    if re.search(r"\bjoin\b",s) and " on " not in s:
        findings.append({"level":"warn","rule":"join-without-on",
          "message":"JOIN without ON risks a cartesian product."})
    if " or 1=1" in s or "'; " in s or " union select" in s:
        findings.append({"level":"block","rule":"injection-pattern",
          "message":"Suspicious injection pattern detected. Blocked."}); blocked=True
    if first=="select" and " where " in s and "lower(" in s:
        findings.append({"level":"info","rule":"index-hint",
          "message":"LOWER(col)=... cannot use a plain index; consider a functional index or citext."})
    if not findings:
        findings.append({"level":"ok","rule":"clean","message":"No safety or quality issues found."})
    return {"blocked":blocked,"findings":findings,
            "verdict":"BLOCKED" if blocked else ("APPROVED_WITH_WARNINGS" if any(f["level"]=="warn" for f in findings) else "APPROVED")}
def explain(sql):
    first=sql.strip().lower().split()[0] if sql.strip() else ""
    tables=re.findall(r"(?:from|join)\s+(\w+)",sql.lower())
    return (f"This is a {first.upper()} statement touching: {', '.join(dict.fromkeys(tables)) or 'no tables'}. "
            "It is reviewed for safety before any execution; destructive SQL is never auto-run.")
