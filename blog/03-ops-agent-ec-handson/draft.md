# AWS Ops AgentにECサイトの決済障害を調査させてみた：skillを渡すと何が変わるか

[クラウドビルダーズ Advent Calendar 2026](https://qiita.com/advent-calendar/2026/cloudbuilders) の 17 日目の記事です。re:Invent 2026 の Code Talk で聞いた「runbook を skill としてリポジトリで管理し、AWS Ops Agent に渡す」構成を、EC サイトで試しました。skill を渡した Agent Space と渡していない Agent Space で同じ障害を 3 回ずつ調査させ、進み方と結果を比べています。

セッションで学んだことは 10 日目の記事に、会場の様子は 11 日目の記事にまとめています。

https://www.cloudbuilders.jp/articles/8252/

## この記事の要約

- skill の登録、アラームをきっかけにした自動の調査まで、CloudFormation と EventBridge で組み立てられた
- 6 回の調査はすべて原因を正しく特定した。原因にたどり着く速さは、skill のありなしで差がなかった
- 時間がかかったのは、障害の検知（約 8 分）と対処計画の作成（約 6〜8 分）で、原因の特定は 1 分以内だった

## 1. AWS Ops Agent とは

AWS Ops Agent は、障害の調査を AI エージェントに任せられる AWS のサービスです。2026 年 12 月 2 日に AWS DevOps Agent から名前が変わりました。CLI や API、IAM のアクションは、今も `devops-agent` や `aidevops` のままです。

調査に使う設定や知識は、Agent Space という単位にまとめます。Agent Space には、調べてよい AWS アカウントと、エージェントに渡す知識（アセット）を登録します。アセットのうち、調査の手順を書いたものが skill です。

https://docs.aws.amazon.com/devopsagent/latest/userguide/about-aws-devops-agent-managing-assets.html

料金は、調査 1 秒あたり 0.0083 ドル（1 分あたり約 0.5 ドル）です。

https://aws.amazon.com/ops-agent/pricing/

## 2. 試した構成

### 2-1. セッションとの対応

セッションで紹介された構成のうち、Ops Agent に関わる部分をなるべく同じ形で試しました。違いは次のとおりです。

| 項目 | セッション | 今回 |
|---|---|---|
| skill の置き場所 | リポジトリの `ops/skills` | 同じ（`ops/skills/checkout-payment-stall/SKILL.md`） |
| skill の渡し方 | CloudFormation でアセットとして登録 | 同じ（`AWS::DevOpsAgent::Asset`） |
| 調査の起動 | Amazon CloudWatch Omni のアラートから自動で起動 | CloudWatch アラーム → EventBridge → Lambda で自動で起動 |
| 比べたもの | ローカルのエージェント 2 つ | Ops Agent の Agent Space 2 つ |
| 題材 | 早押しクイズのゲーム | EC サイトの決済 |

調査の起動だけは、セッションと違う方法になりました。普通の CloudWatch アラームには、Ops Agent の調査を直接始めるアクションがないためです。Omni のアラートには調査を自動で始める設定があります。今回は Ops Agent に絞るため、Omni は使っていません。

### 2-2. 全体の構成

EC サイトは AWS SAM で作り、東京リージョンにデプロイしました。

![今回の構成。業務アラームが鳴ると、EventBridge と Lambda を経由して、2 つの Agent Space で同時に調査が始まる](images/architecture.png)

- 注文を作ると「決済待ち」になる。お客様は決済サービスの画面で支払う
- 決済サービスは、支払いが済むと署名付きの「決済完了の通知」を送る。受け口は署名を検証し、注文を「確定」にする
- 1 分おきに、3 分以上「決済待ち」のままの注文を数える。3 件以上になると業務アラームが鳴る
- アラームが鳴ると、Lambda が 2 つの Agent Space に同じ内容で調査を作る

決済サービスは、外部の決済代行をまねたモックです。画面は次の 3 つを用意しました。

![注文の画面。商品とお支払い方法を選んで注文する](images/ec-shop-order-page.png)

![決済サービス（モック）の支払い画面](images/examplepay-payment-page.png)

### 2-3. 起こした障害

起こした障害は、決済完了の通知を受け取れなくなるというものです。受け口の Lambda で、署名の検証に使う鍵（環境変数）を、決済サービス側と違う値に変えました。「鍵を更新したのに、片方の設定を変え忘れた」という設定ミスを想定しています。

この障害は、お客様からも見えます。支払いは済んで「ご注文ありがとうございます」の画面も出るのに、注文はずっと「決済待ち」のままです。

![障害中の注文履歴。障害を起こした 02:45（日本時間）以降の注文が、すべて決済待ちのまま止まっている](images/ec-shop-order-history-incident.png)

一方で、汎用の監視には出にくい障害です。署名が合わない通知は 401 で弾くので、API の 5xx のアラームは鳴りません。気づけるのは、決済待ちの滞留を数える業務アラームです。

## 3. 構築

### 3-1. Agent Space と skill を CloudFormation で作る

Agent Space、アカウントの関連付け、skill は、すべて CloudFormation で作れます。skill の本体はリポジトリの `ops/skills/` に 1 か所だけ置き、小さなスクリプトでテンプレートに埋め込みました。skill を登録する部分は次のとおりです。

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

同じアカウントを、2 つの Agent Space に関連付けることもできました。エージェント用の IAM ロールは、2 つの Agent Space で共有しています。

### 3-2. アラームから調査を自動で始める

業務アラームが ALARM になったら、EventBridge のルールで Lambda を呼び、Ops Agent の `CreateBacklogTask` で調査を作ります。両方の Agent Space に、同じタイトルと説明を渡すのがポイントです。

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

- Lambda の実行環境の boto3 が Ops Agent に対応していない場合に備えて、新しい boto3 を同梱した
- 調査が何度も起動して費用がかさまないよう、環境変数 `ENABLED` で起動を止められるようにした

## 4. 障害を起こして調査させた

障害を起こしてから約 8 分後に業務アラームが鳴り、その 2 秒後に両方の Agent Space で調査が始まりました。調査はどれも 9〜13 分ほどで終わっています。

### 4-1. 調査の進み方

Ops Agent は、最初に memory と skill を読み込んでから調べ始めました。memory は、Agent Space を作った直後に Ops Agent が自動で環境を調べて作ったものです。

![skill ありの調査のタイムライン。最初に memory、渡した skill、標準の skill を読み込んでいる](images/ops-agent-with-skill-investigation-timeline.png)

skill ありの側は、渡した `checkout-payment-stall` と、部品ごとの memory を読んでいます。そのあとメトリクス、ログ、CloudTrail、Lambda の設定を調べ、40 秒前後で鍵の変更にたどり着きました。

タイムラインの「Steering +46s」も目を引きました。速報用の Fast agent が並行して同じ障害を調べ、46 秒で根本原因をまとめて、メインのエージェントに渡していました。

### 4-2. 調査結果

Summary には、インシデントの要約、根本原因、緩和策が 1 枚にまとまります。

![skill ありの調査結果（Summary）。根本原因は「確認済み」、緩和策は「提案」として出ている](images/ops-agent-with-skill-summary.png)

根本原因は、どの調査も正しく特定していました。CloudTrail から鍵を変更した時刻と変更した人を割り出し、受け口と送信側の鍵が一致しないことまで確かめています。

![Root cause のタブ。影響と根本原因が並ぶ](images/ops-agent-with-skill-root-cause.png)

### 4-3. 対処計画

対処は自動では実行されず、計画として提案されます。計画には、手順の段階、実行前に確かめる値、失敗したときに戻す条件まで入っていました。

![Mitigation plan のタブ。鍵を元の値に戻す計画と、回復を判断する Goals が並ぶ](images/ops-agent-with-skill-mitigation-plan.png)

Goals には「決済待ちの滞留を 3 件未満に 5 分保つ」のような成功条件が並びます。計画は、チャットで 1 段階ずつ承認しながら実行します。

## 5. skill のありなしで比べた結果

### 5-1. 数値

同じ障害を 3 回起こし、そのたびに両方の Agent Space で調査させました。

| 試行 | skill あり：調査時間 / ツール呼び出し / 原因の証拠に触れるまで | skill なし：調査時間 / ツール呼び出し / 原因の証拠に触れるまで |
|---|---|---|
| 1 | 647 秒 / 30 回 / 34 秒 | 689 秒 / 24 回 / 35 秒 |
| 2 | 802 秒 / 36 回 / 43 秒 | 515 秒 / 33 回 / 34 秒 |
| 3 | 521 秒 / 37 回 / 41 秒 | 549 秒 / 33 回 / 44 秒 |

「原因の証拠に触れるまで」は、受け口のログ、CloudTrail の設定変更、受け口の設定のどれかを最初に調べた時刻です。

- 6 回とも原因を正しく特定した
- 原因の証拠に触れるまでの時間は、6 回とも 30〜40 秒台で、差はなかった
- 調査全体の時間とツール呼び出しの回数も、skill ありが少ないとは言えなかった
- コンテキストの使用率は最大で 9〜11% で、差はなかった

### 5-2. 対処案

差が見えたのは、対処案のうち「再送の期限を過ぎて捨てられた通知の注文」の扱いでした。

| 試行 | skill あり | skill なし |
|---|---|---|
| 1 | 決済サービス側と照合して手動で確定 | 捨てられた通知を送り直す |
| 2 | 捨てられた通知を送り直す | 計画の外の手作業とする |
| 3 | 決済状況と照合して手動で確定 | 支払いを確かめて手動で確定 |

skill の「復旧したあと」には、照合して手動で確定する手順を書いていました。skill ありは 3 回中 2 回この手順に沿いましたが、skill なしも 1 回は同じ方針でした。skill の効果と言えるほどの差ではありません。

### 5-3. この検証の前提

今回の結果は、次の前提の上での観察です。

- 手がかりが本番より多い。決済サービスのモックも同じアカウントにあるので、Ops Agent は送信側の鍵とログまで見られた。本番の決済代行なら、相手側の鍵やログは見えない
- skill の名前がアラームの説明から漏れていた。アラームの説明に skill の名前を書いていたので、skill なしの側も 3 回中 2 回、存在しない skill を読もうとしていた
- skill なしでも知識はゼロではない。Agent Space を作った直後に、Ops Agent が自分で環境を調べて memory を作る。その memory を読んでから調べ始めていた
- 同じ日に 3 回試した。2 回目以降は、前の鍵の変更と復旧が CloudTrail に残っていた。3 回目は、両方の側が「同じユーザーが鍵の変更と復旧を繰り返している」と指摘し、障害の演習の可能性にまで触れていた
- 試行は 3 回ずつ。ばらつきを考えると、傾向を言えるほどの回数ではない

![skill なしの調査のタイムライン。自動で作られた memory を読み、存在しない checkout-payment-stall の skill も読みにいっている](images/ops-agent-no-skill-investigation-timeline.png)

## 6. 気づいたこと

### 6-1. 時間がかかるのは検知と対処計画

原因の特定は 1 分以内だったのに対して、検知には約 8 分、対処計画の作成には約 6〜8 分かかっていました。検知の時間を決めているのは、アラームの設計（3 分以上の滞留が 3 件、3 回中 2 回）です。障害対応を速くしたいなら、エージェントの前にアラームの設計を見直す余地があります。

### 6-2. 汎用の監視と業務の監視

用意した汎用のアラーム（API の 5xx）は鳴りませんでした。ただし、通知を送る側の Lambda のエラー数は、障害の直後から増えていました。Lambda のエラー数をアラームにしていれば、業務アラームより早く気づけた可能性があります。とはいえ、本番の決済代行は外部にあるので、送信側のエラーは自社からは見えません。滞留の件数で見る業務アラームは、やはり必要です。

### 6-3. 秘密の値が調査結果に出る

Ops Agent は Lambda の環境変数を読み、鍵の値を調査結果にそのまま書いていました。今回はダミーの値ですが、本番の秘密の値を環境変数に置いていると、調査結果に残ります。秘密の値は AWS Secrets Manager などに置くべきです。調査結果には、変更した人のメールアドレスも出ていました。

### 6-4. 見られないデータは明示される

エージェント用のマネージドポリシーには DynamoDB の Scan と GetItem がなく、注文の中身は見られませんでした。Ops Agent はそのことを「investigation gap」として結果に書き、ログとメトリクスから影響件数を見積もっていました。

## 7. 費用

3 回 × 2 つの Agent Space の調査と、Agent Space の作成直後の自動の学習で、使用量は次のとおりでした（2026 年 12 月 17 日時点）。

| 項目 | 使用量 | 定価での見積もり |
|---|---|---|
| 調査 | 1.127 時間 | 約 34 ドル |
| システム学習（環境の理解） | 0.174 時間 | 約 5 ドル（調査と同じ単価の場合） |

調査の使用量は、調査タスクの実時間の合計（約 1.05 時間）より多くなっていました。Fast agent など、並行して動くエージェントの時間も足されているとみられます。無料トライアルやサポートのクレジットは考慮していない、定価での見積もりです。

## 8. 後片付け

検証が終わったら、次のリソースを削除します。

- EventBridge Scheduler（注文を流す仕組み、滞留の計測）
- 調査を起動する EventBridge ルールと Lambda
- Agent Space とアセット（CloudFormation スタック `ec-shop-ops-agent`）
- EC サイトの SAM スタック（API Gateway、Lambda、DynamoDB、アラーム）
- CloudWatch のロググループ

## さいごに

- セッションの構成（skill をリポジトリで管理し、IaC で渡し、アラームをきっかけに調査させる）は、Ops Agent でもそのまま組み立てられた
- 今回の障害では、skill がなくても Ops Agent は 1 分以内に原因をつかんだ。標準の調べ方と、自分で作る memory がかなり強い
- skill の価値が出るのは、手がかりが少ない障害や、自社の手順に沿った対処が求められる場面だろう。次は、相手側が見えない外部連携の障害で試してみたい
