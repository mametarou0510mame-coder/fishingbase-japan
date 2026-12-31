# Threads・X の自動投稿を始める手順（2027-01-01）

仕組み（scripts/sns/post.py・.github/workflows/sns.yml）はできている。足りないのは鍵だけ。
鍵を登録したSNSから、次の枠で自動で投稿が始まる（片方だけでもよい）。鍵の値はチャットに貼らない。

## 出すもの（それぞれ1日2件、文字だけ）
- 昼（12:40ごろ）：最新の釣果まとめ
- 夜（18:40ごろ）：明日のねらい目（金曜は週末の釣り予報、土曜の夜は出さない）
- Threads はサイトへのリンク付き。X はリンクなし（リンク付きは1件 $0.200、なしは $0.015）

## 鍵の登録場所（共通）
https://github.com/mametarou0510mame-coder/fishingbase-japan/settings/secrets/actions →「New repository secret」

## Threads（無料）
1. ツレドキの Threads アカウントを用意する（公開プロフィール。非公開だと許可を延長できない）
2. https://developers.facebook.com/apps で「Threads API にアクセス」のアプリを作る（Instagram 用のアプリとは別でよい）
3. ユースケース → カスタマイズ で threads_content_publish を追加する（threads_basic は最初から入っている）
4. 同じ画面の「設定」→「Threadsテスターを追加または削除」でツレドキのアカウントを追加し、Threads の 設定 → アカウント → ウェブサイトのアクセス許可 で承認する
5. 「設定」の下のほうの「ユーザートークン生成ツール」でアクセストークンを生成する
6. Secret に登録：THREADS_TOKEN
- トークンは60日で切れる。GH_PAT（このリポジトリの Secrets を書きかえられる GitHub トークン）を登録すると、週1回自動で延長する。無ければ60日ごとに5・6をやり直す

## X（従量課金。1日2件で月 $1 ほど）
1. https://console.x.com にツレドキの X アカウントでサインインし、開発者登録をする
2. クレジットを買う（$5 から選べる。2026年7月の記事の情報）。支出の上限も設定できる。自動チャージは使わなくてよい
3. アプリの認証設定で、権限を「読み取りと書き込み」にする（ウェブサイトURLはサイトのURL）
4. 権限を変えたあとに、OAuth 1.0a のコンシューマーキーとアクセストークンを発行する（先に発行したものは読み取り専用のまま）
5. Secret に登録：X_API_KEY・X_API_SECRET（コンシューマーキー）、X_ACCESS_TOKEN・X_ACCESS_SECRET（アクセストークン）

## 守っていること
- 二重投稿は関所（scripts/sns/dedupe.py）が止める。投稿できたか分からないときも出し直さない
- 遅れて夜中・朝に動いた回と、サイトのデータが24時間より古い回は出さない
- X の自動化ルール（https://help.x.com/en/rules-and-policies/x-automation ）：投稿は公式 API だけ。トレンドに乗せる自動投稿・AI の自動返信はしない
- 止めたいとき：GitHub の Actions →「SNS auto post」→ Disable workflow

## 朝のネタ枠（Threads だけ）

- 毎朝のコラムの公開（Deploy site）が終わると動き、7〜11時台だけ、`content/threads/neta.json` の先頭から1日1本を出す。
- 出すのは `"go": "2027-01-02"` のように出してよい日が付き、その日が来たネタだけ。オーナーの go が出たものに付ける。付いていなければ何も出ない。
- 止めるときは `"go"` を消す。コラムの公開が無い日は出ない。
- Threads の投稿には、トピック「釣り」を付ける。断られたらトピックなしで出す。
