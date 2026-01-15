# X（旧Twitter）投稿 週次バックアップアプリ 仕様書（for CODEX）

## 1. 目的
- 自分自身の X（旧Twitter）の投稿（つぶやき）を **週1回** 自動で取得し、保存する。
- GitHub Actions を用いて定期実行する。
- API 利用制限と Developer Policy を順守する。

---

## 2. 前提条件・制約

### 2.1 対象範囲
- 対象は **自分の公開アカウントのみ**
- 取得対象は **オリジナル投稿のみ**
  - リツイート（repost）は除外
  - リプライは除外（設定で切り替え可能にしてもよい）

### 2.2 実行頻度
- GitHub Actions の `schedule (cron)` を利用
- **週1回（例: 毎週日曜 03:00 UTC）**

### 2.3 API 利用前提
- X API v2 を使用
- 認証方式: **Bearer Token（App-only / OAuth 2.0）**
- 想定プラン:
  - Free または Basic
  - 週1回・1アカウントのみのため **reads 上限には十分余裕がある**

---

## 3. 使用する X API エンドポイント

### 3.1 ユーザーID取得
- エンドポイント: GET https://api.x.com/2/users/by/username/{username}
- 用途  
- ユーザー名 → user_id の解決
- 備考  
- user_id は変更されないため、初回取得後はキャッシュしてよい

### 3.2 投稿取得（メイン）
- エンドポイント: GET https://api.x.com/2/users/{id}/tweets
- 主なクエリパラメータ
- `since_id`: 前回取得時の最新 tweet id
- `exclude`: `retweets,replies`
- `max_results`: 100
- `tweet.fields`: `id,text,created_at`

---

## 4. 差分取得の方針

- 初回実行:
- `since_id` を指定せず、直近の投稿を最大100件取得
- 2回目以降:
- 前回保存した `latest_tweet_id` を `since_id` に指定
- 新規投稿のみ取得
- レスポンスの `meta.newest_id` を次回用に保存する

---

## 5. 保存仕様

### 5.1 保存形式
- JSON Lines（1投稿 = 1行） または JSON 配列
- 例:
```json
{
  "id": "1234567890",
  "created_at": "2025-01-01T12:34:56Z",
  "text": "Hello X!",
  "fetched_at": "2026-01-01T00:00:00Z"
}
```

### 5.2 保存先
- GitHub Actions 実行環境上でファイル生成
- リポジトリ内の data/ ディレクトリに保存
    - 例: data/tweets_2026-01.json
- 取得後、GitHub Actions から コミット & プッシュ

## 6. GitHub Actions 構成

### 6.1 Secrets
- X_BEARER_TOKEN
    - X Developer Portal で発行した Bearer Token

### 6.2 Workflow の要件
- on.schedule で週1回実行
- 手動実行 (workflow_dispatch) も可能にする
- 処理ステップ:
    - リポジトリを checkout
    - スクリプト実行（Node.js or Python）
    - 投稿取得
    - JSON 保存
    - 差分 state（latest_tweet_id）更新
    - 変更があれば commit & push

## 7. エラーハンドリング
- HTTP ステータスコード != 200 の場合
    - エラーログを出力して終了（retry は不要）
- rate limit (429) の場合
    - 即時失敗で終了（週1回のため再試行不要）
- 新規投稿が0件の場合
    - 正常終了（commit は不要）

## 8. ポリシー・規約順守
- レート制限の回避行為を行わない
- APIキー（Bearer Token）は GitHub Secrets にのみ保存
- 取得データは 個人利用目的のバックアップ
- 公開再配布・全文検索サービス等は行わない
- 削除済み投稿への追従は必須要件ではない（個人バックアップ用途）

## 9. 実装言語の指針（CODEX向け）
- Node.js (fetch / axios) または Python (requests)
- 依存関係は最小限
- 設定値（username, paths）は定数 or 環境変数で管理
- 可読性を優先し、1ファイル完結でもよい

## 10. 成果物
- GitHub Actions workflow (.github/workflows/fetch-x.yml)
- 投稿取得スクリプト（例: scripts/fetch_x_posts.py）
- 保存データ (data/*.json)
- state 管理ファイル（例: state.json）

## 11. 非目標（やらないこと）
- 検索 API の使用
- 他人のアカウントの大量取得
- リアルタイム取得
- 分析・可視化機能

以上の仕様に基づき、実装を行うこと。