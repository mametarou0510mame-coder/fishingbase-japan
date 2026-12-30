import type { Metadata } from "next";
import LureLab from "./LureLab";

export const metadata: Metadata = {
  title: "ルアーの泳ぎシミュレーター",
  description: "ミノーの形・重さ・糸・風・潮から、泳ぐ層と泳ぎ方を推定して3Dで見せます。",
  alternates: { canonical: "/tools/lure/" },
};

export default function LurePage() {
  return (
    <div className="wide">
      <LureLab />
    </div>
  );
}
