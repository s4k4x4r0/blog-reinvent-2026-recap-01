---
name: eyecatch
description: ブログ記事のアイキャッチ画像（1200x630 OGP/サムネイル）を動的HTML/CSS+Chromiumで生成する。記事のタイトル・カテゴリ・技術アイコンからレイアウトと配色を自動選定し、生成画像を目視検証して仕上げる。「アイキャッチ作って」「eyecatch生成」「OGP画像」「サムネイル画像」「カバー画像」の依頼時、および記事執筆完了後にアイキャッチが必要なときに使用する。
argument-hint: <記事タイトル or やりたいこと>
---

# eyecatch: 動的アイキャッチ画像生成

記事内容に応じたレイアウト・配色・背景パターン・技術アイコンを組み合わせ、`CloudBuilders` ロゴ入りの 1200×630 PNG を生成する。

## 手順

1. **記事情報を整理する**
   - タイトル: `$ARGUMENTS`、または `project.yaml` / `blog/<article-id>/draft.md` から取得する
   - カテゴリ: 記事の領域を短い英語ラベルに要約する（例: `AWS / Serverless`, `IaC / CI/CD`, `AI Engineering`, `Architecture`）
   - アイコン（0〜2個）: 記事の主題となる AWS サービスや技術ツールを選ぶ。該当する固有名がない記事は指定を省く（抽象アイコンへ自動フォールバック）
   - 出力先: 記事ディレクトリがあれば `blog/<article-id>/images/eyecatch.png`、なければ `eyecatch_output.png`

2. **改行位置とアイコン指定を決める**
   - 長いタイトルは英語複合語（`GitHub Actions`, `Step Functions`）やカタカナ語の切れ目で `\n` を明示し、2〜3行に均等化する（1行目安: 全角12〜16文字）
   - `--layout` と `--palette` は通常 `auto` のままにする（タイトル由来ハッシュで自動的に型と明暗を分散し、一覧での連続被りを防ぐ）
   - 2アイコンの比較記事は `compare-duel` が自動選択され `VS` ラベルが入る

3. **スクリプトを実行する**

   プロジェクトルートから実行する:

   ```bash
   uv run .agents/skills/eyecatch/scripts/make_eyecatch.py \
     $'Lambda Durable Functions と\nStep Functions を徹底比較' \
     blog/<article-id>/images/eyecatch.png \
     --category "AWS / Serverless" \
     --icon aws:lambda \
     --icon aws:sfn
   ```

   実行ログに選ばれた `layout` / `palette` / `pattern` / `icons` / `size` が出力される。

4. **生成画像を Read ツールで目視確認する（完了条件）**

   以下のすべてを満たした時点で完了とする:
   - 出力サイズが `1200×630` である
   - タイトルが枠内に収まり、1文字だけの不自然な折り返しや単語の分断がない
   - `CloudBuilders` ロゴと技術アイコンが鮮明に表示されている
   - 記事一覧の縮小サムネイルで見ても、タイトルと主題が即座に判別できるコントラストがある

   1つでも満たさない場合は、変更内容をユーザーに伝えてパラメータを調整し再実行する。

## パラメータ選定リファレンス

利用可能なレイアウト・パレット・パターン・抽象アイコン・AWS短縮エイリアスの最新一覧はスクリプト自身から確認する:

```bash
uv run .agents/skills/eyecatch/scripts/make_eyecatch.py --list-options
```

### `--icon` の指定形式（最大2個）

| 形式 | 用途 | 例 |
|---|---|---|
| `aws:<alias or ServiceName>` | AWS 公式サービスアイコン（`~/.cache/eyecatch-icons` にキャッシュ） | `aws:lambda`, `aws:bedrock-agentcore`, `aws:ecs`, `aws:AmazonDynamoDB` |
| `simple:<slug>[:#RRGGBB]` | 汎用技術アイコン（`simple-icons` をブランドカラータイル上に白抜き配置） | `simple:terraform`, `simple:githubactions`, `simple:claude`, `simple:docker` |
| `abstract:<kind>` | ツール名がない抽象記事向け（未指定時はカテゴリ等から自動選定） | `abstract:checklist`, `abstract:architecture`, `abstract:shield` |

### 調整・複数案比較の指針

- **文字が窮屈・改行が不自然**: `\n` で明示改行するか `--size` で調整する
- **雰囲気を変えたい**: `--layout`（例: `dark-glow`, `vivid-frame`, `dual-pane`, `dark-terminal`）や `--palette`、`--accent "#RRGGBB"` を明示指定して再生成する
- **複数案から選びたいと言われたとき**: 異なる `--layout`（例: ライト系1案＋ダーク系1案＋枠フレーム系1案）を一時ファイルに生成して Read で確認・比較し、採用案を最終出力先へ保存する
- **ブラウザ未検出エラー時**: Dev Container 環境では `/usr/bin/chromium` が自動検出される。ローカル環境では Google Chrome / Chromium を導入するか、`AGENT_BROWSER_EXECUTABLE_PATH`（または `EYECATCH_BROWSER_PATH`）を指定する
