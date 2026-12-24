# Search Console の数字を自動で集める設定（オーナーの作業・1回だけ・無料）

毎朝 5:43 に .github/workflows/gsc-stats.yml が動き、data/seo/gsc.json に直近28日の表示回数・クリック・検索語を保存する。コラムの定期タスクがそれを読む。動かすには、読み取り専用の鍵を1つ作って GitHub に入れる。

## 手順
1. Google Cloud コンソール（https://console.cloud.google.com/）を、Search Console と同じ Google アカウントで開く。プロジェクトは YouTube の投稿で使っているものでよい。
2. 「API とサービス」→「ライブラリ」→「Google Search Console API」を検索 →「有効にする」。
3. 「IAM と管理」→「サービス アカウント」→「サービス アカウントを作成」。名前は tsuredoki-gsc など。ロールは付けなくてよい →「完了」。
4. できたサービス アカウントを開く →「鍵」→「キーを追加」→「新しい鍵を作成」→ JSON →「作成」。JSON ファイルがダウンロードされる。
5. サービス アカウントのメールアドレス（…@….iam.gserviceaccount.com）をコピーする。
6. Search Console（https://search.google.com/search-console）→ ツレドキのサイト →「設定」→「ユーザーと権限」→「ユーザーを追加」。5 のメールアドレスを入れ、権限は「制限付き」→「追加」。
7. GitHub のリポジトリ → Settings → Secrets and variables → Actions →「New repository secret」。Name は `GSC_SA_JSON`、Secret に 4 の JSON ファイルの中身を全部貼る →「Add secret」。
8. GitHub の Actions →「Search Console stats」→「Run workflow」。緑になり、data/seo/gsc.json ができれば完了。

## うまくいかないとき
- 403（permission）：6 のユーザー追加ができていない、または別のサイト（プロパティ）に追加している。
- 403（API has not been used / disabled）：2 の API が有効になっていない。
- プロパティが「ドメイン」型のときは、リポジトリの Variables ではなく workflow の env に `GSC_SITE: sc-domain:<ドメイン>` を足す（いまは URL プレフィックス型 https://tsuredoki-kansai.mametarou0510mame.workers.dev/ を見ている）。

## 守ること
- JSON の鍵はチャットに貼らない・リポジトリに入れない。GitHub Secrets だけに入れる。
- 権限は読み取りだけ（webmasters.readonly）。サイトの設定は変えられない。
