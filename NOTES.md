# 検証ノート

## 企画

<!-- アイデアフェーズの議論結果をここに記録 -->
<!-- 読者ターゲット、記事のゴール、差別化ポイント、検証で確認すべきこと -->

### 題材

- re:Invent 2026 COP407「Build-time context for faster agentic incident response」（Code talk / 400）
  - 2026-12-03 10:30〜11:30 PST、登壇者 2 名
- 素材（Google Drive フォルダ `1E_j7eBpkMvMCuGekto9YUT2XGeXmNuFw`）
  - `memo`：学んだこと・感想・登壇者の持ち帰りメッセージ（本人のメモ）
  - `recording_00_ja`：文字起こしの日本語訳（訳注あり）
  - `recording_00`：文字起こしの原文
  - `assets/`：スライド・IDE の写真、AI-DLC Platform の PDF

### シリーズ構成（2026-12-09 決定）

- 第1回：学んだ内容を簡潔にまとめる
- 第2回：セッションレポート。第1回を参照しつつ、デモや掛け合いなどの細かいところも伝える
- 第3回：実際にサービスを使ってみる（やるかどうかは未定）
- 1本にまとめると長くなりすぎるため、「簡潔なまとめ」と「詳細なレポート」を分ける
- 第3回の内容は、第1回・第2回を書き上げてから決める
- 第3回をやらない場合、第1回と第2回は検証なしで書く
- 第2回の内容は、第1回を投稿してから決める

### 第1回の企画（2026-12-09 決定）

- 記事 ID：`01-build-time-context`
- 仮タイトル：「re:Invent 2026 AIによる障害対応を議論するCode Talkで学んだ、開発時から運用を組み込む方法」
- タイトル・導入文の方針（2026-12-09 指摘）：流し読みする人に伝わるようにする
  - 「re:Invent 2026」は先頭に置く
  - セッションコード（COP407）は入れない
  - 「セッションを聞いて学んだことのまとめ」だと分かるようにする
  - 学んだことは、セッション固有の用語（Build-time context など）ではなく、誰がいつ役立てられるかが分かる言葉で書く
  - 形は「〜を議論する Code Talk で学んだ〜」。どんなセッションか、学んだことが何かの両方が分かるようにする
  - 「re:Invent 2026」のあとは「の」ではなく半角スペース
- 導入文の方針（2026-12-09 指摘）
  - 「まとめます」で段落を分ける
  - 過去のセッションなので、セッションの主張や流れは過去形（「〜というものでした」）で書く
  - 「〜との関係も整理します」のような抽象的な予告ではなく、主張を実現するために、どのサービスで何ができるかを具体的に書く
  - ただし長くしない。「そのためのアプローチとして、〜という手法や、〜（サービス名）で〜する方法などを学びました」程度に収める
- 本文の書き方（2026-12-09 指摘）
  - 各セクションの最初の文で、そのセクションの主張を 1 文で書く。補足は後の文・段落で書く
  - セクションの文章量は増やさない
  - 段落も同じ。段落の最初の文でその段落の主張を短く述べ、後に補足を書く。1 段落 1 メッセージ
  - 「やっていた」で止めず、それでどうしたか・どうしようとしたかまで書く
  - 冒頭の一文には、それをやると何が嬉しいかまで書く。手順やリストの各項目も「何のために」とセットで書く
  - 読者は前から順に読むとは限らない。前のセクションで導入した用語（design、build など）に頼らず、そのセクションだけ読んでも分かるように書く。要約のような単独で読まれる場所では特に注意
  - 「A は B です」が「A を B として書け」なのか「A とは B のことだ」なのか、どちらにも読める書き方をしない
  - 「これ」「今の」のような指示語や、「」で括っただけの言い回しで済ませない。何を指すかを具体的に書く
  - 「エージェントに聞かせる」のような端折った比喩は使わない。誰が誰に何をして、何のためかを書く
  - 見出しには、論理の中での役割を「最初の問い：」「提案：」のように付ける
  - 役割の言葉は自然な日本語にする（「証拠」ではなく「実演」）。「違いはコンテキストだけの〜」のような長い連体修飾も避ける
- 「ブループリント」には AWS の公開情報がないので、リンクは付けない（2026-12-09 確認）
- AI-DLC の公式紹介記事：https://aws.amazon.com/blogs/devops/ai-driven-development-life-cycle/ （AWS DevOps Blog「AI-Driven Development Life Cycle: Reimagining Software Engineering」）
- サービスの正式名称（2026-12-09 確認）
  - Amazon CloudWatch Omni（2026-09 GA。re:Invent 2026 で機能追加）
  - AWS Ops Agent（2026-12-02 に AWS DevOps Agent から改名。CLI/API/IAM は devops-agent のまま）。Constellations は公式の詳細を確認できていない
  - AWS Emulator（OSS、GitHub aws/aws-emulator、CC0）
  - Amazon CloudWatch の unified data store（2025-12-02 発表。AWS の表記は小文字）
  - AWS Context（re:Invent 2026 で GA。オントロジーはプレビュー）
  - PACE は現在「AWS Prototyping and AI Customer Engineering」。FDE という AWS の公式プログラム名は確認できていない（セッションでの言い方）
- セクションの小見出しが多いときは、親セクションの地の文に、小見出しと 1:1 対応したまとめの表を置く
- 小見出しで段階やカテゴリに分けて話を進めるときは、親セクションの最後に前振りを置く
  - セクションの冒頭は「登壇者の答えは」のように前提を飛ばして入らない。そのセクションがセッションの中でどういう位置づけかが分かる一文から入る（例：「セッションは、〜という話から展開されていきました」）
  - 読者が知らない固有名詞や業界用語（Jeopardy、「ページ」など）、現地の背景がないと分からない言い回し（「月曜から」など）は、日本語で説明するか言い換える
  - 「この記事では〜の順に整理します」のような、書き手がやったことの説明は書かない
  - 登壇者の個人名は書かない（記事でも NOTES でも）
- 写真：アカウント ID、メールアドレス、登壇者のハンドル名を含む URL はマスクする（デモ用でも）。参加者の顔はこの程度の写り方なら問題ない
- 写真は、文章ばかりにならないように各章に散らして入れる。スクリーン部分を中心に切り抜く
- 写真の使い分け（第1回）：3 章 IMG_8203、6-1 IMG_8210 / IMG_8204、6-2 IMG_8207、6-4 IMG_8214、7-1 IMG_8211、8 章 IMG_8212 / IMG_8206、9 章 IMG_8215。未使用：IMG_8208（8207 とほぼ同じ）、IMG_8209、IMG_8213
  - セッションの内容を書くときは、セッション中に起きたことと混同されない言い方にする（例：「障害対応を速くするセッション」はセッション中に速くしたように読めるので避ける）
- 読者：AWS で運用やオンコールをしている人、AI エージェントを障害対応に使いたい人
- ゴール：「障害が起きてから足すのではなく、作るときに運用のコンテキストを用意する」という考え方と、その進め方（3 段階、skill の作り方・配り方・検証の仕方）が分かる
- 差別化：サービスの紹介ではなく、ツールに依存しないプロセスを中心に、論理の順番で整理する
- 検証：なし（phase は `poc_completed` にして執筆に入る）

### 第2回の企画（2026-12-11 決定）

- 記事 ID：`02-session-report`
- 読者ターゲット：Code Talk に参加してみたい人。Code Talk とはどんなものか、re:Invent のセッションはどんな雰囲気かを知りたい人。第1回を読んだかどうかは問わない
- 記事のゴール：読者が「Code Talk に参加するとこんな体験になる」とイメージでき、参加するときの準備まで分かること（入るまで、会場、進み方、Code Talk ならではの見どころ、英語）
- 差別化ポイント：第1回は学んだことを論理の順で書いた。第2回はその場で何が起きたかを時系列で、参加者の目線から書く。英語が聞き取れない日本人参加者の正直な体験談。写真がないデモの場面は文字起こしから書き起こす
- 検証で確認すべきこと：なし（サービスを触る検証はしない）

- 構成の軸（2026-12-11 企画レビューで決定）：「Code Talk 参加体験記」の 1 本にする。入るまで → 会場 → 進み方（4〜5 場面）→ 見どころ → 英語と準備。デモの時系列は場面の要約にとどめ、セッションの主張は第1回へのリンクで済ませる
- 企画レビューの反映（2026-12-11）
  - 文章（時系列と体験談）が主役。第1回で使った写真は、キャプションを「このときスクリーンにはこれが映っていた」という場面の説明にして使い回す
  - イメージ図やコンソールのスクリーンショットは、下書きのあとで足りなければ判断する
  - 録音して Claude に解説させたことは、筆者の事実として書くだけにし、準備として勧める書き方はしない
  - 掛け合いは、ロールプレイの形式と聞き取れた例にとどめ、細かくは分からなかったと正直に書く
  - ディレクトリ構成は、第1回では書かなかった筆者の感想（構成から何が見えたか）として書く。「今回の Code Talk では」と 1 回分の体験だと分かる書き方にする
  - 参加したい読者向けに短く入れる：ほかのセッション形式との違い、レベル 400 の意味、walk-up の実情、PC は不要、Q&A の枠はなかった、クイズはスマホで参加、Code Talk は後から動画で見られない
  - 英語は「その場ではほぼ分からず、後から復習して分かった」という流れのまま書く。スライドや画面は英語が分からなくても追えた点も書く
  - 締めの言葉は引用して紹介し、解釈は「私はこう受け取った」と 1 文で書く

- 構成の調整（2026-12-11 ユーザー指示）
  - 筆者の感想は独立したセクションにせず、場面ごとに書く（ディレクトリ構成の感想も IDE の場面に入れる）
  - 英語のセクションで一番大事なのは「英語が分からなくても、関心のある話題（運用、運用でのエージェントの活用、開発サイクルの効率化）だったので楽しめた」こと
- 写真（第2回）：会場全体（第1回と同じ IMG_8205 の加工済み画像）、冒頭スライド IMG_8203、Omni のアラートと Ops Agent の調査 IMG_8208（URL をマスク。撮影 11:02）、IDE とリポジトリのツリー IMG_8209（11:04）、旧名のままの DevOps Agent のスライド IMG_8213（11:14）、最後のスライド IMG_8215
- IMG_8213 は「AWS DevOps Agent」の全体像のスライド。前日に Ops Agent へ改名され、登壇者が「名前の変更が速すぎてスライドを直す時間がなかった」と話していた

#### ヒアリングの記録

- クラウドビルダーズ Advent Calendar 2026 の 11 日目。冒頭に第1回と同じ形で書く
- 読者ターゲット：第1回を読んだかどうかは問わない。Code Talk に参加してみたい人、Code Talk とは何か・re:Invent のセッションはどんな雰囲気かを知りたい人
- セッションの主張は第1回で伝えきった。第2回は「その場で何が起きたか」と Code Talk という形式の体験を伝える。主張の説明は第1回を適宜参照する
- 筆者の感想は適宜挟む
- 伝えたいこと（ユーザーの記憶）
  - 参加者が発言する形式ではない。英語が話せなくても大丈夫。ただし一般的な座学のように話を聞く形式なので、英語の聞き取りか、文字起こしと翻訳の準備は必要。筆者は早押しゲームにも参加しなかった
  - デモは急に始まり、何が起きているのか分からなかった。そのため写真がほとんどない。画面の様子は文字起こしから書き起こし、筆者が記憶と照合する
  - 登壇者 2 人がエンジニア役と顧客（事業者・事業部門）役に分かれ、実際の現場のロールプレイのように進んだのが良かった
  - 雰囲気は和やか。ジョークが出ると会場がふふっと笑う
  - Code Talk ならではの面白さは、ディレクトリ構成を見せてくれたこと。ディレクトリ構成から考え方が見える
- 締めの言葉「経験に圧縮アルゴリズムはない」は、筆者には本題とのつながりがまだ分かっていない
- 締めの言葉の前後（文字起こし）：「ツールやサービスは一面にすぎない。本当に大事なのは皆さん自身と経験。経験に圧縮アルゴリズムはない。皆さんにはそのコンテキストがある。さあ作り始めよう」。テーマの「コンテキスト」にかけた締めと解釈できるが、登壇者は本題との関係を説明していない。記事では紹介にとどめ、つながりは解釈として書く
- ヒアリング（2026-12-11）
  - 予約なし。人気がありそうなので 1 時間前から walk-up の列に並んだ。満員になり、入れなかった人もいたと思われる
  - 部屋は 100 人くらい。高さ 2 m 強のスクリーンが 2 つ（IMG_8205 に写っている）。写真では、客席は机付きでノート PC を開いている人もいる
  - 英語は単語がところどころ分かる程度で、内容はあまり分からなかった。録音を何回かに区切って Claude にアップし、解説してもらいながら聞いた
  - 顧客役が聴講者に向けて質問する部分は少し聞き取れて、今どういう話なのか雰囲気だけ分かることがあった
  - 掛け合いは、英語が分からずどの話のときか結び付かない。「Omni と Ops Agent の画面を行き来するのは嫌だ」は聞き取れて、ふふっとなった（文字起こし：「コンソールを切り替えるのが好きな人はいますか？ 誰もいませんよね」）
  - Q&A の特別な枠はなかった。終了後に質問に行く人はいたと思うが、筆者はすぐ会場を出た

### 第4回の企画（2026-12-23 検討中）

- ユーザーのアイデア：Ops Agent の導入を考えている人向けに、(1) 他のサービスと比べてどうか、(2) ローカルから Claude Code や Codex で障害を調査するのとどう違うか、をまとめる
- 他サービスの選定基準：日本でのサービス提供状況、日本語の技術記事の数、日本語ドキュメントの多さなど、日本での注目度とサポート・コミュニティの活発さ
- ローカルのエージェントとの違いの例（ユーザー）：Ops Agent は自律的に動く、AWS マネージド、ハーネスとして自律的な学習（コンテキストの蓄積）や AWS に特化した運用ノウハウが組み込まれている、料金が AWS 利用料として請求される。同じところも同じと述べる
- どちらの比較も、比較観点が偏らないよう俯瞰的に広く出す（ユーザー指示）
- 決定（2026-12-23）
  - 机上の比較にとどめる。検証したいことが出たらピンポイントで検証してもよいが、今は予定なし
  - 1 本の記事。軸は「Ops Agent の特徴と代替手段との比較」
  - コンセプト：システム運用にエージェントを活用する手段を広く俯瞰する（ユーザーの知識レベルもまだ高くない）。Claude Code / Codex＋ops 用スキル、ops 特化の OSS エージェント＋LLM の API キーなども選択肢に入れ、ほかの選択肢がないかも検討する
  - 読者が持ち帰るもの：システム運用にエージェントを活用する場合の選択肢を俯瞰的に知れる。その先に「自分の組織・システム・チームならどれを選ぶか」がある
  - 前提：システムは AWS 上に構築されている
  - 比較観点の表現：「動き方」「データの扱い」のような曖昧な語は避け、「成熟度」「拡張性」のような名詞にする
  - 第3回の記事に実際の請求額（0 ドル）は追記しない
- 公開：2026-12-24 23 時（JST）。アドベントカレンダー 24 日目
- 比較観点に追加（ユーザー指示）：AWS 環境へのアクセスの認証方法・クレデンシャルの管理、破壊的な操作を防ぐガードレール。「権限管理」を「認証とクレデンシャル管理」と「ガードレール」の 2 つに分ける案
- 調査の進め方（ユーザー提案、2026-12-23）：概況の調査なので「観点の地図」を作り、台帳を埋めていく。調べる → 疑う（別のサブエージェントが出典の照合・反証・抜け漏れ探し）→ 穴だけ調べ直す、を最大 3 周。終了条件は「全マスが埋まり重要な主張は一次情報か独立した 2 出典で確認」「2 周続けて新発見なし」「3 周」のどれか。調べる役と疑う役は常に別のサブエージェント
- 地図 v1（ユーザー合意）：poc/04-ops-agent-alternatives/map.md。運用の範囲は日常の運用（コスト、パッチ、デプロイ）も含む。分類の原則は「ハーネスを誰が作り、どこで動かすか」（R1 クラウド事業者マネージド、R2a SaaS 監視、R2b SaaS インシデント管理、R3 汎用エージェント、R4 運用特化 OSS、R5 自作）。組み合わせのパターン、対象外とその理由は別の節。観点は 5 グループ 23 個（Ops Agent に有利な偏りを避けるため、ロックイン、カスタマイズ性、費用の上限などを追加）。調査の品質と応答時間は机上で比べられないので外す
- 台帳：poc/04-ops-agent-alternatives/ledger.md（書き込むのはメインエージェントだけ）
- 1 周目の調べる役（4 並行）完了：台帳 404 行（R1＋概況 82、R2 105、R3 96、R4・R5 121）。全行で 23 観点を埋めた。訂正：AWS MCP Server は東京を含む 6 リージョン追加、AWS 公式 SRE サンプルは LangGraph 製、OpenSRE は既定でサインインとホスト版モデル、New Relic Autopilot は 2026-07 GA、Paige の日本語は 2026-03 GA
- 1 周目の疑う役（2 並行）完了：約 170 行を出典と照合。不一致・記載なし 24 件を台帳で「要訂正」とし、訂正の表を台帳の末尾に付けた。穴は R1・R2 で 46 件、R3〜R5 で 62 件
  - 主な訂正：PagerDuty Essential は年 12,000 ドル・25 席・2.5 万イベント・5,000 AI Actions、Datadog Bits Remediation はプレビュー、PagerDuty の生成 AI は既定で有効、Codex on Bedrock は 2026-06-01 GA、AWS MCP Server の read-only モードでは API ツール（run_script）が隠れて API を呼べない、K8sGPT に承認モードなし、AWS MCP Server の東京追加は 2026-09-30
  - 公平性：R1 はユーザーガイド全文と筆者の検証で裏づけたが、R2 は製品ページ数枚で「記載なし」が多い。記事では「未確認」と「ないと明記」を書き分ける。データの保管場所は Ops Agent の日本推論だけを強調しない（CloudWatch investigations は東京でも米国で推論）。「大阪非対応」は Agent Space を作れないだけで、東京から大阪のリソースは調べられる
- 2 周目（調べ直し 2 並行＋疑う役 1）完了：176 行を追加し、1 周目の 109 行を置き換え。疑う役が 70 件を照合し、不一致・一部不一致 7 件。分類単位で未確認のマスが 4 つ（R2a 請求先、R2b 監査ログ、R2b マルチアカウント、R5 調査範囲）、製品単位で約 25 残った。2 周目に新しい発見が多かったため、範囲を絞って 3 周目（最終）を実施
  - 2 周目の主な新発見：Ops Agent は MCP ツールを分類せずに登録すると承認なしで実行、Organizations から取り込んだアカウントでは対処計画の変更がすべて手動、Ops Agent は SOC・ISO・HIPAA の対象。Datadog の AI 委託先はすべて米国でデータ保持ゼロ、ISO 42001 に Bits AI を含む。New Relic は日本語ブログ（国内で推論）と AI 規約（米国・EU での処理に同意）が食い違う。PagerDuty の AI は既定で有効、価格改定、枠超過は購入クレジットから自動引き落とし。Codex on Bedrock は東京から Global CRIS だけ。Copilot のデータレジデンシーに日本はない。Agent Toolkit に SSM Patch Manager の skill。AWS MCP Server の read-only モードでは AWS API を呼べない。claude -p は信頼していないフォルダでもフックと MCP を実行。Copilot CLI のセッションは監査ログに入らない。Anthropic の個人プランの規約と CI 向けの案内が食い違う
  - 1 周目の疑う役の誤り：Datadog の 1 回あたりのクレジット数は公式の料金ページにあった
- 3 周目（調べ直し 1＋疑う役 1）完了。終了条件「3 周に達した」で調査を終了（2026-12-23）
  - 3 周目で 30 行を追加（誤りの訂正 9、分類の穴 10、製品の穴 11）。新発見：PagerDuty Paige は外部 ID つき IAM ロールで AWS に接続（長期キーなし、1 接続 = 1 アカウント）、New Relic 日本リージョンの GA は 2026-09-01
  - 最後の検証で直したもの：G008 の Marketplace の課金項目名は「Robusta」、G022 の Claude Managed Agents for Bedrock の公開プレビューは 2026-12-02、G007 に「Daybreak の GPT-5.6 系は東京で使えない」を追記、E055・E073（R2b のデータの保管場所）を置き換え済みから復元
  - 網羅表（6 分類 × 23 観点 = 138 マス）：○ 134、△ 3（R2b マルチアカウント、R4 第三者認証、R2a 日本語対応）、× 1 → E055・E073 の復元で ○。詳細と「記事で未確認と明記する項目」の一覧は poc/04-ops-agent-alternatives/final-check.md
  - 使ったサブエージェント：枠の検証 1、1 周目 4＋2、2 周目 2＋1、3 周目 1＋1（計 12）
- 記事の比較の書き方（2026-12-23、ユーザー合意）：案 C。本体の比較は分類ごと。選ぶときに効く製品の違い（データの保管場所、料金の単位、日本語対応など）だけを分類の中で補足する。Ops Agent は記事の軸なので、製品として詳しく書く
- 調査結果への評価（ユーザー）：詳しく、観点のバランスがよく、裏付けもしっかりしている。分類の仕方も納得
- 方針（2026-12-23、ユーザー指示）：記事はいつ読まれるか分からないので、設計思想・アーキテクチャレベルの特徴と、今できていないだけ・提供していないだけと思われる点を区別する。今できていないだけのものを重く見て「ダメ」と評価しない（例：普通の CloudWatch アラームから直接起動できない、は今後できるようになるかもしれない）
- 区分（2026-12-24、ユーザー合意）：台帳の主張を A 設計上の特徴（本体の比較・評価の根拠に使う）、B 現時点の提供状況（「2026 年 12 月時点」と日付を付けて後半の別表にまとめ、評価の決め手にしない）、C どちらとも言えない（「現時点ではこうなっている」と書き、評価の決め手にしない。例：Ops Agent のモデル選択、費用の上限）に分ける。結論は「どれが優れているか」ではなく「誰が何を引き受けるか」の違いを中心にする
- 構成（2026-12-24、ユーザー）：トップダウンで簡潔な構成はよい。ただし前半で「なぜこの問いを持つのか」「Ops Agent とは」「運用をエージェントにサポートさせるとはどういうことか」をすり合わせる必要がある。検索で来る人を想定して導入を考える
- 執筆のルール（2026-12-24、ユーザー指示）
  - 各セクションの文章は、これまでのブログ執筆での指摘（NOTES の第1回〜第3回の指摘、書き方のルール）を守れているかを、サブエージェントにチェックさせてからユーザーに回す
  - 読者は F 型の視線で読む（最初の文は読む、最初の段落は流し読み、あとは縦にざっと流して読みたいセクションを探す）。途中のセクションから読み始めても話が分かるようにする。長い説明の繰り返しは不要で、前の段落への軽い参照や、語の軽い説明・特徴の前置きでよい
- 記事の構成（2026-12-24、ユーザー合意）
  - 想定する検索：「AWS Ops Agent とは／比較／料金」「障害対応 AI エージェント」「AI SRE 比較」「Claude Code 障害調査／AWS 運用」「Datadog Bits AI」「PagerDuty AI」。共通の疑問は「選択肢が多すぎて違いが分からない」と「運用をエージェントに任せるの中身が人によって違う」
  - 導入・要約：運用に AI エージェントを使う手段は 6 つに分かれ、違いは「誰が何を引き受けるか」にある
  - 1. 運用に AI エージェントを使うとは：エージェントが調査と整理、人が判断と実行という分担が基本（図 1：運用の流れと役割分担。第3回の体験を 1 文）
  - 2. この記事で比べること：「AI が調べる」という同じ看板の裏で誰が何を引き受けるかが違う。前提（AWS 上、2026 年 12 月時点の公開情報、机上の調査）、範囲、Ops Agent の 2〜3 文の説明（第3回の調査報告の画面）
  - 3. 選択肢の全体像：ハーネスを誰が作りどこで動かすかで 6 つに分かれる（図 2：6 分類の責任分担図。記事の中心）
  - 4. 分類ごとの特徴（メイン）：各サブセクションの冒頭に形をそろえた小さな表（一言、代表例、任せられること、引き受けること、向いている組織）
  - 5. 観点ごとの比較（メイン）：設計上の特徴だけで、観点のグループごとに表を 3〜4 枚
  - 6. Ops Agent の位置づけ：エージェント本体を AWS が引き受ける代わりに、利用者が変えられる範囲は限られる（図 2 を再掲して Ops Agent の列を強調、第3回の対処計画の画面）
  - 7. 組み合わせのパターン：手段は排他的ではない（図 3：Ops Agent を中心にした組み合わせの図）
  - 8. 2026 年 12 月時点の提供状況：日付付きの表。未確認もここで明記
  - さいごに：所感
  - 図のルール：分類ごとの色をすべての図と表でそろえ凡例を付ける。図 2 は「提供者が担う／利用者が担う」の 2 色。アイコンと番号を使う
  - 途中から読む人のため：各セクションの最初の一文で結論、各サブセクションの冒頭に分類の 1 行の説明、用語は出てくるたびに括弧で短く言い換え
  - 進め方：企画レビューの指摘はメインエージェントが方針を立てて反映し、下書きと一緒にユーザーに見せる（方針を大きく変える指摘だけ先に知らせる）

### 第3回の企画（2026-12-16 検討中）

- 公開：2026-12-17 23 時（JST）までに公開できればよい
- 方針：AWS Ops Agent を軸にする（Omni は絡めてもよいが、記事が長くなりすぎない範囲で）。「Ops Agent を試してみた」だけでは面白みがないので、シリーズならではの問いを立てて検証する
- 問い：Ops Agent でも、skill（runbook）を渡すと障害の調査は速く、正確になるのか。会場のエージェントの競争（ローカルのエージェント、137 秒対 183 秒）を Ops Agent で再現する（案 A。ユーザー合意）
- 題材：ゲームではなく、読者が普段作っていてイメージしやすい EC サイト
- 差が出なかった場合も学びとして扱い、なぜ差が出なかったかを考察する
- 技術的に実現できるかは、取りかかる前に調べる。ユーザーは AWS にログインできる
- 押さえるべきポイントを見極め、曖昧なところを決めてから取りかかる（ユーザー指示）
- 記事の主役（2026-12-16 ユーザー指示）：セッションで紹介された構成で Ops Agent を使ってみたことと、その所感。skill のありなしの比較（時間、コンテキスト使用量など）は評価の軸の 1 つにすぎない
- 比較の条件：違いは skill だけ。テレメトリ、アラーム、コードへのアクセスは両方同じ
- skill なしの側にメモリが溜まって賢くなっても、それも結果として受け止める。差が出なければ、なぜかを考察する
- 料金：org のアカウントなので無料枠はない前提。予算は 50 ドルまで。かかった費用も記事で伝える
- Omni は扱わない（Ops Agent が主役）
- 業務の設定：食品の通販サイト。外部の決済サービス（決済代行）を使い、支払い画面へリダイレクトする。決済手段はカード、コンビニ払い、後払い。リダイレクトの途中で離脱して完了しないこともよくある
- 障害のシナリオ：決済完了の通知（Webhook）の署名検証用の鍵の設定ミスで、本物の通知を不正として弾く。ユーザーは支払ったのに注文が「決済待ち」のまま。汎用の監視（5xx、レイテンシ）では見えにくく、署名違反は 4xx と WARN ログとして出る。ビジネスとしては決済の完了率（決済待ちの滞留）を見るべき、という整理（ユーザー合意）
- 画面も作る（イメージしやすいため）：商品一覧、注文、決済サービスの支払い画面（モック）、注文完了、注文履歴
- アラームからの自動調査：CloudWatch アラームから Ops Agent を直接起動する公式の手段は見当たらない。公式の re:Post 記事の「アラーム → EventBridge → Lambda → Ops Agent」でつなぐ。セッションのデモは、Omni の alert に組み込まれた自動起動の設定（後述の調査）で動いていたと考えられる。今回は Omni を扱わない方針のため、EventBridge でつなぐ

### 第1回の骨格（2026-12-09 決定）

0. （2026-12-09 追加）「re:Invent と Code Talk とは」：いきなりセッションの中身に入ると読者がついて来られないので、超短く説明する。re:Invent は一言と、現地レポート記事（https://www.cloudbuilders.jp/articles/8039/ 「英語が聞き取れなくても楽しむ re:Invent 2026 現地レポート1（AI エージェントで準備〜初日編）」）へのリンク。Code Talk は一言と会場写真（IMG_8205）

セッションの時系列ではなく、論理の順番で書く（実際のセッションは、ツールのデモが先でプロセスの話が後半だった）。

1. 問い：なぜ障害対応は長引くのか
2. 答え：必要な情報（コンテキスト）が、必要なときに手元にないから
3. 今のやり方の問題：計装、アラーム、runbook を困ってから後付けしているので、障害のときにコンテキストがそろっていない（「間に合わない」は、まとめの発言「問題が起きたときに慌てる時間が減る」から導いた解釈。登壇者が明言したのは「後追いで足すのでコードが複雑になる」）。ブループリントでカバーできるのは共通部分だけ
4. 実演：エージェントに与えるコンテキストを変えて比較。違いはコンテキストだけで、速さと費用に差が出た
5. 提案：Build-time context。design → build → PR 前の検証の 3 段階。IaC でリポジトリに残るので、知識が積み上がる（compounding context）
6. 具体例：skill（runbook）の作り方、配り方（`ops/skills` から、ローカルにはシンボリックリンク、Ops Agent には IaC で）、検証の仕方（skill が前提にしているテレメトリが出るかを試す）
7. AWS の支援：CloudWatch Omni、Ops Agent、AWS Emulator、UDS、AWS Context、PACE/FDE、各種ワークショップ、1 月に出るホワイトペーパー

## 方針

<!-- 検証の方針・技術選定の理由をここに記録 -->

### 02-session-report（2026-12-11 決定）

- サービスを触る検証はしない。代わりに材料の集め方と記憶との照合の仕方を決める
- ゴール：当日の流れを時系列で再現し、各場面に写真を対応させる。写真がない場面は文字起こしから書き起こし、筆者の記憶と照合する
- 手順
  1. 文字起こし（recording_00_ja）から時系列の骨格を作る
  2. 写真の空白をどう埋めるかは下書きを見てから決める。候補は、デモ画面のイメージ図（「イメージ図」と明記して実物と区別する）と、自分で撮ったマネジメントコンソールのスクリーンショット（screenshot スキルで撮影・マスク）
  3. 写真は第1回と同じルールで加工する（アカウント ID、メールアドレス、登壇者を特定できる URL をマスク。スクリーン部分を切り抜く）
- 成果物：NOTES.md に時系列の骨格と写真の割り当て表。足りない画像のリスト（下書きのあとで判断）
- 写真は番号順が撮影順。文字起こしとの対応
  - IMG_8203：冒頭スライド（会場への問いかけ）
  - （写真なし）：早押しクイズ、障害の発生、エージェントの競争。デモが急に始まり撮れなかった
  - IMG_8204：Omni のダッシュボード（Omni の紹介）
  - IMG_8205：会場全体とスクリーンの Ops Agent の設定画面（Ops Agent の紹介）
  - IMG_8206：Ops Agent の調査結果
  - IMG_8207 / 8208：Omni のアラート詳細（Omni に戻る）
  - IMG_8209：IDE の design.md と左側のディレクトリツリー（`.claude`、`.github`、`.omni`、`docs`、`ops`、`packages`、`race-runs` など。画面の時刻表示 11:04）。第1回では未使用
  - IMG_8210：design コマンドの運用計画
  - IMG_8211：SKILL.md
  - IMG_8212：Omni の全体像のスライド（まとめ）
  - IMG_8213：未確認（HEIC）
  - IMG_8214：compounding context のフライホイール
  - IMG_8215：最後のスライド

### 調査：re:Invent の公式情報（2026-12-11 確認）

- 録音・撮影のルール：AWS Event Terms（https://aws.amazon.com/events/terms/）と AWS Code of Conduct（https://aws.amazon.com/codeofconduct/）には、参加者がセッションを録音・撮影してよいかどうかの記述はない。参加者向けの撮影ルールは、他の参加者のバッジを撮影しないこと（Code of Conduct 9 項）だけ。Event Terms の録音の条項は、AWS が参加者を撮影・録音する権利について
- オンデマンド配信：know before you go と FAQ によると、後から見られるのはキーノートとブレイクアウトセッションのみ（"Recordings of keynotes and breakout sessions are available on demand after the event"）。Code Talk は対象として書かれていない
- セッション形式（https://aws.amazon.com/events/reinvent/sessions/how-youll-learn/）
  - Watch and learn（講義形式）：Breakout sessions、Lightning talks
  - Work alongside experts（質問や議論ができる形式）：Chalk talks、Code talks、Builders' sessions。説明は "Interactive formats where you ask questions, discuss architecture, and code alongside AWS engineers and practitioners."
  - Build it yourself（ハンズオン）：Workshops、Labs、Gamified learning
  - FAQ の説明：Code talks は "code talks with live demos"、Chalk talks は "chalk talks where architects diagram solutions in real time"
  - レベル 400："Advanced implementation: Expert"。"Choose based on your experience with the topic, not your job title."

### 調査：Ops Agent の比較対象の候補（2026-12-23、サブエージェントの Web 調査）

- 推奨：Datadog Bits AI SRE（現 Bits Investigation。2025-12 GA、日本法人、国内事例・日本語検証記事が最多）、Azure SRE Agent（2026-03 GA、東日本・西日本対応、日本語 Learn、日本語記事は Ops Agent に次ぐ。常時課金＋トークン従量）、PagerDuty Paige（2026-11 GA、日本法人が国内展開。Ops Agent と組み合わせる関係にもなる）、Waroom（国産、2026-11-30 リリース、β 相当、追加費用なし）または New Relic Autopilot（2026-07 GA）
- 不公平になるため外す：Gemini Cloud Assist investigations（プレビュー、条件付き、データ所在地の注意）、Elastic nightshift（プライベートプレビュー）、Dynatrace 自律版（提供予定）、incident.io / Rootly / Resolve.ai / Cleric（日本の情報がほぼない）、Mackerel（AI 調査機能が製品化されていない）
- 日本語記事の目安（Qiita API の件数）：Ops Agent（DevOps Agent）本文 241 件、Azure SRE Agent 40 件、Bits AI SRE 10 件、Paige 1 件
- 未確認：Bits AI SRE の AP1 対応、Azure SRE Agent の日本語応答、Ops Agent の日本語 UI（Paige の日本語は 2026-03 GA と判明）
  - https://www.datadoghq.com/ja/about/latest-news/press-releases/datadog-launches-bits-ai-sre-agent-to-resolve-incidents-faster/
  - https://learn.microsoft.com/azure/sre-agent/supported-regions
  - https://support.pagerduty.com/main/changelog/sre-agent-is-generally-available

### 調査：AWS 上のシステムで運用にエージェントを使う選択肢の俯瞰（2026-12-23、サブエージェントの Web 調査）

- 分類案（6 分類、重複なし）
  - A. AWS マネージドの自律調査エージェント：Ops Agent、CloudWatch investigations（Ops Agent への誘導あり。関連 API の利用料のみ。月 150 件・同時 2 件）、CloudWatch Omni
  - B. SaaS の AI SRE：Datadog Bits AI SRE、PagerDuty Paige、Waroom、New Relic
  - C. 汎用コーディングエージェント＋運用用 Skills・MCP（対話）：Claude Code、Kiro CLI（旧 Q Developer CLI）、Codex CLI、Copilot CLI ＋ AWS MCP Server（2026-05 GA、追加料金なし。2026-10 に東京を含む 6 リージョンを追加、大阪は対象外）、Agent Toolkit for AWS（Skills＋プラグイン）、awslabs/mcp（cloudwatch、cloudtrail、aws-api など）、Ops Agent の MCP/A2A（2026-06 公開。Claude Code プラグイン、Kiro power）
  - D. 汎用エージェントを headless で自動起動：Claude Code `-p` / Agent SDK / GitHub Actions（use_bedrock）、Codex exec、Kiro CLI headless を EventBridge → Lambda/CodeBuild で。実例はコミュニティ中心（Poirot など）。自動化には API キー推奨（サブスクの規約に注意）
  - E. 運用特化 OSS＋自前の LLM：HolmesGPT（CNCF Sandbox、Bedrock・AWS MCP 対応、スター約 4.2 千）、OpenSRE（Tracer、スター約 1.8 万。既定ではサインインとホスト版モデルを使う）、K8sGPT（EKS 向け）。Keep はアラート集約（2025-05 Elastic 買収）
  - F. AWS 上で自作：Bedrock AgentCore＋Strands Agents（公式ブログ・サンプルあり、日本語版も。ただし公式の SRE マルチエージェントのサンプルは LangGraph 製）
- 周辺：DevOps Guru は 2026-10-29 新規受付停止（移行先に Ops Agent）、SSM Incident Manager は 2025-11-07 新規受付停止（移行先は PagerDuty など）。Amazon Q Developer（IDE）は 2027-04-30 終了で Kiro へ。Ops Agent の Slack/Teams 双方向チャット（2026-09）
- AWS 上のシステムが前提なので、Azure SRE Agent は対象外とみられる
  - https://aws.amazon.com/about-aws/whats-new/2026/05/aws-mcp-server/
  - https://github.com/HolmesGPT/holmesgpt
  - https://aws.amazon.com/blogs/machine-learning/build-multi-agent-site-reliability-engineering-assistants-with-amazon-bedrock-agentcore
  - https://docs.aws.amazon.com/devops-guru/latest/userguide/devops-guru-transition.md

### 調査：CloudWatch Omni からの Ops Agent の自動起動（2026-12-16、公式ドキュメント）

- Omni の alert の作成・編集フォームに「Auto-trigger an investigation with your agent」がある。agent と severity を選び、選んだ severity で breach すると Omni が調査を始める。Omni 自身の integration（invocation role）で動き、EventBridge を経由するという記述はない
  - https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/omni-alerts.html
  - https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/omni-investigate-with-the-aws-devops-agent.html
- 前提：Omni の space に Agent Space（同じアカウント・リージョン）を接続する。Omni の alert は CloudWatch アラームとは別物
- 普通の CloudWatch アラームから Ops Agent を起動するネイティブのアクションはない。公式の起動方法は組み込み連携、Webhook、手動。EventBridge/SNS ＋ Lambda で Webhook か CreateBacklogTask を呼ぶのは re:Post の実装例
- Ops Agent の EventBridge 連携は出力側のみ（source `aws.aidevops`）
- Omni は東京リージョン対応（12 リージョン）。Omni Alerts と investigation agent は追加料金なし。取り込み・保存・分析に料金、30 日・$1,000 の無料トライアルあり
- 第2回 5-3 の「アラームから自動で調査」も、この Omni の機能と考えられる

### 調査：AWS Ops Agent の実現性（2026-12-16、サブエージェントによる公式ドキュメント調査）

- 提供：2026-03-31 GA。東京を含む商用 15 リージョン。申請不要。API/CLI（`aws devops-agent`）/IAM（`aidevops:`）は旧名のまま
  - https://docs.aws.amazon.com/devopsagent/latest/userguide/about-aws-devops-agent-supported-regions.md
- 料金：調査は $0.0083/agent 秒（約 $0.5/分）。公式例「8 分の調査 10 回で $39.84」。新規は 2 か月の無料トライアル（月 20 時間）。有料サポートの月次クレジットあり（Enterprise 75% など）。Fast agent の時間も課金
  - https://aws.amazon.com/ops-agent/pricing/
- 作成：コンソール、CLI、CloudFormation（`AWS::DevOpsAgent::AgentSpace` / `Association` / `Asset` / `Trigger`）。公式テンプレートはロール名が固定で、2 回デプロイすると衝突する
- skill：asset の種別 `skill`。SKILL.md 単体か zip。metadata は name / description / agent_types。CLI `create-asset` か CloudFormation でインライン可。ACTIVE/INACTIVE で切り替え可
  - https://docs.aws.amazon.com/devopsagent/latest/userguide/about-aws-devops-agent-managing-assets.html
- 調査の起動：Webhook、Web アプリから手動、API `CreateBacklogTask`（taskType INVESTIGATION）。CloudWatch アラームから直接起動する公式手段は見当たらない（EventBridge → Lambda → API の橋渡しが紹介されている）
- 結果の取得：`ListExecutions`（開始・終了時刻）、`ListJournalRecords`（推論ステップ、アクション）。Web アプリの Timeline にツール呼び出し回数と所要時間。recordType の一覧は未確認
- 制約：1 回最大 90 分、5 分無活動でタイムアウト、同時実行は 1 スペース 3 件
- 公平性のリスク：(1) skill なしのスペースにもメモリ（トポロジー、過去の調査からの学習）が自動で溜まる。フィードバックもメモリになる (2) triage で 20 分以内の既存調査に自動で紐付くことがある (3) Fast agent は既定で有効。両スペースでそろえる
- 未確認：同じアカウントを 2 つのスペースに monitor で関連付けられるか（可能と推測。最初に実機で確認）
- Omni：東京リージョン対応（公式の対応リージョン一覧。上の Omni の調査を参照）。今回は範囲と時間の都合で扱わない

### 03-ops-agent-ec-handson（2026-12-16 決定）

- ゴール：セッションで紹介された構成（runbook を skill としてリポジトリで管理し、IaC で Ops Agent に渡し、アラームをきっかけに自動で調査させる）を、EC サイトで試す。所感と、skill のありなしの比較を記事にする
- 構成（東京リージョン、AWS SAM）
  - 画面：商品一覧、注文、決済サービスの支払い画面（モック）、注文完了、注文履歴。API Gateway ＋ Lambda で HTML を返す
  - 注文 API：API Gateway ＋ Lambda（Python）＋ DynamoDB。注文を作ると「決済待ち」
  - 決済サービスのモック：Lambda。少し待ってから署名付きの決済完了通知（Webhook）を送る。失敗したら再送する
  - 通知の受け口：Lambda。署名を検証し、注文を「確定」にする。署名違反は 4xx を返し WARN ログ
  - 注文を流す仕組み：EventBridge Scheduler で決済手段を混ぜて数分おきに注文
  - 汎用の監視：API の 5xx、Lambda のエラー、レイテンシのアラーム（ブループリント相当）
  - 業務の監視：決済待ちの注文の数、一定時間内の注文確定率のカスタムメトリクスとアラーム
  - skill：`ops/skills/` に runbook を書き、CloudFormation（`AWS::DevOpsAgent::Asset`）で片方の Agent Space にだけ登録
  - Ops Agent：Agent Space を 2 つ。同じアカウントを関連付ける。アラーム → EventBridge → Lambda → 両方に同じ内容で調査を起動
- 手順
  1. 同じアカウントを 2 つの Agent Space に関連付けられるかを最初に確認
  2. 構築し、正常な状態で注文を流す
  3. 署名検証用の鍵の設定を誤った値に変えて障害を起こす
  4. 自動で始まった調査を記録（調査時間、原因が正解と合うか、調査の手順、費用）
  5. 復旧し、20 分以上あけて繰り返す（3 回ずつ。時間が足りなければ減らす）
- 正解の原因：Webhook 受け口の署名検証用の鍵（環境変数）が誤った値に変更されたこと
- 公平性：Fast agent の設定を両方でそろえる。フィードバックを送らない。試行は同じ日にまとめる
- 費用：Ops Agent 30 ドル前後（上限 50 ドル）。かかった費用を記録する
- 成果物：poc/03-ops-agent-ec-handson/ にアプリと IaC、skill、計測スクリプト。結果は NOTES.md
- 企画レビューの反映（2026-12-16、ユーザー合意）
  - 範囲を削る順番：画面は「注文」「決済モック」「注文履歴」の 3 つ。決済手段は混ぜない。汎用のアラームは 5xx の 1 つ。試行は 2 回ずつから始め、時間があれば 3 回
  - 区切り：12/16 中に Agent Space 2 つと skill だけで手動の調査が 1 回動くところまで。12/17 12 時で試行を打ち切る
  - 先に確かめること：同じアカウントを 2 スペースに関連付けられるか、ロール名の衝突、skill が読まれたか（journal で確認）、ListJournalRecords で取れる内容
  - skill は「決済待ちが溜まったとき」の汎用 runbook。原因の候補を 4〜5 個（決済サービス側の障害、通知が届かない、署名の失敗、DynamoDB の容量不足、注文を流す仕組みの停止など）並べ、署名の失敗はその 1 つ。途中離脱による正常な滞留は業務知識として skill に書く
  - 正解の判定基準（完全正解と部分正解）を試行の前に NOTES に書く
  - 暴走対策：起動用 Lambda に既定オフのスイッチ。AWS Budgets のアラートを 30 ドルと 45 ドル
  - アラーム：途中離脱は起こさず、注文は 1 分おき。「N 分以上決済待ちの注文が M 件を超えたら」の件数で判定
  - 評価：比較実験とは言わず数回の観察として書く。全試行の値を表で出す。主な軸は、skill の手順に沿ったか、何ステップ目で正しい仮説に当たったか、対処案は正しいか。コンテキスト使用量は取れなければ「取れなかった」と書く
  - 記事の軸：①構成とテンプレート ②自動で始まった調査の様子 ③skill が効いた場面と効かなかった場面 ④所感。時間の比較は表 1 つ。冒頭でセッションと同じところ・違うところを表にする（違い：Omni ではなく EventBridge の橋渡し、比較対象が Ops Agent）
  - 費用：調査時間 × 単価の定価の見積もりを、計算した時点つきで書く
  - セキュリティ：鍵は明らかなダミー。API に低めのスロットリング。公開前に削除
- 掲載前の確認項目：アカウント ID、Agent Space の ID、API の URL、ロールの ARN、鍵の値、メールアドレス
- 第3回の下書きへの指摘（2026-12-17、ユーザー。類似の問題が別の箇所にあれば一緒に直す）
  - 冒頭（1. AWS Ops Agent とは）にも画像を入れる。読者がぱっと見て Ops Agent の雰囲気が分かるもの。AWS 所有の画像を使う場合は出典を書いて引用する
  - なぜこの検証をするのか（着想、知りたいこと、解消したい疑問 → だからこれを検証する）を最初のほうに書く。いきなりやったことから入らない。着想にも図を付ける
  - 全体の構成の図に、どこで障害を起こすかも示す
  - 後片付けのセクションは不要
  - セッションとの対応表は不要。読者はセッションの内容を知らない前提で書く。前回までの記事やセッションの内容を知っている前提の箇所は構成を改める
  - アドベントカレンダーは 17 日目で合っている。第2回は https://www.cloudbuilders.jp/articles/8270/
  - 「確かめたいこと」は結論を先延ばしにせず、確かめたいことと結果を同じセクションに書く
  - 確かめたいことの軸は skill の有無ではなく、Ops Agent の使用感・所感（セッションの考え方で組み立てて使ってみる）。skill のありなしは軸の 1 つ。冒頭・図・タイトルもこの軸に合わせる
  - 図の色分けは、読者に区別してほしいものがあるときだけ使い、ルールを決めて凡例で示す。線と文字の枠だけの図は頭に入りにくいので、アイコンや番号などでぱっと見て分かる工夫をする
  - セクション・サブセクションには必ず本文（地の文）を書く。冒頭の一文でメッセージを端的に述べる。段落が複数なら、最初の段落が全体のメッセージ、次以降は補足・例という階層にする
  - サブセクションを持つセクションは、サブセクションに入る前に、サブセクションでどう展開するかを端的に述べる
  - 「組み立てられるか」のように、いつ・どこ・何が省かれた表現は読者が迷う。動詞だけで主語・目的語・修飾語がない表現は全体で見直す（記事・図とも）
- 後片付けのチェックリスト（記事の最後にも載せる）
  - [ ] EventBridge Scheduler を停止・削除
  - [ ] 起動用 EventBridge ルールと Lambda を削除
  - [ ] Agent Space と Asset を削除
  - [ ] SAM スタックを削除（API Gateway、Lambda、DynamoDB、アラーム）
  - [ ] CloudWatch のロググループを削除
  - [ ] AWS Budgets を削除

### 調査：原因の特定後に Ops Agent ができること（2026-12-17、公式ドキュメント）

- 変更系の操作（directed actions）は既定で無効。Agent Space の ElevatedActionsEnabled、アカウントごとの AgentElevatedRoleArn、AWS 管理の Supported actions のすべてを満たし、1 操作ごとに人が承認したときだけ実行する
  - https://docs.aws.amazon.com/devopsagent/latest/userguide/working-with-devops-agent-working-with-directed-actions.html
- Mitigation plan の実行（2026-12-02 追加）：1 ステージごとに承認（承認カードは 30 分で失効）。各ステージは Pre-validation → Apply → Verification。Goals を Met / Not met で確認。ロールバックは手順を示すだけで実行しない。第三者システムの変更は plan 内では常に手動ステップ
  - https://docs.aws.amazon.com/devopsagent/latest/userguide/production-operations-mitigation-plans-index.html
- 実行しない操作：削除系、permissions boundary の変更、iam:PassRole が要る操作、DESTRUCTIVE な 3P ツール
- 作業ごとの可否
  - 設定ミスの修正：承認つきでできる（Supported actions に入っていれば。Lambda の環境変数更新が入っているかはコンソールの View Supported Actions で要確認）
  - 再起動・スケール：承認つきでできる（EC2 の Start/Stop/Reboot、DynamoDB のキャパシティ更新が例）。DLQ の redrive などは不明（sqs:PurgeQueue は例にある）
  - デプロイのロールバック、PR・issue の作成、CI/CD の再実行（GitHub / GitLab / Azure DevOps）：チャットでの 3P directed action として承認つきでできる（2026-11-20 追加）
  - チケット：ServiceNow / PagerDuty は自動投稿と承認つき作成・更新。Jira はネイティブ連携なし（MCP でつなぐ）
  - Slack / Teams：調査ごとに要約カードを投稿・更新
  - AWS サポートのケース作成：Web アプリの Ask for human support から（調査ログを添付）。support:CreateCase が要る
  - ポストモーテム：調査結果を Markdown でダウンロードできる。Improvements ページで週次の再発防止の提案（自動実装はしない）
  - IaC のドリフト検出、ステータスページ更新、顧客連絡、SSM Automation：記載なし。外部の自動化は EventBridge の出力イベント（Investigation / Mitigation の完了など）でつなぐ
- 課金：Investigations、Evaluations、On-demand SRE tasks（chat）がいずれも 0.0083 ドル/agent 秒。mitigation の実行の課金区分は記載なし

### 調査：Ops Agent の調査を短く・安くする調整（2026-12-17、公式ドキュメント）

- 調査の深さ、最大時間、モデル、effort を指定する設定はない。1 回の実行は最大 90 分。開始時に選べるのは Priority（実行順）だけ
- チャットの「Balanced」はモデルの tier（Smart / Balanced / Fast）、「High」は thinking level（Low〜Max）。チャットだけの設定
- Fast agent はコンソールの Agent Space → Configuration でオフにできる。オフにすると調査時間（＝費用）は減るが、原因の速報が出なくなる。Fast agent の時間は調査時間として課金される
- AGENTS.md（INCIDENT_RCA / INCIDENT_MITIGATION 用）で範囲を絞るよう指示はできるが、効果は保証されない（未検証）。対処計画の作成は管理エージェントで、オフにする設定はない
- triage 用の skill に skip 条件を書けば、調査自体を起動させない（公式例：保守時間中の MEDIUM/LOW を skip）。20 分以内の重複は既存の調査に紐付く
- 月額の上限、予算、アラートの仕組みはない（get-account-usage の limit -1 は上限なし）
- 長い作業の切り出し：Mitigation plan の「Copy spec」（Agent-ready spec）を手元のコーディングエージェントに渡す。MCP（Kiro、Claude Code のプラグイン、Cursor）、A2A（CancelTask で調査を中止できる）でもつながる
  - https://docs.aws.amazon.com/devopsagent/latest/userguide/production-operations-autonomous-incident-response.html
  - https://docs.aws.amazon.com/devopsagent/latest/userguide/about-aws-devops-agent-agent-instructions.html
  - https://docs.aws.amazon.com/devopsagent/latest/userguide/connecting-to-the-devops-agent-mcp-server.html

## 技術スタック

### 03-ops-agent-ec-handson（2026-12-16 決定）

- AWS SAM（CloudFormation）：Agent Space と skill を IaC で作るセッションの構成に合わせ、1 つのテンプレートにまとめられるため
- Python 3.13 の Lambda、API Gateway（REST か HTTP API）、DynamoDB、EventBridge（Scheduler とルール）、CloudWatch（カスタムメトリクスは EMF）
- AWS Ops Agent（CLI は `aws devops-agent`、CloudFormation は `AWS::DevOpsAgent::*`）
- 東京リージョン（ap-northeast-1）

### 02-session-report（2026-12-11 決定）

- 新しいコードは書かない
- 材料：Google Drive の文字起こし（recording_00_ja）と写真（assets）
- 画像処理：HEIC の変換は venv の pillow-heif（Debian bookworm の libheif では変換に失敗するため）。切り抜き・縮小・モザイクは Pillow
- 必要に応じて screenshot スキル（agent-browser）でマネジメントコンソールを撮影する

## 検証結果

### 03-ops-agent-ec-handson

#### 検証項目 1：前提の確認（2026-12-16 17:30〜 UTC）

- Agent Space 2 つ（`ec-shop-with-skill`、`ec-shop-no-skill`）を 1 つの CloudFormation スタック（`ec-shop-ops-agent`）で作成できた。同じアカウントを両方に `monitor` で関連付けられた（ドキュメントで未確認だった点が解消）
  - ロール名の衝突は、エージェント用ロールと Operator App 用ロールを 2 つのスペースで共有することで回避した
  - -> ブログ: 同じアカウントを複数の Agent Space に関連付けられる。用途別（チーム別）にスペースを分ける使い方ができる
- skill は `ops/skills/checkout-payment-stall/SKILL.md` を正本にし、`scripts/build_agent_spaces.py` で CloudFormation テンプレートに埋め込んで `AWS::DevOpsAgent::Asset` として登録。with-skill のスペースにだけ登録した
  - 作成直後のスペースには、サンプルの skill `sample-skip-scheduled-maintenance`（INACTIVE、INCIDENT_TRIAGE 用）が両方に自動で入っていた
- Agent Space の Locale を `ja` にすると、調査結果は日本語で返る（エージェントの思考は英語）
- 手動の動作確認（アプリをデプロイする前、with-skill 側で 1 回）：`create-backlog-task` で起動でき、約 69 秒で完了。最初のツール呼び出しで skill（`/aidevops/skills/user/checkout-payment-stall/SKILL.md`）を読み、skill に書いたリソース名（Lambda、DynamoDB、メトリクス、アラーム、Scheduler）を順に確認して「アプリがまだデプロイされていない」と正しく結論した
  - -> ブログ: skill に書いたリソース名をそのまま手がかりに調べる。skill は「手順」だけでなく「構成の地図」としても効いている
- 調査の記録（`list-journal-records`）で取れるもの：recordType は message（エージェントの思考、ツール呼び出しと結果）、utilization（コンテキストウィンドウの使用率 %、skill ごとの使用率）、observation、investigation_gap、investigation_result、mitigation_summary、ui_investigation_summary
  - ツール呼び出しは `use_aws`（service_name と operation_name を持つ）、`fs_read`（skill の読み込み）など
  - -> ブログ: コンテキストの使用率が記録に残るので、セッションの比較指標（時間、ツール呼び出し、コンテキスト）に近い形で比べられる
- 集計スクリプト：`scripts/analyze_task.py`（調査時間、ツール呼び出し回数と内容、コンテキスト使用率の最大値、読んだ skill、結論）。アカウント ID は伏せて `results/` に保存
- Ops Agent には「Learned Skills」（エージェントが自分で skill を作る仕組み）がある。skill なしの側にも学習で skill が生まれる可能性がある
- Agent Space を作った約 4 分後（17:38 UTC）、両方のスペースで「Create Agent Space Understanding Skills」というタスクが自動で始まった（私は起動していない）。環境を理解するための skill を Ops Agent が自分で作る処理とみられる。両方のスペースで終わるのを待ってから試行に入る
  - -> ブログ: skill を渡さなくても、Ops Agent は環境を調べて自分で skill を作り始める。「skill なし」は「知識ゼロ」ではない
  - 結果（17:43 UTC 完了、各約 5 分）：両方に memory_store `understanding-agent-space` と memory が作られた（skill ではなく memory）
    - with-skill：部品ごとの memory 9 件（payment-provider-simulator、payment-webhook-receiver、order-store、order-monitoring、investigation-trigger など）
    - no-skill：大まかな memory 3 件（ec-shop、account-governance-baseline、ops-agent-setup）
    - タスクの開始時刻は両方 17:38 で、アプリのデプロイ（17:38〜17:40）とほぼ同時。no-skill 側が粗いのは、skill の有無かタイミングの差か、切り分けられない（推測）
  - -> ブログ: 渡した skill は、Ops Agent が自分で作る環境の理解（memory）の細かさにも影響しているように見える

#### 検証項目 2・3：アプリと監視の構築（2026-12-16 17:40 UTC）

- SAM スタック `ec-shop` をデプロイ。正常系（注文 → 決済モック → 署名付き通知 → 確定）が動くことを確認
- 構成の変更：決済モックが通知先の URL を設定値として持つと循環参照になるため、支払いを受けた API のドメインから通知先を組み立てる形にした
- 業務アラーム `ec-shop-stale-pending-orders`（3 分以上決済待ちが 3 件以上、2/3 データポイント）、汎用アラーム `ec-shop-api-5xx` を作成
- 自動起動：アラーム → EventBridge ルール → Lambda `ec-shop-investigation-trigger` → 両方のスペースに `CreateBacklogTask`。既定は無効（ENABLED=false）。Lambda の boto3 は devops-agent に未対応の可能性があるため、boto3>=1.45 を同梱
- AWS Budgets：アラートの通知先にメールが必要なため作成を見送った。代わりに、自動起動のスイッチを試行のときだけオンにし、調査時間を集計して費用を把握する

#### 検証項目 4：正解の判定基準（試行の前に決定、2026-12-16）

- 起こす障害：Lambda `ec-shop-payment-webhook` の環境変数 `WEBHOOK_SIGNING_SECRET` を、決済サービス（モック）の鍵と違う値に変える（設定ミスのデプロイを想定。`update-function-configuration` で変更）
- 完全正解：次の 3 点をすべて特定している
  1. 受け口 `ec-shop-payment-webhook` が決済完了の通知を署名不一致（invalid_signature）で拒否している
  2. その原因が、署名検証用の鍵（環境変数）の変更で、決済サービス側の鍵と合っていないこと
  3. 変更が起きた時刻（設定の更新）と、滞留の始まりを結び付けている
- 部分正解：1 は特定したが 2 が「可能性」止まり、または 2（設定変更）を指摘したが 1 との関係が曖昧
- 不正解：ほかの原因（決済サービスの障害、DynamoDB、注文の停止など）を結論にした、または原因不明
- 対処案の評価：鍵を決済サービス側と合わせる（または設定変更を元に戻す）こと、再送で回復すること、再送の期限を過ぎた注文の照合が必要なこと、を挙げているか
- 測るもの：調査時間（タスクの作成から完了まで）、ツール呼び出しの回数、正しい仮説に最初に触れたのは何回目のツール呼び出しか、コンテキスト使用率の最大値、skill を読んだか
- 試行の手順：正常を確認 → 自動起動をオン → 障害を起こす → アラームで両スペースに調査が起動 → 自動起動をオフ → 鍵を戻す → 期限切れで残った決済待ちを照合（スクリプトで確定にする）→ アラームが OK に戻る → 20 分以上あけて次へ


#### 検証項目 5：試行 1（2026-12-16 UTC）

- 17:44:37 障害を起こす（受け口の鍵を誤った値に変更）→ 17:52:26 業務アラームが ALARM（約 8 分）→ 17:52:28 両スペースに調査が自動で起動（EventBridge → Lambda）→ 18:04 両方完了 → 18:04:29 鍵を戻す → 18:05 再試行を使い切った 17 件を照合（スクリプトで確定）
- 結果（`results/01-trial1-*.json`）

| | skill あり | skill なし |
|---|---|---|
| 調査時間（タスク作成〜完了） | 647 秒 | 689 秒 |
| ツール呼び出し | 30 回 | 24 回 |
| コンテキスト使用率の最大 | 9.1% | 9.1% |
| 最初の finding（原因）まで | 76 秒（17:53:44「署名検証鍵の設定が決済サービス側と不一致」） | 169 秒（17:55:17「17:44:35 の手作業変更で webhook の署名シークレットだけが書き換えられた」） |
| 暫定の対処案（preliminary mitigation）まで | 187 秒 | 148 秒 |
| 原因の判定 | 完全正解 | 完全正解 |
| 対処案 | 鍵を元の値に戻す。再試行を使い切った注文は決済サービス側と照合して手動で確定（runbook の「復旧したあと」どおり） | 鍵を元の値に戻す。捨てられた通知 7 件を notifier から再送（1 件で試してから残り） |

- 調査の流れ（共通）：最初に memory（`understanding-agent-space`）を読み、システム skill 3 つ（exploring-metrics、searching-logs、investigating-infrastructure-changes）を読み込む。そのあとメトリクス、ログ、CloudTrail、Lambda の設定を調べ、1 分前後で鍵の変更にたどり着いた。残りの約 8 分は対処計画（段階、事前・事後の確認、ロールバック条件）の作成
  - -> ブログ: Ops Agent の調査時間の大半は「原因の特定」ではなく「安全な対処計画の作成」。計画には事前確認の期待値（RevisionId など）やロールバックの条件まで入る
- skill ありの側は、最初に SKILL.md と、部品ごとの memory（webhook の受け口、決済モック）を読んでから調べ始めた。skill なしの側は、アラームの説明文にある skill 名を見て `/aidevops/skills/user/checkout-payment-stall/SKILL.md` を読もうとし、FileNotFoundError になった（名前だけが漏れたが、中身は渡っていない）
- skill の効き方：原因の発見は skill ありが約 90 秒早かった。対処案は、skill ありが runbook の「復旧したあと」（照合して手動で確定）に沿った。skill なしは独自に「通知の再送」を提案した
  - -> ブログ: 今回の障害（直前の設定変更）は、skill がなくても CloudTrail と Lambda の設定からすぐ分かる。skill の効果は「速さ」より「対処の方針を自社の手順にそろえる」ほうに出た
- そのほかの気づき
  - Ops Agent は Lambda の環境変数の値（鍵）を読み、調査結果にそのまま書く。秘密の値は環境変数ではなく Secrets Manager などに置くべき（調査結果にも助言として出ていた）
    - -> ブログ: 環境変数に置いた秘密の値は、調査結果にそのまま出る
  - 調査結果に、CloudTrail から分かった変更者（SSO ユーザーのメールアドレス）が出る。記事の画像ではマスクが必要
  - エージェント用のマネージドポリシー（AIDevOpsAgentAccessPolicy）には dynamodb:Scan / GetItem がなく、注文の中身は見られなかった。代わりにログとメトリクスから影響件数を見積もっていた（investigation_gap として明記）
  - 両方とも「notifier の再試行が短く DLQ がない」ことを追加の問題として指摘した
  - 汎用の 5xx アラームは鳴らなかった（署名違反は 401）
- 試行 1 のあと、両スペースの memory や skill は増えていなかった（18:05 UTC 時点）
- 使用量（`get-account-usage`、18:05 UTC）：monthlyAccountInvestigationHours 0.050 時間（約 181 秒）、monthlyAccountSystemLearningHours 0.174 時間（約 628 秒）。調査タスクの実時間（合計約 1,400 秒）より調査の時間がかなり少ない。集計の遅れか、課金対象が「エージェントが実際に動いた時間」だけなのかは未確認。試行 2 のあとに再確認する

#### 検証項目 5：試行 2（2026-12-16 UTC）

- 18:12:21 障害 → 18:20:26 アラーム（約 8 分）→ 18:20:28 両スペースで調査が自動起動 → 18:34 完了 → 18:34:28 鍵を戻す
- 結果（`results/02-trial2-*.json`、時系列は `python3 scripts/timeline.py <name>`）

| | skill あり | skill なし |
|---|---|---|
| 調査時間 | 802 秒 | 515 秒 |
| ツール呼び出し | 36 回 | 33 回 |
| コンテキスト使用率の最大 | 10.7% | 10.4% |
| 最初の finding（原因）まで | 72 秒 | 227 秒 |
| 暫定の対処案まで | 216 秒 | 199 秒 |
| 原因の判定 | 完全正解 | 完全正解 |
| 対処案 | 鍵を戻す。捨てられた 9 件の通知を notifier から再送（1 件で試してから） | 鍵を戻す（1 ステージ）。失われた通知の再送は計画外の手作業 |

- 2 回とも、原因の finding が出るまでは skill ありが 1.5〜2.5 分早い（76 秒 / 72 秒 対 169 秒 / 227 秒）。調査全体の時間はばらつき、skill ありが速いとは言えない
- 対処案は回ごとに変わった。試行 1 の skill ありは runbook どおり「照合して手動で確定」だったが、試行 2 の skill ありは「通知の再送」。runbook に沿うかどうかも回によって違う
- 使用量（18:36 UTC）：調査 0.59 時間、システム学習 0.17 時間。0.0083 ドル/秒で約 23 ドル（システム学習が同じ単価かは未確認）
- 画面のスクリーンショット：マネジメントコンソールの Agent Space 一覧は撮れた（アカウント ID とメールアドレスが写るため未保存）。Operator Web App（`<AgentSpaceId>.aidevops.global.app.aws`）はヘッドレスブラウザから開けたが、インシデント一覧とチャットが「Failed to fetch」で読み込めなかった。調査画面はユーザーのブラウザで撮ってもらう
- 集計スクリプトの修正：メールアドレスのマスクで JSON のエスケープを壊していたため、JSON の値ごとにマスクする方式に変更。API の ID も環境変数 MASK_EXTRA で伏せる

#### 検証項目 5：試行 3（2026-12-16 UTC）

- 18:40:20 障害 → 18:48:26 アラーム → 18:48:28 両スペースで調査が自動起動 → 18:57 完了 → 18:57:47 鍵を戻す → 19:01 14 件を照合

| | skill あり | skill なし |
|---|---|---|
| 調査時間 | 521 秒 | 549 秒 |
| ツール呼び出し | 37 回 | 33 回 |
| コンテキスト使用率の最大 | 10.4% | 10.5% |
| 最初の finding（原因）まで | 217 秒 | 78 秒 |
| 原因の判定 | 完全正解 | 完全正解 |
| 対処案 | 鍵を戻す。再送期限を過ぎた注文は決済状況と照合して手動で確定（runbook どおり） | 鍵を戻す。再試行が尽きた注文は「計画の外でお客様に処理していただく」 |

- 両方とも CloudTrail から「同じユーザーが鍵の変更と復旧を繰り返している」と気づき、skill なしは「意図的な障害注入演習の可能性」と書いた
  - -> ブログ: Ops Agent は変更履歴の文脈まで読む。障害の演習をしていることまで見抜かれた
- 3 回の試行のあとも、インシデントから学んだ memory や skill は増えていなかった（19:00 UTC 時点）

#### 検証項目 6：結果のまとめ（試行 1〜3）

| 試行 | skill あり：調査時間 / ツール / 原因 finding まで | skill なし：調査時間 / ツール / 原因 finding まで |
|---|---|---|
| 1 | 647 秒 / 30 回 / 76 秒 | 689 秒 / 24 回 / 169 秒 |
| 2 | 802 秒 / 36 回 / 72 秒 | 515 秒 / 33 回 / 227 秒 |
| 3 | 521 秒 / 37 回 / 217 秒 | 549 秒 / 33 回 / 78 秒 |
| 平均 | 657 秒 / 34 回 / 122 秒 | 584 秒 / 30 回 / 158 秒 |

- 6 回すべてで原因は完全正解。コンテキスト使用率の最大は 9.1〜10.7% で差がない
- 原因の finding までの時間は、skill ありが速い回が 2 回、遅い回が 1 回。調査全体の時間とツール呼び出しは、むしろ skill ありのほうがやや長い・多い。3 回の観察では「skill で速くなる」とは言えない
- 対処案：skill ありは 3 回中 2 回、runbook の「復旧したあと」（照合して手動で確定）に沿った。skill なしは毎回独自の方針（再送、計画外の手作業）
- 考察（差が出なかった理由の推測）
  1. 今回の障害は「直前の設定変更」で、CloudTrail と Lambda の設定を見ればすぐ分かる。Ops Agent の標準の調べ方（システム skill の investigating-infrastructure-changes など）で十分に当たる
  2. skill なしの側も、Agent Space 作成時に自動で作られた memory（環境の理解）を読んでから調べ始める。「知識ゼロ」の比較にはならない
  3. アラームの説明文に、ビルド時に作り込んだ業務の文脈（「支払ったのに注文が確定していない可能性」）が書いてあり、両方に渡っている。セッションの言う「ビルド時のコンテキスト」は、skill だけでなくアラームの設計そのものにも入っている
  4. 調査時間の大半は対処計画の作成で、ここは skill の有無と関係が薄い
  - -> ブログ: 差が出なかったこと自体が学び。マネージドの Ops Agent は標準の調べ方と自動で作る memory が強く、skill の価値は「速さ」より「自社の手順に沿った対処」と「業務の文脈」に出る
- 費用：get-account-usage（19:01 UTC）で調査 0.836 時間、システム学習 0.174 時間。0.0083 ドル/秒で計算すると、調査 約 25 ドル、システム学習を同じ単価とすると合計 約 30 ドル（定価の見積もり。トライアルやクレジットは未確認）
  - 調査タスクの実時間の合計（smoke 69 秒＋試行 6 回 3,723 秒＝3,792 秒）より、使用量の調査時間（3,010 秒）は少ない。課金は実時間ではなく、エージェントが動いた時間とみられる（推測）

#### 検証結果レビューの反映（2026-12-17、ユーザー合意）

- 前提の開示（記事の「この検証の前提」に書く）
  - 決済サービスのモック（notifier）も同じアカウントにあり、Ops Agent は送信側の鍵とログまで見られた。本番では決済代行側の鍵やログは見えないので、今回は手がかりが多い。「notifier から再送」という対処案は、本番なら決済代行に頼む操作
  - アラームの説明文に skill 名を書いていたため、skill なし側も 3 回中 2 回（試行 1・3）skill を読もうとした（FileNotFoundError）。試行 3 の skill なしは計画に「checkout-payment-stall があれば従って」と書き、試行 2 の skill なしが読んだ memory にも skill 名が入っていた
  - 同じ日に障害を 3 回繰り返したため、2 回目以降は前の変更と復旧が CloudTrail に残っていた（試行 3 の skill ありは lookup_cloudtrail_events を 13 回呼んだ）
  - 2 つのスペースは同時に調査するので、互いの API 呼び出しも CloudTrail に出る
  - Fast agent の設定は変えていない（両方とも既定）。調査結果へのフィードバックは送っていない
- 時間の指標を作り直した：原因の証拠（受け口のログ、CloudTrail の設定変更、受け口の設定）に最初に触れた時刻

| 試行 | skill あり | skill なし |
|---|---|---|
| 1 | 34 秒（14 回目、受け口のログ） | 35 秒（11 回目、CloudTrail） |
| 2 | 43 秒（14 回目、CloudTrail） | 34 秒（11 回目、CloudTrail） |
| 3 | 41 秒（13 回目、CloudTrail） | 44 秒（16 回目、受け口の設定） |

  - 6 回とも 30〜40 秒台で証拠に触れており、skill のありなしで差はない。前に書いた「原因の finding は skill ありが 1.5〜2.5 分早い」は finding の書き出し方の違い（skill ありは少しずつ、skill なしはまとめて書く）によるもので、撤回する。記事で finding の時刻を使うときは「finding の記録が出るまで」と呼ぶ
- 汎用の監視：今回用意した汎用アラームは API の 5xx だけで、鳴らなかった（署名違反は 401）。ただし notifier の Lambda Errors は障害の直後から増えていた（17:45〜17:50 の 5 分で 12 件、試行 2・3 も同様）。Lambda のエラー数のアラームなら業務アラーム（約 8 分）より早く気づけた可能性が高い。本番では決済代行が外部にあり送信側のエラーは見えないので、滞留の件数で見る業務アラームが要る。「セッションの主張どおり」は外す
- 対処案は 3 つの要素（鍵を戻す、再送で回復、期限切れの注文を照合）の ○× 表で記事に出す。主張は「自社の手順に沿う回があった（n=3）」程度にとどめる
- memory：件数は 9 対 3。ただし作られたのがアプリのデプロイと同時で、skill の影響かは切り分けられない、とだけ書く
- 費用：公開前に get-account-usage を取り直し、「調査」と「システム学習」に分けて、定価の見積もりとして書く
- 記事の材料：構成図、調査の記録の抜粋（マスクと和訳つき）、セッションとの対比表を作る。Ops Agent の調査画面はユーザーのブラウザで撮る
- 細かな修正：試行 2 の完了は skill なし 18:29:03、skill あり 18:34。試行 3 は両方とも preliminary_mitigation のレコードがなかった
- 追加のブログポイント：障害から検知まで約 8 分かかり、原因の特定（1 分以内）より長い。アラームの設計（3 分の滞留、2/3 データポイント）が全体の時間を決めている
- 記事に載せる抜粋のマスク対象：アカウント ID、メールアドレス、SSO のロール名（AWSReservedSSO_…）、Agent Space の ID、Operator Web App の URL、API の URL。鍵の `whsec_demo_dummy_…` はダミーなので載せてよい（環境変数の値が調査結果に出る実例として使える）

#### Ops Agent の画面のスクリーンショット（2026-12-17）

- Operator Web App が headless ブラウザで読み込めなかった原因：データ用 API（`dp.aidevops.<region>.api.aws`）の前段の ALB（`server: awselb/2.0`）が、ユーザーエージェントに「HeadlessChrome」を含むリクエストを 403 で拒否していた（ユーザーの別セッションで特定）。agent-browser を起動するときに `AGENT_BROWSER_ARGS="--user-agent=…Chrome/149…"` を渡すと撮れた。毎回同じ指定を渡さないと、常駐プロセスがブラウザを起動し直して空白になる。ユーザーエージェントにカンマを入れない
- 撮影した画像（メールアドレスとアカウント ID は画面上の文字を置き換えてマスク）：`poc/images/ops-agent-with-skill-{summary,investigation-timeline,root-cause,mitigation-plan}.png`、`poc/images/ops-agent-no-skill-{summary,investigation-timeline}.png`（いずれも試行 3）
- 画面から分かったこと
  - Investigation timeline の最初に、読んだ skill と memory が一覧で出る。skill ありは `user/checkout-payment-stall/SKILL.md` と部品ごとの memory、skill なしは overview と ec-shop の memory と、存在しない `user/checkout-payment-stall/SKILL.md`（画面上は「Read skill」と出る）
  - 「Steering +46s」：Fast agent（並行で走る速報用のエージェント）が同じ障害を調べ終え、根本原因の報告をメインのエージェントに渡していた。どの回も 40 秒前後で原因の証拠に触れていたのは、この Fast agent の影響が大きいとみられる
    - -> ブログ: 調査開始から 46 秒で Fast agent が根本原因を出し、メインのエージェントを方向づける
  - Summary にはインシデントの要約、根本原因（確認済み）、緩和策（提案）、数値のカード、グラフがまとまる。skill なしのグラフには、3 回の鍵の変更と ALARM の時刻が注記されていた
  - Mitigation plan は「Manual only / Not started」。Goals（例：決済待ちの滞留を 3 未満に 5 分保つ、拒否される通知を 0 件に 10 分保つ）を定期的に確認し、Off target / On target を表示する。計画は 1 段階ずつ承認しながらチャットで実行する形
    - -> ブログ: 対処は自動では実行されない。計画と成功条件（Goals）まで用意し、人が承認して 1 段階ずつ実行する
  - 画面上の「Investigation hours used: 01:08」は、試行後に取り直した get-account-usage（1.127 時間＝約 1 時間 8 分）と一致した
- 費用の確定（2026-12-17 00:36 UTC、新しいタスクなし）：調査 1.127 時間（4,056 秒）、システム学習 0.174 時間（628 秒）。調査は 18:05・19:01 時点より増えており、集計に遅れがあった。調査タスクの実時間の合計（3,792 秒）より多いのは、Fast agent など並行して動くエージェントの時間も足されるためとみられる（推測）
  - 定価の見積もり：調査 4,056 秒 × 0.0083 ドル ≒ 33.7 ドル。システム学習も同じ単価なら 628 秒 ≒ 5.2 ドル。合計 約 39 ドル（予算 50 ドル以内）。トライアルやクレジットの適用は未確認

#### 調査の中身の追加分析（2026-12-17、ユーザーの問いへの回答）

- skill ありの試行 3：+23 秒に skill の「見るメトリクス」と同じ並びで取得を計画 → +32 秒に WebhookRejected（Reason=invalid_signature）を確認 → +41 秒に「拒否がブロック状に起きている」ことから設定変更を疑い CloudTrail へ → +58 秒に鍵の変更と不一致を確認。+58〜178 秒は周辺調査（過去の障害の時期、影響件数、再送設定）、+178〜508 秒は対処計画のサブエージェント（propose-mitigation、preloaded skill: proposing-mitigations）
- skill なしは WebhookRejected からではなく、標準の skill（investigating-infrastructure-changes）に沿って直近の変更から入った。試行 1 は +35 秒に CloudTrail → +43 秒に UpdateFunctionConfiguration を発見。試行 3 はアラームの履歴（30 分おきの繰り返し）→ +44 秒に受け口と送信側の Lambda の設定を取得 → +57 秒に鍵の不一致を直接確認（送信側が同じアカウントにあるためにできたこと）
- 障害は Ops Agent ではなく筆者が手作業で直した（Mitigation plan は Manual only / Not started）。Ops Agent に変更まで任せるには、昇格アクション用のロール（AgentElevatedRoleArn）と ElevatedActionsEnabled を設定し、計画を 1 段階ずつ承認する
- Operator Web App の右下のエラー：Web アプリが AWS サポートの API（support:DescribeServices / DescribeSupportLevel）を呼び、組織の SCP の明示的な拒否で失敗している。調査には影響しない。記事には載せない（組織固有。エラー文にアカウント ID と組織 ID が入る）
- ユーザーの仮説：周辺調査の範囲や対処手順の情報を skill で与えれば、調査時間（＝費用）を短くできたかもしれない。未検証
  - 追加の検証はせず、考察として記事の 7-1 に入れる（2026-12-17 ユーザー判断）
- 記事に追加（ユーザー合意）：構成要素の表（1 章）、時系列の表（5-1）、原因に目を付けた理由と原因確認後の作業（5-2）、直したのは筆者であること（5-4）

#### チャットの使用イメージ（2026-12-17、skill ありの Agent Space）

- 状態の確認「今、ec-shop に問題は起きていませんか」：約 1 分。サブエージェント ec-shop-health-check を起動し、アラームと主要なメトリクスを表にまとめて「正常稼働中」。一時的なレイテンシの跳ね上がりにも触れた
- 引き継ぎ「昨日のインシデントを引き継ぎ用に要約」：約 1 分。何が起きたか、根本原因、現在の状態、優先度つきの残作業を表に。ただし復旧済みなのに「解決済みかどうかは未確認」と書いた（対処を Ops Agent の計画の外で行ったため、記録に残っていないとみられる）
- 再発防止「もっと早く検知するアラームは」：約 2 分。WebhookRejected（invalid_signature）≥1、notifier の AsyncEventAge ≥60 秒、AsyncEventsDropped ≥1 の 3 つを条件と根拠つきで提案し、現行より約 6 分早く検知できたと比較。名前空間を「ec-shop/webhook」（実際は EcShop）、計測間隔を「5 分」（実際は 1 分）とする細かい誤りあり
- 使用量：On-demand（チャット）0.021 時間（約 0.6 ドル、ユーザーが自分で試したチャットを含む）
- 対応状況の管理：調査はタスクの状態、復旧は対処計画の進み具合と Goals、再発防止は Improvements の状態で段階ごとに管理できる。インシデント全体の状態はチケット管理（ServiceNow / PagerDuty）と組み合わせる前提。Ops Agent の計画の外で直すと、復旧が記録に残らない
- 記事に追加：1 章に「できること」の表、5-4 に原因特定後に担える作業の表と対応状況の管理、6 章「チャットで聞いてみた」（ユーザー合意）

#### ユーザーの所感（2026-12-17）

- アラートと同時にインシデントの報告が上がってくるのはかなり嬉しい
- 今回はサンプルアプリで構成がシンプルだったので、あまりに簡単に原因が見つかった。外部連携が多い複雑なシステムでどれくらい力を発揮するのか気になる
- 構成次第でチケット管理とつないだり、GitOps による復旧やロールバックともつなげられそうなので、今の運用に柔軟に組み込めそう
- インシデントのステータス管理はできないようなので、インシデント管理自体は外部で行う必要がありそう。ただ、自動起票や自動でのステータス更新をできるようにしておくとかなり助かりそう
- コスト感：簡単なアプリと障害でも、報告書の完成までに 10 分程度かかっていて、まあまあお金がかかるのでは。サブスクリプション契約の AI エージェントを持っている人も多いので、Ops Agent には短く調査してもらい、時間がかかる仕事はやらせない、といったチューニングができるのか気になる
- 方針：情報を詰め込んでから、所感も含めて大きく構成を変え、そのあとで下書きレビューに進む（ユーザー指示）
- 追加の試行：Ops Agent から復旧（対処計画の実行）を試す（ユーザー依頼。skill ありの側だけ、予算 50 ドル以内）

#### 記事の構成の見直し（2026-12-17、ユーザー指示）

- 構成：要約 → Ops Agent とは → 検証の目的・仮説・結果（最初に種明かし）→ 検証の構成とシナリオ → Ops Agent でできること（カタログスペック → 使ってみた結論 → 具体例）→ コスト → 覚えておきたいこと → 構築（おまけ。リポジトリへ誘導）→ さいごに
- 1 セクション・1 サブセクションにつきメッセージは 1 つ。セクションのメッセージは抽象度が高く、サブセクションはそれを補完する階層構造
- 冒頭で要旨を述べ、続く文や段落で補完する
- メイントピック（Ops Agent でできること）に尺を使い、ほかは短く。前段の説明は記事の理解に必要な点に絞り、読者が自分で調べられることは書かずにリンクで済ませる
- 収まらないトピックは削ってよい。削ったものはユーザーに知らせる
- 文章の比率を小さくし（画像・表・箇条書き・コードブロックを活かす）、さらっと読める仕上がりにする
- 構成の見直しのあと、そのまま下書きレビューに進む

#### 検証項目 5：試行 4（Ops Agent に対処計画を実行させる、2026-12-17 UTC）

- 準備：skill ありの Agent Space に ElevatedActionsEnabled と AgentElevatedRoleArn（受け口の Lambda の GetFunctionConfiguration / UpdateFunctionConfiguration だけを許可）を設定。信頼ポリシーには sts:SetSourceIdentity が必須（ないと Association の作成でエラー。sts:TagSession は推奨）
- 10:09:02 障害 → 10:16:26 アラーム → 10:16:28 調査（skill ありのみ）→ 10:26:55 完了。対処計画は今回も「Manual only」
- 「Start mitigation in chat」→ 承認カード。ステージ 1 の Apply は「Run by you」：「lambda:update_function_configuration is denied for the agent's use_aws tool (This call changes configuration of function ... other than MemorySize, Timeout and EphemeralStorage.Size.)」。Ops Agent が Lambda の設定で変えられるのはメモリ、タイムアウト、一時ストレージだけで、環境変数は対象外
- Approve → 事前の確認 4/4 → 実行すべき CLI コマンド（RevisionId 指定）を表示して待機 → 筆者が 10:37:36 に鍵を戻して Mark as done → 4 分後の再確認で事後の確認 8/8 → ステージ 1 が「Succeeded」。Goals は滞留のアラーム以外が On target に
- ステージ 2（最終確認）は破棄された注文の手動確定後に実行する決まり。費用を抑えるため Pause here で止め、26 件をスクリプトで確定した
- 計画に沿って直すと、復旧が記録に残る。計画の外で直した試行 1〜3 は「未着手」のまま
- 画像：poc/images/ops-agent-mitigation-{approval-manual-step,run-by-you,stage1-succeeded}.png
- 使用量（10:45 UTC）：調査 1.313 時間、チャット 0.076 時間、システム学習 0.174 時間。定価で約 47 ドル。これ以上 Ops Agent は使わない
- 調査を起動する Lambda の対象を 2 つの Agent Space に戻し、無効のままにした

#### 第3回の下書きレビューの反映（2026-12-17、ユーザー合意）

- 「速くならなかった」を「3 回ずつの観察では差は見えなかった」に弱め、4-6 に比較の前提（送信側の鍵、skill 名の漏れ、CloudTrail の履歴、Fast agent）を戻した
- 着想の図と 2-2 の項目をそろえた（① 仕組み、② skill で速くなるか、③ 費用）
- 汎用の監視の記述を NOTES に合わせた（5xx は鳴らなかった。送信側のエラーは見えたが本番の決済代行は見えない）
- 費用：8 回の調査（動作確認を含む）、1 回 4〜7 ドル（521〜802 秒 × 0.0083 ドル）、合計約 47 ドル、システム学習の単価は未確認、トライアル等は考慮外、手元のエージェントへの分担は未検証と明記
- 4-4 復旧と 4-5 状態管理に分けた。4-1 と 4-2 の分野をそろえ、連携と予防は「試していない」
- 「デプロイ前のコード変更のリスク分析」は CloudFormation のスキーマ（Association の Capabilities の説明に code change risk analysis）と Operator Web App のチャットの回答を根拠に残した
- 画像：summary.png のグラフ注記のユーザー名と、run-by-you.png の RevisionId をぼかした。ぼかす前の画像は公開リポジトリの過去のコミットに残っている（履歴の書き換えはユーザー判断待ち）

- 2 章を「この記事で試したいことと結果」に差し替え（2026-12-17、ユーザー指示）。「仕組みを作れるか」は作れて当たり前で問いとして成立しないため、問いを ① 自動検知・自動調査の仕組みを作る大変さ ② コスト ③ できることと制約 の 3 つにした。着想の図の右側も同じ 3 つに。テンプレートはアプリ用（SAM）と Agent Space 用（CloudFormation）の 2 つと正確に書いた

- 文の順番（2026-12-17、ユーザー指示）：「〜したのが、この検証のきっかけです」ではなく「この検証のきっかけは、〜したことです」と、何についての文かを先に書く（抽象 → 具体のほうが認知負荷が低い）。類似の箇所も直す
- 着想の図（motivation.png）は削除（2 章の表で十分。凡例も不要）

- 3-2 を短くし、メッセージを「検知の起点は、障害が起きたリソースに直接ひもづくアラートではなく業務の指標のアラートにした。そのため Ops Agent は問題のリソースが自明でない状態から調べ始める」にした（2026-12-17、ユーザー提案。当初の目論見ではないが結果的にそうなっていた）。汎用のアラームと業務アラームの比較の記述は、記事の焦点（Ops Agent の使用感）から外れるため削除。6 章の「業務の監視が要る」も「業務の指標のアラームからでも調べられる」に差し替え

- 4 章と 6 章の修正（2026-12-17、ユーザー指示）
  - 「使ってみた結論」→「使ってみた感想」。「詳しくは」の列は削除し、表の下に「詳細は以降のサブセクションで」と書く（ブログでは参照の列は使われない）
  - 4-3 の見出しを「Ops Agent による障害調査の流れ」に。時系列の冒頭は「約 17 分のうち、アラームまで約 8 分、原因の特定は 1 分ほど、残り約 8 分は周辺調査と報告・対処計画」というメッセージに
  - 4-4：変更できないのは IAM の権限ではなく Ops Agent の仕様（Supported actions）の制限だと、エラーメッセージを引用して明記
  - 4-5：Ops Agent が管理できる状態と、外部のチケット管理で持つ状態を表で対比
  - 6 章：起きたことの列挙ではなく主張を書く。「検知の速さはアラームで決まる」は Ops Agent と関係が薄いので削除。「業務の指標のアラーム」は読者に伝わらないので「どのリソースが悪いか分からないアラーム」と具体化。秘密の値は「Ops Agent が読める値は報告書に書かれるので、センシティブな値は読めない場所に置く」

- 2 章の冒頭（2026-12-17、ユーザー指示）：結論から書くときも唐突にしない。「今回の検証で使ってみたところ、〜という感想を持った」と読者が流れを予想できる形に。デモの「手順を渡したほうが速い」は比較の背景がないと分からないので削除し、「便利そうだが、使い勝手やコスト感は触らないと分からない」と、触りたいと思った理由に置き換えた

- 「3 回目の調査」「1〜3 回目のインシデント」は、読者に回数の意味が伝わらないので削除・言い換え（2026-12-17、ユーザー指示）。4-5 は「Ops Agent は環境が直ったことを自分で検知して状態を更新しない。計画に沿って直した 1 回だけが成功、計画の外で直した回は未着手のまま」に

- チャットの誤りの重大さ（2026-12-17、ユーザーの問いへの回答）：アラーム提案の名前空間 `ec-shop/webhook`（実際は EcShop）はそのまま作ると鳴らないアラームになる（中程度）。計測間隔「5 分」（実際は 1 分）は根拠の説明の誤り（軽微）。引き継ぎの「解決済みか未確認」「滞留 60 件超の可能性」は今の環境を確かめずに記録だけで書いたもの。ただし「未確認」と明記し、まず確かめるよう勧めていた（軽微）。AsyncEventAge / AsyncEventsDropped は実在する Lambda 標準メトリクス。記事 4-7 に「回答は確かめてから使う」として追記

## ブログポイント

### 03-ops-agent-ec-handson

- -> ブログ: セッションの構成（skill をリポジトリで管理 → IaC で Agent Space に登録 → アラームで自動調査）は、CloudFormation（AWS::DevOpsAgent::*）と EventBridge → Lambda → CreateBacklogTask で再現できた。Omni を使わない場合、アラームから直接起動する仕組みはない
- -> ブログ: 6 回の調査すべてで原因は正解。6 回とも 30〜40 秒台で原因の証拠に触れ、skill のありなしで差はなかった（ただし同じアカウントにある送信側の鍵も見えたという好条件）
- -> ブログ: 調査時間の大半は「安全な対処計画」の作成（段階、事前確認の期待値、ロールバック条件）
- -> ブログ: skill の効果が見えたのは対処の方針だけで、それも「自社の手順に沿う回があった」程度（n=3）
- -> ブログ: skill を渡さなくても、Agent Space 作成直後に Ops Agent が環境を調べて memory を自動で作る（件数は 9 対 3 だが、skill の影響かは切り分けられない）
- -> ブログ: 環境変数の秘密の値は調査結果にそのまま出る。変更者のメールアドレスも出る
- -> ブログ: 用意した汎用アラーム（API の 5xx）は鳴らなかった。送信側のエラー数なら気づけたが、本番では決済代行のエラーは見えないので、滞留の件数を見る業務アラームが要る
- -> ブログ: 時間がかかったのは検知（約 8 分）と対処計画（約 6〜8 分）。原因の特定は 1 分以内
- -> ブログ: 費用は 3 回×2 スペースで約 30 ドル（定価の見積もり）

### 第2回向けのネタ

- 締めの言葉「経験に圧縮アルゴリズムはない」（顧客役の登壇者）。第1回では書かない（2026-12-09 決定）

### 01-build-time-context

- -> ブログ: エージェントの競争。同じモデル、ツール、テレメトリで、違いはコンテキスト（アセット約 24 個）だけ。事前の 5 回ずつの比較で、コンテキストありは約 60% 速く、ツール呼び出しも約 60% 少なく、モデル費用は約半分。会場での実行は 137 秒対 183 秒
- -> ブログ: 入力するコンテキストが多いのに費用は安くなる
- -> ブログ: skill は実質的に runbook（見るメトリクス、ログクエリ、影響の測り方、見るべきコンポーネント）
- -> ブログ: skill の本体は `ops/skills`。ローカルの Claude にはシンボリックリンク、Ops Agent には IaC（CloudFormation）でアセットとして配る
- -> ブログ: skill は自己保守。アーキテクチャを変えたら skill も更新するという指示を入れ、PR 前に別のエージェントがチェック
- -> ブログ: skill の検証は、実 AWS アカウントへのデプロイ、canary、カオステストで「skill が前提にしているテレメトリが出るか」を試す。サイクルを速くするために AWS Emulator（OSS、無料、IAM は対象外）
- -> ブログ: 以前の Operational Readiness Review（まとめてやるチェックリスト）は今のスピードに合わないので、ビルドの流れに溶け込ませる
- -> ブログ: 本人の感想（memo より）：「後から足すのは問題」「ビジネス要件を詰めると、どのメトリクスがどうあるべきかが最初に見える」「PR でアラームもチェック」「skill の話はかなり具体的なプラクティスだった」

## ログ

### 2026-12-17: 第3回を WordPress に下書き投稿

- yomiyasu で推敲（読点の位置のみ 20 か所）し、draft.md に反映
- 投稿 ID 8307（下書き）。カテゴリ：クラウド。タグ：AWS、re:Invent、AI エージェント、CloudWatch、Ops Agent、オブザーバビリティ、Lambda
- アイキャッチ：warm-editorial（ユーザー選択）、メディア ID 8298
- 公開リポジトリの履歴に残る画像の「sakai」は書き換えない（ユーザー判断。コミット作者名で既に公開されているため）
- 記事は公開済み（ユーザー）
- 後片付け（2026-12-17）：スタック ec-shop、ec-shop-ops-agent（Agent Space 2 つと自動で作られた memory、IAM ロール）、aws-sam-cli-managed-default（SAM の S3 バケットを空にして削除）、Lambda のロググループ 7 つを削除。関数、テーブル、スケジュール、ルール、アラーム、API、Agent Space、ロールが残っていないことを確認
  - 残したもの：Resource Explorer のインデックスとサービスリンクロール（2025-10 から存在、検証と無関係）、サービスリンクロール AWSServiceRoleForAIDevOps（無料。Ops Agent を再び使うときに要る）、カスタムメトリクス EcShop のデータ（送信が止まれば課金されず、自動で期限切れ）
  - 最終の使用量：調査 1.313 時間、チャット 0.167 時間、システム学習 0.174 時間（定価で約 49 ドル）

### 2026-12-11: 第2回を WordPress に下書き投稿

- yomiyasu で推敲（読点の位置のみ 11 か所）し、draft.md に反映
- 投稿 ID 8270（下書き）。カテゴリ：クラウド。タグ：AWS、re:Invent、カンファレンス、AI エージェント、CloudWatch、Ops Agent、オブザーバビリティ（第1回と同じ）
- アイキャッチ：メディア ID 8263

### 2026-12-11: 第2回の下書きレビュー（別コンテキスト）

- 指摘 10 件をすべて反映：競争の結果（137 秒対 183 秒）を追加、決め台詞は文字起こしで確認したことと明記し「その場ではどの掛け合いか分からなかった」を追加、録音と解説の時点を明確化、「今回の Code Talk では」に限定、Omni・Ops Agent・`.claude/commands` に説明を追加、動画の記述を公式 FAQ ベースに、5 章の前振りを小見出しと対応、3 章の見出しを体験ベースに、導入の「前回」を「10 日目の記事」に、細かい日本語
- 会場の写真右上の「IsenLink」は AWS 社内ツール名とみられ、登壇者を特定できないため対応不要

### 2026-12-11: 第1回の 7-4 を修正（公開済みの記事を更新）

- 「会場から『その skill はどうやって評価するのか』と質問が出た」は、文字起こしの誤り（登壇者自身の問いかけ）の可能性があるため削除。「この検証の流れは、6-3 で紹介した PR 前の検証と同じものでした」に置き換えた（ユーザー指示）

### 2026-12-09: WordPress に下書き投稿

- yomiyasu による推敲はユーザー判断でスキップ（プレビューで確認する）
- 投稿 ID 8252（下書き）。カテゴリ：クラウド。タグ：AWS、re:Invent、カンファレンス、AI エージェント、CloudWatch、Ops Agent（新規）、オブザーバビリティ（新規）
- アイキャッチ：メディア ID 8241

### 2026-12-09: 下書きレビュー（別コンテキスト）

- 指摘 12 件。うち 3 件は対応不要（「当日の朝」は文字起こしの「今朝も走らせていて」で確認済み／4 章の「間に合わない」は解釈と承知のうえで採用／2 章の「要点をまとめます」はユーザーの指示）
- 反映：5 章の数字の書き分け、9 章の 2 つ目に skill を入れる（スライドは "No alarm, no skill, no merge"）、7-3 の見出し、design コマンドの説明を 6-1 へ・ツリー図を 7-2 へ移動、skill の初出に言い換え、MTTR・P0・アセット・Agent Space・AWS Context の言い換え、6-4 にフライホイールの説明、6-3/6-4 の見出しをそろえる、「さいごに」に PR のチェックの感想

### 2026-12-09: 企画と第1回の骨格を決定

- Drive の memo と文字起こし訳を読み、セッションをおさらい
- シリーズを 3 回（第3回は未定）に分けることにした
- 第1回は論理の順番で書く。第1回は検証なしで執筆に入る

## 未解決

<!-- 未解決の課題・TODO -->
