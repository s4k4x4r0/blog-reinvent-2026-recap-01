"""決済サービス「ExamplePay」の通知送信（Lambda: ec-shop-payment-notifier）。

署名付きの決済完了通知を ec-shop の Webhook に送る。2xx 以外が返ったら例外にして、
Lambda の非同期呼び出しの再試行で再送させる（実際の決済サービスの再送をまねる）。
"""
import hashlib
import hmac
import json
import os
import time
import urllib.error
import urllib.request

SECRET = os.environ["PROVIDER_SIGNING_SECRET"].encode()


class WebhookDeliveryError(Exception):
    pass


def handler(event, context):
    payload = json.dumps({
        "type": "payment.succeeded",
        "order_id": event["order_id"],
        "amount": event["amount"],
        "paid_at": int(time.time()),
    }).encode()
    ts = str(int(time.time()))
    sig = hmac.new(SECRET, ts.encode() + b"." + payload, hashlib.sha256).hexdigest()
    req = urllib.request.Request(event["webhook_url"], data=payload, method="POST", headers={
        "Content-Type": "application/json",
        "ExamplePay-Signature": f"t={ts},v1={sig}",
    })
    try:
        with urllib.request.urlopen(req, timeout=10) as res:
            status = res.status
    except urllib.error.HTTPError as e:
        status = e.code
    if 200 <= status < 300:
        print(json.dumps({"level": "INFO", "message": "webhook delivered", "orderId": event["order_id"], "status": status}))
        return {"status": status}
    print(json.dumps({"level": "ERROR", "message": "webhook delivery failed, will retry",
                      "orderId": event["order_id"], "status": status}))
    raise WebhookDeliveryError(f"webhook returned {status} for order {event['order_id']}")
