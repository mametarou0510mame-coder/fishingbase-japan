import type { Metadata } from "next";
import { Barlow_Condensed } from "next/font/google";
import LureLab from "./LureLab";

// 数字用の細長い書体
const num = Barlow_Condensed({ weight: ["500", "600"], subsets: ["latin"], display: "swap", variable: "--font-num" });

export const metadata: Metadata = {
  title: "ルアーの泳ぎシミュレーター",
  description: "ミノーの形・重さ・糸・風・潮から、泳ぐ層と泳ぎ方を推定して3Dで見せます。",
  alternates: { canonical: "/tools/lure/" },
  robots: { index: false, follow: false }, // 公開が決まるまで検索に出さない
};

export default function LurePage() {
  return <div className={`wide ${num.variable}`}><LureLab /></div>;
}
