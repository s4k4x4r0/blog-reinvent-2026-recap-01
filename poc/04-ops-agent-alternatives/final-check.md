# 3 周目の検証（疑う役）V3：2026-12-23

対象は台帳の G001〜G030 と、置き換えられた E024、E044、E062、E065、E067、F003、F069、D120 の直し方。出典は WebFetch と curl で取り直した。Marketplace の 4 ページと Bedrock のリージョン表は HTML／md を落として機械的に照合した。

## 照合結果

| ID | 判定 | 根拠／正しい内容 | URL |
|---|---|---|---|
| G001（E024 の修正） | 一致 | 100%／75%／30% は前月のサポート料金に対する割合で、月末に失効し、Ops Agent の利用にだけ充当される。MSP・リセラー・パートナー、EDP、PPA、上限の記述はない。**「パートナー経由を削る」修正は正しい** | https://aws.amazon.com/ops-agent/pricing/ |
| G002（E044 の修正） | 一致 | "available exclusively through New Relic's Japan entity"。JP で使えない機能は 9 項目で、台帳と一致する。AWS 東京の記述はない。Autopilot、New Relic AI、Advanced Compute の語もない | choose-your-data-center.md |
| G003 | 一致 | ブログの公開日は 2026-09-01 で、本文は「本日より正式に一般提供（GA）」。「AWS 東京リージョン上に構築」「グローバルと全く同じ」もそのとおり。プレスリリース（2026-03-12）は「2026年7月より…利用可能になる予定」と書き、AWS の名前は出さない。どちらにも Autopilot の記述はない。**GA の日付 2026-09-01 は一次の出典で確認した** | newrelic.com/jp/blog/news/japan-region-generally-available-0 ／ newrelic.com/jp/press-release/20260312 |
| G004（E062 の修正） | 一致 | billing docs の内容は「100% に達すると購入済みのクレジットから自動で引き落とす」と「追加の宛先 5 件」。"may fail" と「繰り越さない」は Product-Specific Terms の AI Actions の節にある（2026-09-22 発効）。制限・停止の条項は PD Reliability Platform の節にあり、AI に固有ではない。**修正は正しい** | docs.pagerduty.com/account-admin/billing ／ pagerduty.com/product-specific-terms/ |
| G005（E065 の修正） | 一致 | 2026-03-04 の「Japanese language support for SRE Agent in Slack now Generally Available」。有効にする方法は、PagerDuty のユーザーの言語設定と Slack のメッセージからの自動検出の 2 つ。March MCP enhancements は 03-02。Operations Console の日本語化は 04-22 に GA で、AIOps 向け（EA は 02-04）。AI Assistant が日本語に対応するのは Incident Insight（例外あり）と要約。補足：リリースノートでの名前は "SRE Agent" で、"Paige" ではない | docs.pagerduty.com/get-started/release-notes ／ …/ai-automation/advance |
| G006（E067 の修正） | 一致 | プレスリリース（2026-11-30 13:10）は「本機能は追加費用なしで、チーム・プロプランでご利用いただけます。」。料金ページに AI の追加費用なしの記述はない。プランの価格、税別、ユーザー数で課金しないことは一致。**状態は 1出典のみが正しい** | prtimes.jp（→ prtimes.com に 301）／ waroom.com/pricing |
| G007（F003 の修正） | 一致（補足あり） | 東京は GPT-6.3 Astra、6.2 Astra／Sol、6.1 Sol／Terra、6 Astra／Sol／Luna、Daybreak Red 6.2／6 Cyber、Daybreak Blue 6 Sol／Luna、5.6 Sol／Terra／Luna の**すべてが Global CRIS だけ**（Mantle×、runtime×、Geo×、Global○）。gpt-oss-120b／20b と Safeguard 120B／20B は東京で Mantle と runtime の In-Region に対応し、CRIS には対応しない。Japan Geo CRIS に対応する GPT はない。**補足 1**：「5.6 系も同じ」には例外がある。Daybreak Red: GPT-5.6 Cyber と Daybreak Blue: GPT-5.6 Sol は東京の行がなく、東京では使えない。**補足 2**：Mantle の地域はモデルで違う。Codex に使う GPT-6／6.x の多くは us-east-1 だけで、GPT-6 Astra は us-west-2 にもある。us-east-2 と GovCloud は 5.6／5.5／5.4 系にしかない | docs.aws.amazon.com/bedrock/latest/userguide/models-region-compatibility.md |
| G008（F069 の修正） | **不一致（正しい内容）** | 出品の課金項目は 1 つで、その名前は **「Robusta」**（説明は "Robusta AWS Marketplace Public Listing"、12 か月で $30,000.00）。「AI Insights」はページの AI 要約の見出しで、課金項目ではない（V2 の読み違い）。「唯一の課金項目で、例の金額ではない」という点は正しい | aws.amazon.com/marketplace/pp/prodview-cxjrsak2gtpji |
| G009（D120 の修正） | 一致（V2 で照合済み） | 3 周目は再取得していない。V2 の照合結果のとおり | V2.md |
| G010 | 一致 | DD と NR の両方に Marketplace の出品がある | 下の 2 行 |
| G011 | 一致 | 「Datadog Pro」（販売者は Datadog）。課金項目は Infra／APM／Network Hosts、Logs、Synthetics、RUM、Fargate、Serverless などで、Bits や AI クレジットの項目はない。"Custom dimension used for select private offers" は $1.00、consumption_unit は $0.01 | prodview-536p4hpqbajc2 |
| G012 | 一致 | 「New Relic Japan KK: the Observability Platform」の課金項目は「NR Platform」の 1 つ（"NR platform with no overages"）。12 か月 $100,000、24 か月と 36 か月もある。PAYG の出品の項目は、ユーザー（$0.133／時）とデータの取り込み（$0.03）だけ。CCU の項目はない。問い合わせ先は AWSMarketplace@newrelic.com | prodview-v7mmzlo7hluzg ／ B08L5FQMTG |
| G013 | 一致（小さな補足） | Audit Trail の対象は 6 種で、AI の記述はない。Workbench の Timeline には audit-log view がある。参加と閲覧のログは 90 日保持され、ロール別の権限は "not yet available"。**補足**：Workbench のページは PD Labs の下にあるが、「実験的」とは書いていない。記事では「PD Labs の機能」と書く | audit-trail ／ pd-labs/workbench-user-guide |
| G014 | 一致 | サイトマップは 71 ページ。監査の語を含む URL はなく、近いのは oncall/session-logs だけ | docs.waroom.com/sitemap.xml |
| G015 | **一致（重要な主張。一次で確認済み）** | 原文は "assuming an AWS Identity and Access Management (IAM) role along with an external ID" と "This secure, credential-less authentication method … without requiring long-lived access keys"。信頼ポリシーには `sts:ExternalId` の条件がある。テスト用に ReadOnlyAccess を例示し、本番は最小権限にするよう書く。Paige からは、Workflow Integration を作り、Connectors でつなぐ。CloudWatch Query のページに "For this action to be usable by AI Agents, select this option when configuring the Workflow Connection" とある | workflow-integrations ／ sre-agent ／ aws-cloudwatch-query |
| G016 | 一致（補足あり） | 1 つの接続に Role ARN と Default Region が 1 つずつで、接続名の例は "Production AWS Account"。**1 接続 = 1 アカウントは一次で確認した**。CloudWatch Query は Integration で接続を選び、Region を上書きできる（空欄なら接続の既定、その次に us-east-1）。「接続は複数作れる」は明記がなく、接続の一覧表と "New AWS Connection" のボタン、Connectors のドロップダウンからの推定にとどまる。Organizations の記述はない | workflow-integrations ／ aws-cloudwatch-query ／ connectors-tools-and-skills |
| G017 | 一致 | 単数の表記、既存のスタックの先の削除、スタックを作ったリージョンが収集の初期値、のいずれも原文どおり | docs.waroom.com/reference/connected-services/cloudwatch |
| G018 | 一致 | "converts APIs, Lambda functions, and existing services into Model Context Protocol (MCP)-compatible tools"。MCP のターゲットは 7 種類、ほかに HTTP（A2A を含むパススルー）と Inference のカテゴリがある | gateway.html ／ gateway-targets-mcp.md ／ gateway-supported-targets.md |
| G019 | 一致 | 認証は 5 方式（なし、OAuth の 3 種、IAM、API キー、JWT-SVID）。IAM の対応先は 4 サービスで、AWS MCP Server は挙がっていない。プロトコルの版も一致 | gateway-target-MCPservers.md |
| G020 | 一致 | "certain LLM providers"。AI Disclosure は assurance.pagerduty.com で検索して見る。保持期間と推論の場所の記述はない。学習に使わないことは明記されている | docs.pagerduty.com/ai-automation/advance |
| G021 | 一致 | 北京版の最終更新は 2026-09-30。しきい値とクレジットの率、5 分間隔の定義は一致。aws.amazon.com/bedrock/agentcore/sla/ と /agentcore/sla/ はどちらも 404 を返した。Web 検索でもグローバル版は見つからず、見つかったのは Bedrock の SLA（2023-10-04）だけで、AgentCore は対象に含まれない | amazonaws.cn/en/agentcore/sla/beijing/ |
| G022 | 一致（日付の補足） | 公開プレビュー、AWS が運用する Bedrock 版と Anthropic が運用する Claude Platform on AWS 版、AWS の日本語ページの「(プレビュー)」は一致。**ただし出典の日付は、Anthropic のブログが 2026-12-02、AWS ML Blog が 2026-12-11**。12-01 は検索の要約と二次の記事にしか出てこない。記事では「2026-12 初めに公開プレビュー」と書くか、出典の日付（12-02）を使う | claude.com/blog/claude-managed-agents-for-amazon-bedrock ／ aws.amazon.com/blogs/machine-learning/introducing-claude-managed-agents-for-amazon-bedrock-preview/ ／ aws.amazon.com/jp/bedrock/claude-managed-agents/ |
| G023 | 一致 | docs の対応地域は米国と EU だけ。changelog は "Additional Proxima regions (e.g., Japan and Australia) are on the roadmap for later in 2026"。データレジデンシーを使わない場合の推論の場所は記載なし。URL は blog.github.com に 301 で移っている | docs.github.com …/github-copilot-with-data-residency ／ blog.github.com/changelog/2026-04-13-… |
| G024／G025 | 照合していない | 1 周目の取得のままで、3 周目は再取得していない（台帳の注記のとおり） | — |
| G026〜G030 | 一致（「記載なし」の確認） | G026 は NR のブログにモデル名と提供元がないことを確認した。G027〜G030 は 3 周目に追加の調査をしていないという記録 | — |

### 台帳の構造の問題（置き換えで確認済みの主張がまた消えた）

V2 が指摘した「置き換え先が元の行の一部しか扱っていない」問題が、3 周目の置き換えでも起きた。

- **E055 → G020（R2b データの保管場所）**：E055 の確認済みの事実が台帳から消えた。①PD のサービスリージョンは US と EU で、日本はない。②AI のサブプロセッサーは AWS、Google、Microsoft、OpenAI で、すべて米国にある。③AI は既定で有効。G020 は推論の場所と保持期間の未確認しか扱わない。
- **E073 → G029（R2b データの保管場所）**：WR の保管先が AWS（日本）であることと、AI の提供元が OpenAI と Anthropic（米国）であることが消えた。G029 の観点は「知識の蓄積・日本語の出力・LLM」で、データの保管場所を含まない。
- **E046 → G026**：NR のサブプロセッサー（Azure の AI サービス、Pinecone）と、長期メモリの保持（90 日、365 日まで延長できる）が消えた。
- **F055／F059 → G030**：K にアラート起動の記載がないこと、K の知識の蓄積を「なし」に分類したこと（どちらも一次で確認済み）が、G030 では「未確認」に変わった。
- **C020** は現行の行のまま「要訂正」になっている。V2 は「一致。表現を直して確定」と判定した。

対処：上の元の行を「一部有効」に戻すか、G 行に確認済みの部分を書き戻す。**このため、下の網羅表の R2b × データの保管場所は × になる。元の行を戻せば ○ になる。**

## 網羅表

対象は現行の行（置き換え済みを除く 468 行）。判定の基準：○ は一次か独立した 2 出典で確認した主張が 1 つ以上あるマス。△ は 1 出典だけか、確認済みの部分の主張自体に未確認を含むマス。× は未確認だけか、行がないマス。地図の記法（「利用者が設計する」「実装次第」「該当なし」）は ○ に数えた。

| 観点 | R1 | R2a | R2b | R3 | R4 | R5 |
|---|---|---|---|---|---|---|
| 前提条件 | ○ | ○ | ○ | ○ | ○ | ○ |
| 導入工数 | ○ | ○ | ○ | ○ | ○ | ○ |
| 運用負荷 | ○ | ○ | ○ | ○ | ○ | ○ |
| 起動方式 | ○ | ○ | ○ | ○ | ○ | ○ |
| 調査範囲 | ○ | ○ | ○ | ○ | ○ | ○（G018） |
| 機能範囲 | ○ | ○ | ○ | ○ | ○ | ○ |
| 自律度 | ○ | ○ | ○ | ○ | ○ | ○ |
| 知識の蓄積の仕組み | ○ | ○ | ○ | ○ | ○ | ○ |
| 外部連携 | ○ | ○ | ○ | ○ | ○ | ○ |
| 認証とクレデンシャル管理 | ○ | ○ | ○（G015） | ○ | ○ | ○ |
| ガードレール | ○ | ○ | ○ | ○ | ○ | ○ |
| 監査ログ | ○ | ○ | ○（G013：GA の機能に AI の記録がないことを確認） | ○ | ○ | ○ |
| データの保管場所 | ○ | ○ | **×**（G020 だけ。E055／E073 を戻せば ○） | ○ | ○ | ○ |
| マルチアカウント対応 | ○ | ○ | **△**（G016 は 1 接続 = 1 アカウントだけ確認。横断と WR は未確認） | ○ | ○ | ○ |
| 第三者認証 | ○ | ○ | ○ | ○ | **△**（F066 は 1 出典。OSS 本体は「該当なし」で埋まる） | ○ |
| 課金の単位 | ○ | ○ | ○ | ○ | ○ | ○ |
| 請求先 | ○ | ○（G010） | ○ | ○ | ○（G008。課金項目の名前は要修正） | ○ |
| 費用の上限の制御 | ○ | ○ | ○（G004） | ○ | ○ | ○ |
| モデルの選択 | ○（推定を含む） | ○（推定を含む） | ○（推定を含む） | ○ | ○ | ○ |
| ハーネスのカスタマイズ性 | ○ | ○ | ○ | ○ | ○ | ○ |
| ロックイン | ○ | ○ | ○ | ○ | ○ | ○ |
| 成熟度 | ○（SLA は未確認） | ○ | ○ | ○ | ○ | ○（AgentCore のグローバルの SLA は未確認） |
| 日本語対応 | ○ | **△**（E033 は 1 出典、NR の G028 は未確認） | ○（G005） | ○ | ○ | ○ |

集計：138 マスのうち、○ が 134、△ が 3、× が 1。

## 未確認として明記する項目

記事で「未確認」または「公開情報なし」と書くもの。

- **R1**
  - CW investigations：モデルの選択、日本語の応答、第三者認証（G027）
  - Ops Agent・CW investigations の SLA（E028、A067、E007）
  - パッチの supported actions の一覧（E022。非公開）
  - プロンプトのカスタマイズ（E009）
- **R2a**
  - NR：JP リージョンで Autopilot を使えるか（G002。ブログは「機能は全く同じ」と書くが、docs には JP で使えない 9 項目があり、食い違う）
  - NR：モデル名と LLM の提供元（G026）
  - NR：1 調査あたりの CCU、Terraform、日本語の応答（G028）
  - NR：NrAuditEvent に Autopilot の操作が記録されるか（E048）
  - DD：AI クレジットを Marketplace で買えるか（G011）
  - NR：Advanced Compute を Marketplace で買えるか（G012）
  - DD：AP1 の推論の場所（E029）
  - DD：日本語の応答（E033。言語の好みを指定できることだけ確認）
  - DD・NR：SOC 2 の AI の範囲、ISMAP（E043、B040、E075）
- **R2b**
  - PD：推論の場所と保持期間（G020。AI Disclosure は非公開のポータルにある）
  - PD：Paige で複数の AWS アカウントを横断できるか、Organizations に対応するか（G016）
  - PD：第三者認証の範囲（E071、B089）
  - WR：監査ログ（G014）
  - WR：複数のアカウント（G017）
  - WR：知識の蓄積、出力の言語、使う LLM（G029）
  - WR：AI の追加費用なしはプレスリリースだけ（G006）
  - WR：Marketplace（E070）
  - ISMAP（E075）
- **R3**
  - Copilot：データレジデンシーなしの推論の場所（G023）、28 日（F032）、対応モデル（C085）、マルチアカウント（F036）
  - 個人プランでの自動運用（規約の解釈。G030、F024）
  - Codex CLI の GA の時期（F020）
  - Codex の第三者認証の範囲（F038）
  - Kiro の自律度（F015）
  - CLI での認証の可否（F023）
  - API キーの予算（F043）
  - アラーム起点の公式構成（F007）
  - 運用の実例（F014、F018、F044）
  - AWS MCP Server の SLA（F046）
  - Anthropic・OpenAI の日本語の窓口（F048）
  - Codex CLI 等のライセンス（C088）
  - データイベントの選び方（C057）
- **R4**
  - K：アラートでの起動（G030）
  - O：hosted のモデルの料金、請求先、推論の場所（G030）
  - H／K／O：日常の運用の専用機能がないことは明記されていない（F057）
  - Terraform 等（F050）
  - `jp.` プロファイルでの動作（F049）
  - Azure SRE Agent との関係（F072）
- **R5**
  - AWS MCP Server を AgentCore Gateway のターゲットにできるか（G019）
  - AgentCore のグローバルの SLA（G021、F099）
  - CMA の GA の時期（F099。プレビューであることは確認済み）
  - CMA Bedrock 版の認証の範囲（F096）
  - Lambda まわり（F075）
  - 東京の単価（D107）

## 終了判定

- **満たした条件は「3 周に達した」**。これで終了とする。
- 「すべてのマスが埋まり、重要な主張は一次か独立した 2 出典で確認済み」は満たしていない。網羅表に × が 1 マス、△ が 3 マス残る。
- 「2 周続けて新しい発見がない」も満たしていない。3 周目にも新しい発見があった（G008 の課金項目の名前、G007 の Daybreak 5.6 の例外、G022 の日付、置き換えによる欠落）。
- × の 1 マス（R2b × データの保管場所）は、調査の不足ではなく台帳の置き換えの誤りによるもの。追加の調査は要らず、E055 と E073 を一部有効に戻せば ○ になる。
- 終了の前に台帳でやること：
  1. G008 の課金項目の名前を「Robusta」に直す。
  2. G007 に Daybreak 5.6 の例外を加える。
  3. G022 の日付を 12-02 にする（または「2026-12 初め」とする）。
  4. E055、E073、E046、F055、F059 の確認済みの部分を戻す。
  5. C020 を確定させる。
