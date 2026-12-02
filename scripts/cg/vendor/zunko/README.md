# 東北ずん子・ずんだもんプロジェクトの公式3Dモデル

**モデルのデータは公開リポジトリに入れない**（.gitignore 済み。再配布にあたるおそれがあるため）。

- 東北きりたん：公式の無料 MMD モデル https://zunko.jp/sozai/model/kiritan_pmx_1.zip を、書き出しのときに `scripts/cg/fetch_zunko.sh` が取ってくる（cg-video.yml・cg-stills.yml）。`kiritan_pmx_1/kiritan.pmx` を main.js の ntPmxLoad が MMDLoader（three r160）で読む。VRM（BOOTH）は有料（3,300円）なので使わない（オーナー判断 2026-12-02）。
- ずんだもん（人型）：公式 BOOTH https://tohozunko.booth.pm/items/3733351（無料。ダウンロードに pixiv のログインが要る → オーナーが入れる）。`zundamon.vrm` を ntVrmLoad が読む。**公開リポジトリに入れずに書き出しで使う置き場所は未定**。

利用条件：https://zunko.jp/guideline.html（動画での利用可。個人の YouTube の広告は非商用の範囲。アフィリエイトについての記述はない）
cg-nayami-tonari（釣れないのだ。）で使う。
