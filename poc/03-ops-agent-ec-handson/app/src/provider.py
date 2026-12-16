"""外部の決済サービス「ExamplePay」をまねたモック（Lambda: ec-shop-payment-provider）。

支払い画面を表示し、支払いが済んだら決済完了の通知を非同期で送る（ec-shop-payment-notifier を呼ぶ）。
"""
import base64
import html
import json
import os
import urllib.parse

import boto3

LAMBDA = boto3.client("lambda")
NOTIFIER = os.environ["NOTIFIER_FUNCTION"]


def notify(event: dict, order_id: str, amount: int):
    # 加盟店（ec-shop）が登録した Webhook の URL。モックでは同じ API のパスを使う
    webhook_url = f"https://{event['requestContext']['domainName']}/webhooks/payment"
    LAMBDA.invoke(FunctionName=NOTIFIER, InvocationType="Event",
                  Payload=json.dumps({"order_id": order_id, "amount": amount, "webhook_url": webhook_url}).encode())
    print(json.dumps({"level": "INFO", "message": "payment captured", "orderId": order_id, "amount": amount}))


def pay_page(q: dict) -> dict:
    order_id = html.escape(q.get("order_id", ""))
    amount = int(q.get("amount", "0"))
    return_url = html.escape(q.get("return_url", ""))
    doc = f"""<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ExamplePay お支払い</title><style>
body{{font-family:system-ui,sans-serif;background:#eef1f7;margin:0}} .box{{max-width:420px;margin:48px auto;background:#fff;border-radius:12px;padding:28px;box-shadow:0 2px 8px rgba(0,0,0,.1)}}
h1{{color:#2c4a9a;font-size:22px;margin:0 0 4px}} .amt{{font-size:28px;font-weight:700;margin:18px 0}} input{{width:100%;padding:10px;margin:6px 0 12px;box-sizing:border-box;border:1px solid #ccd;border-radius:6px}}
button{{width:100%;background:#2c4a9a;color:#fff;border:0;border-radius:8px;padding:14px;font-size:16px}} .note{{font-size:12px;color:#888;margin-top:14px}}
</style></head><body><div class="box"><h1>ExamplePay</h1><div style="color:#888;font-size:13px">ec-shop へのお支払い（デモ用のモック）</div>
<div class="amt">{amount:,} 円</div>
<form method="post" action="pay"><input type="hidden" name="order_id" value="{order_id}"><input type="hidden" name="amount" value="{amount}">
<input type="hidden" name="return_url" value="{return_url}">
<label>カード番号</label><input value="4242 4242 4242 4242" readonly><button type="submit">支払う</button></form>
<div class="note">これはデモ用の決済画面です。実際の決済は行われません。</div></div></body></html>"""
    return {"statusCode": 200, "headers": {"Content-Type": "text/html; charset=utf-8"}, "body": doc}


def handler(event, context):
    method = event["requestContext"]["http"]["method"]
    path = event["rawPath"]
    if method == "GET" and path == "/provider/pay":
        return pay_page(event.get("queryStringParameters") or {})
    if method == "POST" and path == "/provider/pay":
        raw = event.get("body") or ""
        if event.get("isBase64Encoded"):
            raw = base64.b64decode(raw).decode()
        f = {k: v[0] for k, v in urllib.parse.parse_qs(raw).items()}
        notify(event, f["order_id"], int(f["amount"]))
        return {"statusCode": 303, "headers": {"Location": f["return_url"]}, "body": ""}
    if method == "POST" and path == "/provider/api/charge":
        body = json.loads(event.get("body") or "{}")
        notify(event, body["order_id"], int(body["amount"]))
        return {"statusCode": 202, "body": json.dumps({"status": "captured"})}
    return {"statusCode": 404, "body": "not found"}
