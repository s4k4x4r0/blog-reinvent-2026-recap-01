# AWS Ops AgentにECサイトの決済障害を自動で調査させてみた：構成・調査の中身・費用

[クラウドビルダーズ Advent Calendar 2026](https://qiita.com/advent-calendar/2026/cloudbuilders) の 17 日目の記事です。AWS Ops Agent は、障害の調査を AI エージェントに任せられるサービスです。この記事では、EC サイトで決済の障害を起こし、Ops Agent に自動で調査させてみた使用感をまとめます。調査の手順（runbook）を skill として渡した場合と渡さない場合の違いも比べました。

## この記事の要約

- Ops Agent に調査の手順（skill）を渡し、アラームをきっかけに自動で調査させる仕組みは、CloudFormation と EventBridge で組み立てられた
- Ops Agent は 6 回の調査すべてで原因を正しく特定した。原因にたどり着く速さは、skill を渡しても変わらなかった
- 障害の発生から対処案が出るまでの時間の大半は、アラームが鳴るまでの約 8 分と、Ops Agent が対処計画を作る約 6〜8 分だった。原因の特定は 1 分以内だった

## 1. AWS Ops Agent とは

AWS Ops Agent は、障害の調査を AI エージェントに任せられる AWS のサービスです。アラームなどをきっかけに、Ops Agent がメトリクスやログ、設定の変更履歴を調べ、根本原因と対処案をまとめます。2026 年 12 月 2 日に、AWS DevOps Agent から名前が変わりました。CLI や API、IAM のアクションの名前は、今も `devops-agent` や `aidevops` のままです。

![マネジメントコンソールの AWS Ops Agent の画面。エージェントスペースの作成から始める](images/ops-agent-console-agent-spaces.png)

Ops Agent の設定や知識は、Agent Space という単位でまとめて管理します。Agent Space には、Ops Agent が調べてよい AWS アカウントと、Ops Agent に渡す知識（アセット）を登録します。アセットのうち、調査の手順を書いたものが skill です。

https://docs.aws.amazon.com/devopsagent/latest/userguide/about-aws-devops-agent-managing-assets.html

Ops Agent の料金は、調査 1 秒あたり 0.0083 ドル（1 分あたり約 0.5 ドル）です。

https://aws.amazon.com/ops-agent/pricing/

## 2. 確かめたいことと結果

この記事では、re:Invent 2026 で聞いた「障害の調査に必要な手順を、エージェントにあらかじめ渡しておく」という考え方を、Ops Agent で実際に組み立てて使ってみました。

きっかけは、re:Invent 2026 で見たデモです。デモでは、早押しクイズのゲームで起きた障害を、手元で動かす AI エージェント 2 つに調査させていました。環境の情報と調査の手順（runbook）を渡したエージェントのほうが、速く原因にたどり着きました（137 秒対 183 秒）。これを見て、AWS のマネージドなエージェントである Ops Agent でも同じことができるのか、使ってみるとどうなのかが気になりました。

![re:Invent で見たデモと、この記事で Ops Agent を使って確かめることの対比](images/motivation.png)

確かめたいことと、その結果は次のとおりです。

| 確かめたいこと | 結果 |
|---|---|
| ① Ops Agent に skill を IaC で渡し、アラームをきっかけに自動で調査させる仕組みを、AWS のサービスで組み立てられるか | 組み立てられた。skill の登録は CloudFormation、アラームからの起動は EventBridge と Lambda で作った |
| ② EC サイトで決済の障害が起きたとき、Ops Agent はどのように調べ、どこまで正しく原因を特定するか | Ops Agent は 6 回すべてで原因を正しく特定した。原因の特定は 1 分以内で、残りの時間は安全な対処計画の作成に使っていた |
| ③ Ops Agent に skill を渡すと、調査の速さ、正確さ、対処の内容は変わるか | 原因にたどり着く速さと正確さは変わらなかった。違いが見えたのは対処の方針だけで、それも数回の観察にとどまる |
| ④ この検証で、Ops Agent の費用はどのくらいかかったか | 3 回 × 2 つの Agent Space の調査で、定価の見積もりは約 39 ドルだった |

デモの内容は、10 日目と 11 日目の記事でも紹介しています。

https://www.cloudbuilders.jp/articles/8252/

https://www.cloudbuilders.jp/articles/8270/

## 3. 試した構成

検証のために、決済に外部のサービスを使う小さな EC サイトを作り、その決済完了の通知を受け取る部分で障害を起こしました。3-1 で全体の構成、3-2 で EC サイトの画面、3-3 で起こした障害の中身を説明します。

### 3-1. 全体の構成

EC サイトで障害が起きると業務アラームが鳴り、2 つの Agent Space で同時に調査が始まる構成にしました。EC サイトは AWS SAM で作り、東京リージョンにデプロイしています。

![今回の構成。① 注文から ③ 確定までが正常な流れ。受け口で障害を起こすと ⑤ 業務アラームが鳴り、⑥ 2 つの Agent Space で調査が始まる](images/architecture.png)

図の番号の順に、処理は次のように進みます。

1. お客様が注文すると、注文は「決済待ち」になる
2. お客様が決済サービスの画面で支払うと、決済サービスが署名付きの「決済完了の通知」を EC サイトに送る
3. EC サイトの受け口が通知の署名を検証し、注文を「確定」にする
4. 計測用の Lambda が、3 分以上「決済待ち」のままの注文を 1 分おきに数える
5. その数が 3 件以上になると、業務アラームが鳴る
6. アラームをきっかけに、Lambda が 2 つの Agent Space に同じ内容で調査を作る

### 3-2. EC サイトの画面

EC サイトの画面は、一般的な通販サイトと同じく、注文の画面と決済サービスの支払い画面で構成しました。お客様は注文の画面で商品とお支払い方法を選び、決済サービスの画面で支払います。決済サービスは、外部の決済代行をまねたモックです。

![注文の画面。商品とお支払い方法を選んで注文する](images/ec-shop-order-page.png)

![決済サービス（モック）の支払い画面](images/examplepay-payment-page.png)

### 3-3. 起こした障害

起こした障害は、EC サイトが決済完了の通知を受け取れなくなる、というものです。受け口の Lambda で、署名の検証に使う鍵（環境変数）を、決済サービス側と違う値に変えました。「鍵を更新したのに、片方の設定を変え忘れた」という設定ミスを想定しています。

この障害は、お客様からも見えます。支払いは済んで「ご注文ありがとうございます」の画面も出るのに、注文はずっと「決済待ち」のままです。

![障害中の注文履歴。障害を起こした 02:45（日本時間）以降の注文が、すべて決済待ちのまま止まっている](images/ec-shop-order-history-incident.png)

一方で、この障害は汎用の監視には出にくいものです。受け口は署名が合わない通知を 401 で弾くので、API の 5xx を見るアラームは鳴りません。この障害に気づけるのは、決済待ちの滞留を数える業務アラームです。

## 4. 構築

この検証の構成は、CloudFormation と EventBridge だけで組み立てられました。4-1 で Agent Space と skill を CloudFormation で作る方法、4-2 でアラームから調査を自動で始める方法を説明します。

### 4-1. Agent Space と skill を CloudFormation で作る

Agent Space、AWS アカウントの関連付け、skill の登録は、すべて CloudFormation で書けます。skill の本体はリポジトリの `ops/skills/` に 1 か所だけ置き、小さなスクリプトでテンプレートに埋め込みました。テンプレートのうち、skill を登録する部分は次のとおりです。

```yaml
  WithSkillSkill0:
    Type: AWS::DevOpsAgent::Asset
    Properties:
      AgentSpaceId: !GetAtt WithSkillSpace.AgentSpaceId
      AssetType: skill
      Metadata:
        name: checkout-payment-stall
        description: "EC サイト「ec-shop」で、注文が「決済待ち」のまま確定しない場面で使う調査手順。"
        agent_types:
          - GENERIC
      Files:
        - Path: SKILL.md
          ContentText: |
            （ops/skills/checkout-payment-stall/SKILL.md の中身）
```

skill には、このサービスで大事なこと、構成、見るメトリクス、原因の候補と切り分け方、復旧したあとの作業を書きました。原因の候補は 5 つで、署名の不一致はそのうちの 1 つです。答えだけを書いた skill を避けるためです。

1 つの AWS アカウントを、2 つの Agent Space に同時に関連付けることもできました。Ops Agent が使う IAM ロールは、2 つの Agent Space で共有しています。

### 4-2. アラームから調査を自動で始める

業務アラームが鳴ったら、EventBridge のルールで Lambda を呼び、その Lambda が Ops Agent の調査を作るようにしました。普通の CloudWatch アラームには、Ops Agent の調査を直接始めるアクションがないためです。Lambda は、Ops Agent の API `CreateBacklogTask` で、2 つの Agent Space に同じタイトルと説明の調査を作ります。

```python
def handler(event, context):
    detail = event["detail"]
    alarm = detail["alarmName"]
    state = detail["state"]
    if os.environ.get("ENABLED") != "true":
        return
    title = f"アラーム {alarm} が ALARM になりました"
    description = (
        f"CloudWatch アラーム {alarm} が {state['timestamp']} に ALARM になりました。\n"
        f"アラームの説明: {detail['configuration'].get('description', '')}\n"
        f"理由: {state.get('reason', '')}"
    )
    for space_id in SPACE_IDS:
        CLIENT.create_backlog_task(
            agentSpaceId=space_id, taskType="INVESTIGATION", priority="HIGH",
            title=title, description=description,
        )
```

この Lambda では、次の 2 点に気をつけました。

- Lambda の実行環境の boto3 が Ops Agent の API に対応していない場合に備えて、新しい boto3 を同梱した
- アラームが何度も鳴って調査が繰り返し起動し、費用がかさむのを防ぐため、環境変数 `ENABLED` で調査の起動を止められるようにした

なお、Amazon CloudWatch Omni のアラートには、Ops Agent の調査を自動で始める設定があります。今回は Ops Agent に絞るため、Omni は使っていません。

## 5. 障害を起こして調査させた

障害を起こすと約 8 分後に業務アラームが鳴り、その 2 秒後には 2 つの Agent Space で調査が始まりました。どの調査も 9〜13 分ほどで終わっています。この章では、skill を渡した Agent Space の 3 回目の調査を例に、5-1 で調査の進み方、5-2 で調査結果、5-3 で対処計画を紹介します。

調査の結果は、Agent Space ごとに用意される Web アプリ（Operator Web App）で確認できます。

![Operator Web App のインシデントの一覧。アラームをきっかけに始まった 3 回の調査が並んでいる](images/ops-agent-operator-incidents.png)

### 5-1. 調査の進み方

Ops Agent は、最初に memory と skill を読み込み、そのあとメトリクスやログ、変更履歴を順に調べていました。memory は、Agent Space を作った直後に Ops Agent が自動で環境を調べて作った、環境の説明です。

![skill ありの調査のタイムライン。最初に memory、渡した skill、標準の skill を読み込んでいる](images/ops-agent-with-skill-investigation-timeline.png)

skill を渡した Agent Space では、Ops Agent が渡した skill `checkout-payment-stall` と、EC サイトの部品ごとの memory を読んでいます。そのあとメトリクス、ログ、CloudTrail、Lambda の設定を調べ、調査の開始から 40 秒前後で鍵の変更にたどり着きました。

タイムラインの「Steering +46s」も目を引きました。速報用の Fast agent が並行して同じ障害を調べ、調査の開始から 46 秒で根本原因をまとめて、メインのエージェントに渡していました。

### 5-2. 調査結果

Ops Agent は、どの調査でも根本原因を正しく特定していました。CloudTrail から鍵を変更した時刻と変更した人を割り出し、受け口と送信側の鍵が一致しないことまで確かめています。

Summary のタブには、インシデントの要約、根本原因、緩和策が 1 枚にまとまります。

![skill ありの調査結果（Summary）。根本原因は「確認済み」、緩和策は「提案」として出ている](images/ops-agent-with-skill-summary.png)

Root cause のタブには、お客様への影響と根本原因が、根拠と一緒に並びます。

![Root cause のタブ。影響と根本原因が並ぶ](images/ops-agent-with-skill-root-cause.png)

### 5-3. 対処計画

Ops Agent は対処を自動では実行せず、計画として提案します。計画は、人が承認してから実行します。計画には、手順の段階、実行前の確認、失敗したときのロールバックの条件まで含まれていました。

![Mitigation plan のタブ。鍵を元の値に戻す計画と、回復を判断する Goals が並ぶ](images/ops-agent-with-skill-mitigation-plan.png)

計画の Goals には、「決済待ちの滞留を 3 件未満に 5 分保つ」のような、回復を判断する条件が並びます。実際に直すときは、チャットで 1 段階ずつ承認しながら進めます。

## 6. skill のありなしで比べた結果

skill を渡しても、Ops Agent が原因にたどり着く速さと正確さは変わりませんでした。6-1 で調査の数値、6-2 で対処案の違い、6-3 でこの比較の前提を説明します。

### 6-1. 調査の数値

同じ障害を 3 回起こし、そのたびに 2 つの Agent Space で調査させた結果、数値に目立った差はありませんでした。

| 試行 | skill あり：調査時間 / ツール呼び出し / 原因の証拠に触れるまで | skill なし：調査時間 / ツール呼び出し / 原因の証拠に触れるまで |
|---|---|---|
| 1 | 647 秒 / 30 回 / 34 秒 | 689 秒 / 24 回 / 35 秒 |
| 2 | 802 秒 / 36 回 / 43 秒 | 515 秒 / 33 回 / 34 秒 |
| 3 | 521 秒 / 37 回 / 41 秒 | 549 秒 / 33 回 / 44 秒 |

表の「原因の証拠に触れるまで」は、受け口のログ、CloudTrail の設定変更、受け口の設定のどれかを、Ops Agent が最初に調べた時刻です。

- skill のありなしにかかわらず、Ops Agent は 6 回とも原因を正しく特定した
- 原因の証拠に触れるまでの時間は、6 回とも調査の開始から 30〜40 秒台だった
- 調査全体の時間とツール呼び出しの回数も、skill を渡した側が少ないとは言えなかった
- コンテキストの使用率は、どの調査も最大で 9〜11% だった

### 6-2. 対処案の違い

skill のありなしで違いが見えたのは、対処案のうち「再送の期限を過ぎて捨てられた通知の注文」をどう扱うかでした。

| 試行 | skill あり | skill なし |
|---|---|---|
| 1 | 決済サービス側と照合して手動で確定 | 捨てられた通知を送り直す |
| 2 | 捨てられた通知を送り直す | 計画の外の手作業とする |
| 3 | 決済状況と照合して手動で確定 | 支払いを確かめて手動で確定 |

skill の「復旧したあと」には、決済サービス側と照合して手動で確定する手順を書いていました。skill を渡した側は 3 回中 2 回この手順に沿いましたが、skill を渡していない側も 1 回は同じ方針でした。skill の効果と言えるほどの差ではありません。

### 6-3. この比較の前提

今回の比較は、本番の環境より Ops Agent に有利な条件での観察です。条件の違いは次のとおりです。

- 手がかりが本番より多い。決済サービスのモックも同じアカウントにあるので、Ops Agent は送信側の鍵とログまで見られた。本番の決済代行なら、相手側の鍵やログは見えない
- skill の名前が、アラームの説明から漏れていた。アラームの説明に skill の名前を書いていたので、skill を渡していない側も 3 回中 2 回、存在しない skill を読もうとしていた
- skill を渡していない側も、知識はゼロではない。Agent Space を作った直後に Ops Agent が自分で環境を調べて memory を作り、調査の最初にその memory を読んでいた
- 同じ日に 3 回試した。2 回目以降は、前の鍵の変更と復旧が CloudTrail に残っていた。3 回目は、両方の側が「同じユーザーが鍵の変更と復旧を繰り返している」と指摘し、障害の演習の可能性にまで触れていた
- 試行は 3 回ずつで、ばらつきを考えると傾向を言えるほどの回数ではない

![skill なしの調査のタイムライン。自動で作られた memory を読み、存在しない checkout-payment-stall の skill も読みにいっている](images/ops-agent-no-skill-investigation-timeline.png)

## 7. 気づいたこと

Ops Agent を使ってみて、調査の速さ以外にも、監視の設計や秘密の値の扱いについて気づいたことがありました。7-1 から 7-4 で、4 つの気づきを順に紹介します。

### 7-1. 時間がかかるのは検知と対処計画

障害の発生から対処案が出るまでの時間を縮めるには、Ops Agent よりもアラームの設計を見直すほうが効きそうです。原因の特定は 1 分以内だったのに対して、障害の発生からアラームが鳴るまでに約 8 分、Ops Agent が対処計画を作るのに約 6〜8 分かかっていました。アラームが鳴るまでの時間は、「3 分以上の滞留が 3 件、3 回中 2 回」というアラームの条件で決まっています。

### 7-2. 汎用の監視と業務の監視

この障害に確実に気づくには、汎用の監視だけでなく、決済待ちの滞留を数える業務の監視が必要でした。用意した汎用のアラーム（API の 5xx）は鳴らなかったためです。

ただし、通知を送る側の Lambda のエラー数は、障害の直後から増えていました。Lambda のエラー数をアラームにしていれば、業務アラームより早く気づけた可能性があります。とはいえ本番では決済代行が外部にあるので、送信側のエラーは EC サイト側からは見えません。

### 7-3. 秘密の値が調査結果に出る

Lambda の環境変数に置いた秘密の値は、Ops Agent の調査結果にそのまま出ます。Ops Agent は Lambda の環境変数を読み、鍵の値を調査結果に書いていました。今回はダミーの値ですが、本番の秘密の値を環境変数に置いていると、調査結果に残ります。秘密の値は AWS Secrets Manager などに置くべきです。調査結果には、設定を変更した人のメールアドレスも出ていました。

### 7-4. 見られないデータは明示される

Ops Agent は、権限がなくて見られなかったデータを、調査結果にはっきり書いていました。Ops Agent 用のマネージドポリシーには DynamoDB の Scan と GetItem がなく、Ops Agent は注文の中身を見られません。Ops Agent はそのことを「investigation gap」として結果に書き、ログとメトリクスから影響件数を見積もっていました。

## 8. 費用

この検証で Ops Agent にかかった費用は、定価の見積もりで約 39 ドルでした。使用量の内訳は次のとおりです（2026 年 12 月 17 日時点）。システム学習は、Agent Space の作成直後に Ops Agent が自動で環境を調べた分です。

| 項目 | 使用量 | 定価での見積もり |
|---|---|---|
| 調査 | 1.127 時間 | 約 34 ドル |
| システム学習（環境の理解） | 0.174 時間 | 約 5 ドル（調査と同じ単価の場合） |

調査の使用量は、調査タスクの実時間の合計（約 1.05 時間）より多くなっていました。Fast agent など、並行して動くエージェントの時間も足されているとみられます。この見積もりは、無料トライアルやサポートのクレジットを考慮していない定価で計算しています。

## さいごに

- runbook を skill としてリポジトリで管理し、Ops Agent に渡す構成は、CloudFormation で組み立てられた。アラームをきっかけにした調査も、EventBridge で自動化できた
- 今回の障害では、skill がなくても Ops Agent は 1 分以内に原因をつかんだ。標準の調べ方と、Ops Agent が自分で作る memory がかなり強い
- skill の価値が出るのは、手がかりが少ない障害や、自社の手順に沿った対処が求められる場面だろう。次は、相手側が見えない外部連携の障害で試してみたい
