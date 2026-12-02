# 東北ずん子・ずんだもんプロジェクトの公式3Dモデル

**モデルのデータは公開リポジトリに入れない**（.gitignore 済み。再配布にあたるおそれがあるため）。

- 東北きりたん：公式の無料 MMD モデル https://zunko.jp/sozai/model/kiritan_pmx_1.zip を、書き出しのときに `scripts/cg/fetch_zunko.sh` が取ってくる（cg-video.yml・cg-stills.yml）。`kiritan_pmx_1/kiritan.pmx` を main.js の ntPmxLoad が MMDLoader（three r160）で読む。VRM（BOOTH）は有料（3,300円）なので使わない（オーナー判断 2026-12-02）。
- ずんだもん（人型）：公式 BOOTH https://tohozunko.booth.pm/items/3733351 の MMD 版（Zundamon_2025_MMD_A.pmx と tex/ の png 2枚。オーナーが 2026-12-02 に用意）。**暗号化して `zundamon.tar.enc` として置く**（AES-256-CBC・pbkdf2 20万回。鍵は GitHub Secrets の `ZUNKO_KEY`、オーナーが登録）。fetch_zunko.sh が書き出しのときに `zundamon/zundamon.pmx` に戻し、ntPmxLoad が読む。中身を差しかえるときは同じ鍵で暗号化し直す。

利用条件：https://zunko.jp/guideline.html（動画での利用可。個人の YouTube の広告は非商用の範囲。アフィリエイトについての記述はない）
cg-nayami-tonari（釣れないのだ。）で使う。
