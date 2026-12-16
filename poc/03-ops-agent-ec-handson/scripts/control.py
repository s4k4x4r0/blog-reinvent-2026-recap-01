"""試行の操作をまとめたスクリプト。

使い方:
  python3 scripts/control.py status            # アラーム、滞留数、注文の状態
  python3 scripts/control.py trigger on|off    # 調査の自動起動のスイッチ
  python3 scripts/control.py break             # 障害を起こす（受け口の鍵を誤った値に変える）
  python3 scripts/control.py fix               # 鍵を元に戻す
  python3 scripts/control.py reconcile         # 再送の期限を過ぎて残った決済待ちを照合して確定にする
  python3 scripts/control.py tasks             # 両スペースの調査の一覧
"""
import json
import subprocess
import sys
import time

import boto3

lam = boto3.client("lambda")
cw = boto3.client("cloudwatch")
ddb = boto3.resource("dynamodb").Table("ec-shop-orders")
GOOD = "whsec_demo_dummy_0123456789abcdef"
BAD = "whsec_demo_dummy_rotated_but_not_shared"


def set_env(fn: str, **updates):
    env = lam.get_function_configuration(FunctionName=fn)["Environment"]["Variables"]
    env.update(updates)
    lam.update_function_configuration(FunctionName=fn, Environment={"Variables": env})
    lam.get_waiter("function_updated_v2").wait(FunctionName=fn)
    print(f"{fn}: {', '.join(updates)} updated at {time.strftime('%H:%M:%S', time.gmtime())} UTC")


def spaces():
    out = boto3.client("cloudformation").describe_stacks(StackName="ec-shop-ops-agent")["Stacks"][0]["Outputs"]
    return {o["OutputKey"]: o["OutputValue"] for o in out}


def main():
    cmd = sys.argv[1]
    if cmd == "status":
        a = cw.describe_alarms(AlarmNamePrefix="ec-shop")["MetricAlarms"]
        for x in a:
            print(x["AlarmName"], x["StateValue"], x["StateUpdatedTimestamp"].strftime("%H:%M:%S"))
        items = ddb.scan()["Items"]
        now = time.time()
        pend = [o for o in items if o["status"] == "PENDING_PAYMENT"]
        print(f"orders={len(items)} pending={len(pend)} stale(>180s)={sum(1 for o in pend if now - int(o['createdAt']) > 180)}")
        print("trigger ENABLED =", lam.get_function_configuration(FunctionName="ec-shop-investigation-trigger")["Environment"]["Variables"]["ENABLED"])
    elif cmd == "trigger":
        set_env("ec-shop-investigation-trigger", ENABLED="true" if sys.argv[2] == "on" else "false")
    elif cmd == "break":
        set_env("ec-shop-payment-webhook", WEBHOOK_SIGNING_SECRET=BAD)
    elif cmd == "fix":
        set_env("ec-shop-payment-webhook", WEBHOOK_SIGNING_SECRET=GOOD)
    elif cmd == "reconcile":
        n = 0
        for o in ddb.scan()["Items"]:
            if o["status"] == "PENDING_PAYMENT" and time.time() - int(o["createdAt"]) > 180:
                ddb.update_item(Key={"orderId": o["orderId"]}, UpdateExpression="SET #s=:c, reconciled=:t",
                                ExpressionAttributeNames={"#s": "status"},
                                ExpressionAttributeValues={":c": "CONFIRMED", ":t": True})
                n += 1
        print(f"reconciled {n} orders")
    elif cmd == "tasks":
        for k, sid in spaces().items():
            out = subprocess.run(["aws", "devops-agent", "list-backlog-tasks", "--agent-space-id", sid, "--output", "json"],
                                 capture_output=True, text=True, check=True).stdout
            for t in json.loads(out).get("tasks", []):
                print(k, t["taskId"], t["status"], t["createdAt"], t["title"][:60])


if __name__ == "__main__":
    main()
