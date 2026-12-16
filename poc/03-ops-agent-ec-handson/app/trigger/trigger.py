"""アラームをきっかけに AWS Ops Agent の調査を始める（Lambda: ec-shop-investigation-trigger）。

CloudWatch アラーム → EventBridge → この Lambda → Ops Agent（CreateBacklogTask）。
両方の Agent Space に、同じタイトルと説明で調査を作る。
暴走を防ぐため、環境変数 ENABLED が "true" のときだけ動く。
"""
import hashlib
import json
import os

import boto3

CLIENT = boto3.client("devops-agent")
SPACE_IDS = [s for s in os.environ["AGENT_SPACE_IDS"].split(",") if s]


def handler(event, context):
    detail = event["detail"]
    alarm = detail["alarmName"]
    state = detail["state"]
    if os.environ.get("ENABLED") != "true":
        print(json.dumps({"level": "INFO", "message": "trigger disabled, skipped", "alarm": alarm}))
        return
    title = f"アラーム {alarm} が ALARM になりました"
    description = (
        f"CloudWatch アラーム {alarm} が {state['timestamp']} に ALARM になりました。\n"
        f"アラームの説明: {detail['configuration'].get('description', '')}\n"
        f"理由: {state.get('reason', '')}"
    )
    token = hashlib.sha256(f"{alarm}{state['timestamp']}".encode()).hexdigest()[:32]
    for space_id in SPACE_IDS:
        task = CLIENT.create_backlog_task(
            agentSpaceId=space_id, taskType="INVESTIGATION", priority="HIGH",
            title=title, description=description, clientToken=f"{token}-{space_id[:8]}",
        )["task"]
        print(json.dumps({"level": "INFO", "message": "investigation created", "agentSpaceId": space_id,
                          "taskId": task["taskId"], "executionId": task.get("executionId")}))
