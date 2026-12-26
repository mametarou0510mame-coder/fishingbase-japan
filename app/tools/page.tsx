import type { Metadata } from "next";
import ToolCards from "@/app/components/ToolCards";

export const metadata: Metadata = {
  title: "釣りのツール（計算・シミュレーション）",
  description: "タイドグラフ、デジタル魚拓、地図など、釣りの準備と記録に使えるツールの一覧です。",
  alternates: { canonical: "/tools/" },
};

export default function ToolsPage() {
  return (
    <article>
      <h1>ツール</h1>
      <p className="lead">釣りの準備と記録に使える道具箱です。</p>
      <ToolCards />
    </article>
  );
}
