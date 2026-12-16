---
name: checkout-payment-stall
description: EC サイト「ec-shop」で、注文が「決済待ち（PENDING_PAYMENT）」のまま確定しない、注文確定率が下がった、決済待ちの滞留アラーム（ec-shop-stale-pending-orders）が鳴った、といった場面で使う調査手順。
---

# 決済待ちの滞留（checkout-payment-stall）の調査手順

## このサービスで大事なこと

- ec-shop は食品の通販サイト。お客様にとって一番困るのは「支払ったのに注文が確定しない」こと。問い合わせとキャンセルに直結する
- 決済は外部の決済サービス（決済代行）に任せている。お客様は決済サービスの支払い画面にリダイレクトされて支払う
- 注文が確定するのは、決済サービスから「決済完了の通知（Webhook）」を受け取り、署名の検証に通ったとき。お客様が注文完了画面に戻ってきたかどうかでは確定しない
- 支払い画面で途中離脱するお客様もいるので、決済待ちの注文が少し残るのは正常。問題なのは、決済サービス側で支払いが済んでいるのに確定しない注文が増えること

## 構成

| 部品 | リソース名 | 役割 |
|---|---|---|
| 注文 API・画面 | Lambda `ec-shop-web` | 注文を作り「決済待ち」にする。注文履歴を表示する |
| 決済サービス（外部をまねたもの） | Lambda `ec-shop-payment-provider`、`ec-shop-payment-notifier` | 支払い画面。支払いが済むと、署名付きの決済完了通知を Webhook で送る。受け取りに失敗すると再送する |
| 決済完了通知の受け口 | Lambda `ec-shop-payment-webhook` | 署名を検証し、注文を「確定（CONFIRMED）」にする |
| 注文データ | DynamoDB `ec-shop-orders` | 注文と状態（PENDING_PAYMENT / CONFIRMED） |
| 滞留の計測 | Lambda `ec-shop-pending-checker` | 1 分ごとに、3 分以上決済待ちの注文を数える |

## 見るメトリクス（名前空間 `EcShop`）

| メトリクス | 意味 | 正常時の目安 |
|---|---|---|
| `StalePendingOrders` | 3 分以上決済待ちのままの注文の数 | 0〜1 |
| `OrdersCreated` | 作られた注文の数 | 1 分あたり 1 件前後 |
| `OrdersConfirmed` | 確定した注文の数 | `OrdersCreated` とほぼ同じ |
| `WebhookRejected`（次元 `Reason`） | 受け口が拒否した通知の数と理由 | 0 |

## 原因の候補と切り分け

決済待ちが溜まる原因は、主に次のどれか。上から順に、当てはまるかを確かめる。

1. **決済サービスが通知を送れていない**
   - `ec-shop-payment-notifier` のログと Errors を見る。通知の送信自体が失敗していないか、相手先（受け口）の応答コードは何か
2. **受け口が通知を拒否している**
   - `WebhookRejected` を `Reason` ごとに見る。`ec-shop-payment-webhook` のログで WARN を探す
   - 拒否の理由が署名の不一致なら、署名の検証に使う鍵の設定（環境変数）が、決済サービス側と合っているかを疑う。直近の設定変更（Lambda の設定の更新）を CloudTrail で確認する
3. **受け口は受け付けたが、注文を更新できていない**
   - `ec-shop-payment-webhook` の Errors、DynamoDB のスロットリングやエラーを見る
4. **注文そのものが来ていない、または流れが止まっている**
   - `OrdersCreated` が 0 なら、滞留ではなく注文が来ていない。注文を流す仕組み（EventBridge Scheduler `ec-shop-order-generator`）や `ec-shop-web` の異常を疑う
5. **お客様の途中離脱が増えただけ**
   - 決済サービス側で支払いが済んでいない注文だけが残っているなら、障害ではない可能性がある

## お客様への影響の測り方

- 影響を受けた注文の数：`StalePendingOrders` の値と、DynamoDB で状態が `PENDING_PAYMENT` のまま 3 分以上たった注文の数
- 影響の始まり：`OrdersConfirmed` が `OrdersCreated` を下回り始めた時刻

## 復旧したあと

- 決済サービスは通知を再送するので、原因を直すと、溜まっていた注文は順に確定する。再送の期限を過ぎた注文は、決済サービス側の支払い状況と照合して手動で確定する
