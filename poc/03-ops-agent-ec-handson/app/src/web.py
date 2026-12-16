"""ec-shop の画面と注文 API（Lambda: ec-shop-web）。"""
import base64
import html
import json
import time
import urllib.parse
import uuid
from decimal import Decimal

from boto3.dynamodb.conditions import Attr

from common import TABLE, base_url, emit_metric, log, page, redirect

PRODUCTS = {
    "veg-box": ("旬の野菜セット", 2980),
    "rice-5kg": ("新米 5kg", 3480),
    "apple-box": ("りんご 3kg", 2580),
}
PAYMENT_METHODS = {"card": "クレジットカード", "konbini": "コンビニ払い", "deferred": "後払い"}
STATUS_LABEL = {"PENDING_PAYMENT": "決済待ち", "CONFIRMED": "確定"}


def create_order(product_id: str, payment_method: str, source: str) -> dict:
    name, price = PRODUCTS[product_id]
    order = {
        "orderId": uuid.uuid4().hex[:12],
        "productId": product_id,
        "productName": name,
        "amount": price,
        "paymentMethod": payment_method,
        "status": "PENDING_PAYMENT",
        "createdAt": int(time.time()),
        "source": source,
    }
    TABLE.put_item(Item=order)
    emit_metric("OrdersCreated", PaymentMethod=payment_method)
    log("INFO", "order created", orderId=order["orderId"], paymentMethod=payment_method, amount=price)
    return order


def pay_url(event: dict, order: dict) -> str:
    q = urllib.parse.urlencode({
        "order_id": order["orderId"],
        "amount": order["amount"],
        "return_url": f"{base_url(event)}/orders/{order['orderId']}/complete",
    })
    return f"{base_url(event)}/provider/pay?{q}"


def form_body(event: dict) -> dict:
    raw = event.get("body") or ""
    if event.get("isBase64Encoded"):
        raw = base64.b64decode(raw).decode()
    return {k: v[0] for k, v in urllib.parse.parse_qs(raw).items()}


def order_page() -> dict:
    options = "".join(f'<option value="{k}">{n}（{p:,} 円）</option>' for k, (n, p) in PRODUCTS.items())
    methods = "".join(f'<option value="{k}">{n}</option>' for k, n in PAYMENT_METHODS.items())
    body = f"""<div class="card"><h2>ご注文</h2>
<form method="post" action="checkout">
<label>商品</label><select name="product_id">{options}</select>
<label>お支払い方法</label><select name="payment_method">{methods}</select>
<p><button type="submit">注文する（決済画面へ）</button></p></form>
<p style="font-size:13px;color:#777">お支払いは決済サービス「ExamplePay」の画面で行います。</p></div>"""
    return page("ご注文", body)


def orders_page() -> dict:
    items = TABLE.scan(Limit=500)["Items"]
    items.sort(key=lambda o: o["createdAt"], reverse=True)
    rows = "".join(
        f"<tr><td>{time.strftime('%m/%d %H:%M', time.localtime(int(o['createdAt']) + 9 * 3600))}</td>"
        f"<td>{html.escape(o['productName'])}</td><td>{int(o['amount']):,} 円</td>"
        f"<td>{PAYMENT_METHODS.get(o['paymentMethod'], o['paymentMethod'])}</td>"
        f"<td><span class='badge {o['status']}'>{STATUS_LABEL.get(o['status'], o['status'])}</span></td></tr>"
        for o in items[:20]
    )
    body = f"""<div class="card"><h2>注文履歴</h2><table><tr><th>注文日時</th><th>商品</th><th>金額</th><th>お支払い</th><th>状態</th></tr>{rows}</table></div>"""
    return page("注文履歴", body)


def complete_page(order_id: str) -> dict:
    o = TABLE.get_item(Key={"orderId": order_id}).get("Item")
    if not o:
        return page("見つかりません", "<div class='card'>注文が見つかりません。</div>", 404)
    status = STATUS_LABEL.get(o["status"], o["status"])
    body = f"""<div class="card"><h2>ご注文ありがとうございます</h2>
<p>注文番号：{o['orderId']}</p><p>{html.escape(o['productName'])}　{int(o['amount']):,} 円</p>
<p>注文の状態：<span class='badge {o['status']}'>{status}</span></p>
<p style="font-size:13px;color:#777">お支払いの確認が取れ次第、注文が確定します。</p>
<p><a href="../../orders">注文履歴を見る</a></p></div>"""
    return page("ご注文ありがとうございます", body)


def handler(event, context):
    method = event["requestContext"]["http"]["method"]
    path = event["rawPath"]
    if method == "GET" and path == "/":
        return order_page()
    if method == "POST" and path == "/checkout":
        f = form_body(event)
        order = create_order(f.get("product_id", "veg-box"), f.get("payment_method", "card"), "web")
        return redirect(pay_url(event, order))
    if method == "GET" and path == "/orders":
        return orders_page()
    if method == "GET" and path.startswith("/orders/") and path.endswith("/complete"):
        return complete_page(path.split("/")[2])
    if method == "POST" and path == "/api/orders":
        body = json.loads(event.get("body") or "{}")
        order = create_order(body.get("product_id", "veg-box"), body.get("payment_method", "card"), "generator")
        return {"statusCode": 201, "body": json.dumps({"orderId": order["orderId"], "amount": order["amount"]})}
    return page("Not Found", "<div class='card'>ページが見つかりません。</div>", 404)
