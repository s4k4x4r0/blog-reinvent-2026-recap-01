"""定期実行のジョブ（Lambda: ec-shop-order-generator, ec-shop-pending-checker）。"""
import json
import os
import random
import time
import urllib.request

from boto3.dynamodb.conditions import Attr

from common import TABLE, emit_metric, log

STALE_SECONDS = int(os.environ.get("STALE_SECONDS", "180"))


def _post(url: str, body: dict) -> dict:
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=10) as res:
        return json.loads(res.read())


def generate_order(event, context):
    """お客様の注文と支払いをまねる。注文を作り、決済サービスで支払う。"""
    base = os.environ["API_BASE"]
    product = random.choice(["veg-box", "rice-5kg", "apple-box"])
    order = _post(f"{base}/api/orders", {"product_id": product, "payment_method": "card"})
    _post(f"{base}/provider/api/charge", {"order_id": order["orderId"], "amount": order["amount"]})
    log("INFO", "generated order", orderId=order["orderId"])


def check_pending(event, context):
    """一定時間以上「決済待ち」のままの注文を数えて、メトリクスに出す。"""
    cutoff = int(time.time()) - STALE_SECONDS
    resp = TABLE.scan(FilterExpression=Attr("status").eq("PENDING_PAYMENT") & Attr("createdAt").lt(cutoff))
    count = len(resp["Items"])
    emit_metric("StalePendingOrders", count)
    log("INFO", "stale pending orders counted", count=count, staleSeconds=STALE_SECONDS)
