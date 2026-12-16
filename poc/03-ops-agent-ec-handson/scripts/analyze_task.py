"""Ops Agent の調査（backlog task）の記録を集計する。

使い方: python3 scripts/analyze_task.py <agent-space-id> <task-id> [出力先 JSON]
集計するもの: 調査時間、ツール呼び出し回数、コンテキストの使用率の最大値、
読み込んだ skill、最初の仮説までのステップ、結論の文章。
アカウント ID は <ACCOUNT_ID> に置き換えて保存する（記事に載せるため）。
"""
import json
import os
import re
import subprocess
import sys
from datetime import datetime


def aws(*args):
    out = subprocess.run(["aws", "devops-agent", *args, "--output", "json"], check=True, capture_output=True, text=True).stdout
    return json.loads(out)


def mask(text: str) -> str:
    text = re.sub(r"\b\d{12}\b", "<ACCOUNT_ID>", text)
    text = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}", "<EMAIL>", text)
    # 環境変数 MASK_EXTRA（カンマ区切り）に書いた値（API の ID、Agent Space の ID など）も伏せる
    for i, v in enumerate(x for x in os.environ.get("MASK_EXTRA", "").split(",") if x):
        text = text.replace(v, f"<ID_{i}>")
    return text


def mask_obj(o):
    """JSON の値（文字列）ごとにマスクする。エスケープ文字を壊さないため。"""
    if isinstance(o, str):
        if o[:1] in "{[":
            try:
                return json.dumps(mask_obj(json.loads(o)), ensure_ascii=False)
            except ValueError:
                pass
        return mask(o)
    if isinstance(o, list):
        return [mask_obj(x) for x in o]
    if isinstance(o, dict):
        return {k: mask_obj(v) for k, v in o.items()}
    return o


def ts(s):
    return datetime.fromisoformat(s)


def main():
    space, task_id = sys.argv[1], sys.argv[2]
    task = aws("get-backlog-task", "--agent-space-id", space, "--task-id", task_id)["task"]
    execs = aws("list-executions", "--agent-space-id", space, "--task-id", task_id)["executions"]
    records = []
    for e in execs:
        recs = aws("list-journal-records", "--agent-space-id", space, "--execution-id", e["executionId"])["records"]
        for r in recs:
            r["_execution"] = e["executionId"]
            r["_subtask"] = e.get("agentSubTask")
        records += recs
    records.sort(key=lambda r: r["createdAt"])

    tool_calls, tools, skills_read, max_ctx = 0, [], set(), 0.0
    for r in records:
        c = r.get("content")
        if isinstance(c, str):
            try:
                c = json.loads(c)
            except Exception:
                c = {}
        if r["recordType"] == "message" and c.get("role") == "assistant":
            for part in c.get("content", []):
                if "toolUse" in part or part.get("type") == "tool_use":
                    tu = part.get("toolUse", part)
                    tool_calls += 1
                    inp = tu.get("input", {})
                    op = f"{inp.get('service_name')}.{inp.get('operation_name')}" if inp.get("service_name") else tu.get("tool_name")
                    tools.append(op)
                    if "SKILL.md" in json.dumps(tu.get("input", {})):
                        skills_read.add(json.dumps(tu.get("input"))[:120])
        if r["recordType"] == "utilization":
            u = c.get("data", {}).get("context_window", {}).get("utilization", 0)
            max_ctx = max(max_ctx, u)
        if r["recordType"] == "message" and c.get("role") == "user":
            if "name: checkout-payment-stall" in json.dumps(c, ensure_ascii=False):
                skills_read.add("checkout-payment-stall (SKILL.md の内容が返った)")
    result = [json.loads(r["content"]) if isinstance(r["content"], str) and r["content"].startswith("{") else r["content"]
              for r in records if r["recordType"] == "investigation_result"]
    summary = {
        "taskId": task_id,
        "title": task["title"],
        "status": task["status"],
        "createdAt": task["createdAt"],
        "updatedAt": task["updatedAt"],
        "taskDurationSec": round((ts(task["updatedAt"]) - ts(task["createdAt"])).total_seconds()),
        "executions": [{"id": e["executionId"], "subTask": e.get("agentSubTask"), "status": e.get("executionStatus"),
                        "durationSec": round((ts(e["updatedAt"]) - ts(e["createdAt"])).total_seconds())} for e in execs],
        "toolCalls": tool_calls,
        "tools": tools,
        "maxContextUtilizationPct": max_ctx,
        "skillsRead": sorted(skills_read),
        "recordTypes": {t: sum(1 for r in records if r["recordType"] == t) for t in sorted({r["recordType"] for r in records})},
        "result": result,
    }
    text = json.dumps(mask_obj(summary), ensure_ascii=False, indent=2)
    print(text)
    if len(sys.argv) > 3:
        open(sys.argv[3], "w").write(text)
        open(sys.argv[3].replace(".json", ".records.json"), "w").write(json.dumps(mask_obj(records), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
