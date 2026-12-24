// コラム（content/columns/*.json）。釣り人が検索で調べる疑問に、1本で1つ答える。
// 決まりは docs/strategy/column.md。公開日（date）が今日（日本時間）以前のものだけをサイトに出す。
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

export type ColumnSection = { h: string; p: string[]; list?: string[] };
export type Column = {
  slug: string;
  no: number;
  date: string; // 公開日 YYYY-MM-DD
  updated?: string;
  theme: string;
  keyword: string; // ねらう検索語
  title: string;
  description: string;
  answer: string; // 最初に書く答え
  sections: ColumnSection[];
  takeaway: string; // 次の釣行で試すこと（1つ）
  video?: { youtube: string; title: string };
  guide?: string; // 関連する釣り方ガイドの slug（最近の釣果を出すのにも使う）
  links: { href: string; label: string }[];
  sources: { label: string; url: string }[];
};
// 予定表（_plan.json）。video は埋め込む動画の slug（data/sns/long-posts.json）、facts は docs/research/fish-knowledge.md の節
export type ColumnPlan = { no: number; date?: string; theme: string; keyword: string; title: string; video?: string; facts?: string };

const DIR = join(process.cwd(), "content/columns");

// 日本時間の今日（ビルドした日）
const todayJst = () => new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10);

let cache: Column[] | null = null;
export function columns(): Column[] {
  if (cache) return cache;
  const today = todayJst();
  cache = readdirSync(DIR)
    .filter((f) => f.endsWith(".json") && !f.startsWith("_"))
    .map((f) => JSON.parse(readFileSync(join(DIR, f), "utf8")) as Column)
    .filter((c) => c.date <= today)
    .sort((a, b) => (a.date === b.date ? b.no - a.no : a.date < b.date ? 1 : -1));
  return cache;
}

export const findColumn = (slug: string) => columns().find((c) => c.slug === slug);

export function columnPlan(): ColumnPlan[] {
  return JSON.parse(readFileSync(join(DIR, "_plan.json"), "utf8")) as ColumnPlan[];
}

export const COLUMN_THEMES = ["釣れない悩み", "どこに投げる？", "海の中のしくみ", "船釣り"] as const;

export const jpDate = (d: string) => d.replace(/^(\d+)-0?(\d+)-0?(\d+)$/, "$1年$2月$3日");
