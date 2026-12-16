"""ec-shop の共通処理（DynamoDB、メトリクス、ログ、HTML）。"""
import html
import json
import os
import time

import boto3

TABLE = boto3.resource("dynamodb").Table(os.environ["ORDERS_TABLE"])
NAMESPACE = "EcShop"


def log(level: str, message: str, **fields):
    """構造化ログ（JSON 1 行）を出す。"""
    print(json.dumps({"level": level, "message": message, **fields}, ensure_ascii=False))


def emit_metric(name: str, value: float = 1, unit: str = "Count", **dimensions):
    """CloudWatch Embedded Metric Format でカスタムメトリクスを出す。"""
    doc = {
        "_aws": {
            "Timestamp": int(time.time() * 1000),
            "CloudWatchMetrics": [{
                "Namespace": NAMESPACE,
                "Dimensions": [list(dimensions.keys())] if dimensions else [[]],
                "Metrics": [{"Name": name, "Unit": unit}],
            }],
        },
        name: value,
        **dimensions,
    }
    print(json.dumps(doc))


def page(title: str, body: str, status: int = 200) -> dict:
    """ec-shop の画面を HTML で返す。"""
    doc = f"""<!doctype html><html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)} | ec-shop</title>
<style>
body{{font-family:system-ui,-apple-system,"Hiragino Sans",sans-serif;margin:0;background:#faf7f2;color:#2b2b2b}}
header{{background:#3f6b3a;color:#fff;padding:14px 24px;font-weight:700;font-size:20px}}
header a{{color:#fff;text-decoration:none;margin-right:18px;font-size:14px;font-weight:400}}
main{{max-width:760px;margin:24px auto;padding:0 16px}}
.card{{background:#fff;border-radius:10px;padding:20px;box-shadow:0 1px 3px rgba(0,0,0,.08);margin-bottom:16px}}
button{{background:#3f6b3a;color:#fff;border:0;border-radius:8px;padding:12px 22px;font-size:16px;cursor:pointer}}
table{{width:100%;border-collapse:collapse}} td,th{{padding:8px;border-bottom:1px solid #eee;text-align:left;font-size:14px}}
.badge{{padding:3px 10px;border-radius:999px;font-size:12px;font-weight:700}}
.PENDING_PAYMENT{{background:#fff3cd;color:#8a6d00}} .CONFIRMED{{background:#d4edda;color:#1e6b33}}
label{{display:block;margin:10px 0 4px}} select{{padding:8px;font-size:15px}}
</style></head><body>
<header>🥬 ec-shop　<a href="./">注文する</a><a href="orders">注文履歴</a></header>
<main>{body}</main></body></html>"""
    return {"statusCode": status, "headers": {"Content-Type": "text/html; charset=utf-8"}, "body": doc}


def redirect(location: str) -> dict:
    return {"statusCode": 303, "headers": {"Location": location}, "body": ""}


def base_url(event: dict) -> str:
    ctx = event["requestContext"]
    return f"https://{ctx['domainName']}"
