# cb-blog-template

AIエージェントと対話するだけで、技術ブログの企画から WordPress 投稿までできるテンプレートリポジトリです。

## 会話イメージ

```
👤 Lambda の Durable Functions が気になってる

🤖 どのような記事にしたいですか？
   検証したいこと、興味があること、何でも自由に教えてください。
   それをもとに、私が読者ターゲット・記事のゴール・差別化ポイント・
   検証で確認すべきことを整理します。

👤 Step Functions 使ってる人が「これ Lambda だけでできるんだ」ってなる記事がいいな

🤖 企画を整理しました。
   - 読者ターゲット: AWS で Step Functions を使っているエンジニア
   - 記事のゴール: Durable Functions で同等のワークフローが組めるか判断できる
   - 差別化ポイント: 同じワークフローを両方で実装し比較する
   - 検証で確認すべきこと: タスクチェイン・エラーハンドリング・コスト
   この企画案でいかがでしょうか？
   よければ、次は検証計画を決めていきます。

👤 いいね、進めて

   ... 検証計画の策定 → PoC 実行 → 記事執筆 → WordPress 投稿 ...

🤖 投稿しました。
   - 投稿URL: https://example.com/?p=1234
   - ステータス: 下書き（公開は WordPress 管理画面から行ってください）
```

エージェントが企画・検証・執筆・投稿の各フェーズを主導し、次に何をすべきかを案内します。あなたはアイデアを話して、フィードバックするだけ。

## 主な機能

- **日本語推敲（`yomiyasu` + `textlint`）**: 執筆フェーズの仕上げとして同梱の [`yomiyasu`](https://github.com/nanaism/yomiyasu) スキル（MIT ライセンス）による意味保持の日本語推敲を組み込んでいます。プロジェクト固有の語彙ルールは `.yomiyasu-words/` で管理でき、機械的なチェックは `textlint` が補完します。
- **マルチモデル分担（設定可能）**: `.agents/models.yaml`（共通デフォルト、初期値は全ロール `inherit`）と `.agents/models.local.yaml`（`.gitignore` 対象の個人設定）により、`main` / `poc` / `drafting` / `polishing` / `review` の各ロールへ異なるモデルや並列クロスレビューを割り当てられます。単一プロバイダー環境（Claude Code 単体等）でも追加設定なしでそのまま動作し、Claude 内のモデル使い分け（Opus / Sonnet 等）にも対応します。詳細は `.agents/references/model-routing.md` を参照してください。

## セットアップ

1. GitHub で「Use this template」からリポジトリを作成し、clone する
2. WordPress のアプリケーションパスワードを発行する（詳細は `.agents/references/mcp-setup.md`）
3. `.env` ファイルを作成する:
   ```bash
   cp .env.example .env
   ```
   `.env` に WordPress の認証情報を記入する
4. Node ツールをインストールする（**Dev Container を使う場合はこの手順は自動実行されるため不要**）。
   ツール一式は `.agents/tools/` に隔離されており、リポジトリ直下や `poc/` には影響しません:
   ```bash
   corepack enable                       # pnpm を有効化（バージョンは packageManager で固定）
   ( cd .agents/tools && pnpm install --frozen-lockfile )
   # 任意: ツールを PATH に通すと `textlint` 等を直接呼べる
   #   export PATH="$PWD/.agents/tools/node_modules/.bin:$PATH"
   ```
   スクリーンショット機能やアイキャッチ画像生成を使う場合は別途 Chrome / Chromium が必要です（Dev Container には導入済み、ローカルでは screenshot スキルが案内します）。
5. エディタを再起動する（Claude Code: ターミナル再起動、Cursor: アプリ再起動）
6. （任意）マルチモデル分担やモデル使い分けを行いたい場合は、エージェント上で `/setup-models` を実行して `.agents/models.local.yaml` を作成する（未設定でも全ロール `inherit` でそのまま利用可能）

## 推奨環境

Dev Containerを使用することを推奨します。
Dev Containerならば、以下のツールが自動でインストールされます。

- **Node.js + pnpm** — WordPress MCP サーバーの実行や Node ツール（textlint・agent-browser 等）に必要。Node パッケージは `package.json` / `pnpm-lock.yaml` でプロジェクトローカルに固定管理する
- **uv / Python 3** — アイキャッチ画像生成スクリプト等の Python ツール実行（`uv`、https://docs.astral.sh/uv/）および `yomiyasu` の検査スクリプト実行（Python 3 標準ライブラリのみで動作）に必要
- **agent-browser** (推奨) — ブラウザのスクリーンショット撮影に使用。Dev Container では自動導入され、それ以外の環境では screenshot スキルが必要時に導入を案内する（https://github.com/vercel-labs/agent-browser）

## Windows の場合

LinuxやMacを想定しています。
Windowsの場合、次の環境を利用することを推奨します。

- Dev Container
- WSL2
