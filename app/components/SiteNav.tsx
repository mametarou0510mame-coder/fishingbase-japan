"use client";

// サイト共通のメニュー。PC は上の5項目、スマホは下のタブ。残りのページは「メニュー」の小窓にまとめる。
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";

type IconName = "home" | "tide" | "map" | "tool" | "menu";

const MAIN: { href: string; label: string; match: string[] }[] = [
  { href: "/", label: "ホーム", match: [] },
  { href: "/shio/", label: "潮・海況", match: ["/shio", "/tide"] },
  { href: "/kansai/", label: "釣り場", match: ["/kansai", "/spots", "/map", "/news"] },
  { href: "/guide/", label: "釣り方", match: ["/guide", "/column", "/species", "/start", "/safety"] },
  { href: "/tools/", label: "ツール", match: ["/tools", "/gyotaku"] },
];
const TABS: { href: string; label: string; icon: IconName; match: string[] }[] = [
  { href: "/", label: "ホーム", icon: "home", match: [] },
  { href: "/shio/", label: "潮", icon: "tide", match: ["/shio", "/tide"] },
  { href: "/app/", label: "地図", icon: "map", match: ["/app", "/map"] },
  { href: "/tools/", label: "ツール", icon: "tool", match: ["/tools", "/gyotaku"] },
];
const GROUPS: { title: string; links: [string, string][] }[] = [
  { title: "潮と海", links: [["/shio/", "潮・海況（7日間）"], ["/tide/", "全国のタイドグラフ"]] },
  { title: "釣り場", links: [["/app/", "地図で選ぶ"], ["/kansai/", "条件で探す"], ["/kansai/area/", "エリア別の釣果"], ["/map/", "魚で絞る地図"], ["/news/", "休園・ルール変更"]] },
  { title: "魚と釣り方", links: [["/start/", "はじめての釣り"], ["/guide/", "釣り方ガイド"], ["/species/", "魚種"], ["/kansai/month/", "月別に釣れる魚"], ["/column/", "コラム"], ["/safety/fish/", "危険な魚"]] },
  { title: "道具とツール", links: [["/tools/", "ツール一覧"], ["/gyotaku/", "魚拓・釣果記録"], ["/gear/", "道具"], ["/gear/sale/", "セール"]] },
];

const ICON: Record<IconName, React.ReactNode> = {
  home: <path d="M3 11 12 4l9 7M5.5 9.5V20h13V9.5M10 20v-5.5h4V20" />,
  tide: <path d="M2 9c3-4 6-4 9 0s7 4 11 0M2 16c3-4 6-4 9 0s7 4 11 0" />,
  map: <path d="M12 21c-4-5-6.5-8-6.5-11.2a6.5 6.5 0 0 1 13 0C18.5 13 16 16 12 21Zm0-9a2.3 2.3 0 1 0 0-4.6 2.3 2.3 0 0 0 0 4.6Z" />,
  tool: <path d="M4 7h9M17 7h3M4 17h3M11 17h9M15 9.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5ZM9 19.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5Z" />,
  menu: <path d="M4 7h16M4 12h16M4 17h16" />,
};
const Icon = ({ name }: { name: IconName }) => (
  <svg width={24} height={24} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.9} strokeLinecap="round" strokeLinejoin="round" aria-hidden>
    {ICON[name]}
  </svg>
);

export default function SiteNav() {
  const path = usePathname() ?? "/";
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const d = ref.current;
    if (open && d && !d.open) d.showModal();
    if (!open && d?.open) d.close();
  }, [open]);
  useEffect(() => setOpen(false), [path]);
  const cur = (href: string, match: string[]) => (href === "/" ? path === "/" : match.some((m) => path === m || path.startsWith(`${m}/`)));
  return (
    <>
      <nav className="nav-main" aria-label="メイン">
        {MAIN.map((l) => (
          <Link key={l.href} href={l.href} aria-current={cur(l.href, l.match) ? "page" : undefined}>
            {l.label}
          </Link>
        ))}
        <button type="button" onClick={() => setOpen(true)} aria-haspopup="dialog">
          <Icon name="menu" />
          メニュー
        </button>
      </nav>
      <nav className="tabbar" aria-label="下のタブ">
        {TABS.map((t) => (
          <Link key={t.href} href={t.href} aria-current={cur(t.href, t.match) ? "page" : undefined}>
            <Icon name={t.icon} />
            {t.label}
          </Link>
        ))}
        <button type="button" onClick={() => setOpen(true)} aria-haspopup="dialog">
          <Icon name="menu" />
          メニュー
        </button>
      </nav>
      <dialog ref={ref} className="sheet" aria-label="メニュー" onClose={() => setOpen(false)} onClick={(e) => e.target === ref.current && setOpen(false)}>
        <div className="sheet-in">
          <header>
            <h2>メニュー</h2>
            <button type="button" className="sheet-x" aria-label="閉じる" onClick={() => setOpen(false)}>
              ×
            </button>
          </header>
          <div className="menu-groups">
            {GROUPS.map((g) => (
              <section key={g.title}>
                <h3>{g.title}</h3>
                <ul>
                  {g.links.map(([href, label]) => (
                    <li key={href}>
                      <Link href={href} onClick={() => setOpen(false)}>
                        {label}
                      </Link>
                    </li>
                  ))}
                </ul>
              </section>
            ))}
          </div>
        </div>
      </dialog>
    </>
  );
}
