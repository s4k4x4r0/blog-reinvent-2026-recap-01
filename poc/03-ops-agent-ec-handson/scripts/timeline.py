"""results/<name>.json と .records.json から、試行の主な数値と時系列を出す。"""
import json
import sys
from datetime import datetime

T = datetime.fromisoformat
for name in sys.argv[1:]:
    d = json.load(open(f"results/{name}.json"))
    recs = json.load(open(f"results/{name}.records.json"))
    t0 = T(d["createdAt"])
    print(f"== {name}: 調査時間 {d['taskDurationSec']}s, ツール {d['toolCalls']} 回, コンテキスト最大 {d['maxContextUtilizationPct']}%, "
          f"skill 読込 {any('内容が返った' in s for s in d['skillsRead'])}")
    for r in recs:
        if r["recordType"] in ("finding", "preliminary_mitigation_summary", "mitigation_summary", "investigation_summary"):
            c = r["content"]
            c = json.loads(c) if isinstance(c, str) else c
            title = c.get("title") or (c.get("mitigation_summary") or {}).get("action", "") or r["recordType"]
            print(f"  {int((T(r['createdAt']) - t0).total_seconds()):4d}s {r['recordType']}: {str(title)[:150]}")
