"""決済完了通知の受け口（Lambda: ec-shop-payment-webhook）。

ExamplePay の署名を検証し、正しければ注文を確定（CONFIRMED）にする。
署名が合わない通知は不正なものとして扱い、どの注文にも結びつけずに 401 を返す。
"""
import base64
import hashlib
import hmac
import json
import os
import time

from botocore.exceptions import ClientError

from common import TABLE, emit_metric, log

SECRET = os.environ["WEBHOOK_SIGNING_SECRET"].encode()
TOLERANCE_SECONDS = 300


def reject(reason: str, status: int = 401, **fields):
    log("WARN", "webhook rejected", reason=reason, **fields)
    emit_metric("WebhookRejected", Reason=reason)
    return {"statusCode": status, "body": json.dumps({"error": reason})}


def handler(event, context):
    raw = event.get("body") or ""
    if event.get("isBase64Encoded"):
        raw = base64.b64decode(raw).decode()
    header = (event.get("headers") or {}).get("examplepay-signature", "")
    parts = dict(p.split("=", 1) for p in header.split(",") if "=" in p)
    ts, sig = parts.get("t"), parts.get("v1")
    if not ts or not sig:
        return reject("missing_signature", 400)
    if abs(time.time() - int(ts)) > TOLERANCE_SECONDS:
        return reject("timestamp_out_of_tolerance")
    expected = hmac.new(SECRET, ts.encode() + b"." + raw.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, sig):
        return reject("invalid_signature")

    body = json.loads(raw)
    order_id = body["order_id"]
    try:
        TABLE.update_item(
            Key={"orderId": order_id},
            UpdateExpression="SET #s = :c, confirmedAt = :t",
            ConditionExpression="attribute_exists(orderId) AND #s = :p",
            ExpressionAttributeNames={"#s": "status"},
            ExpressionAttributeValues={":c": "CONFIRMED", ":p": "PENDING_PAYMENT", ":t": int(time.time())},
        )
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            log("INFO", "order already confirmed or unknown", orderId=order_id)
            return {"statusCode": 200, "body": json.dumps({"result": "ignored"})}
        raise
    emit_metric("OrdersConfirmed")
    log("INFO", "order confirmed", orderId=order_id)
    return {"statusCode": 200, "body": json.dumps({"result": "confirmed"})}
