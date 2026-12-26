import Link from "next/link";
import { TOOLS, type Tool } from "@/lib/tools";

const ICON: Record<Tool["icon"], React.ReactNode> = {
  lure: <path d="M3 12c3-4 9-5 14-1l4-3v8l-4-3c-5 4-11 3-14-1Zm4-1h.01M9 15.500v2.500M14 14.500V17" />,
  reel: <path d="M12 20a8 8 0 1 0 0-16 8 8 0 0 0 0 16Zm0-5a3 3 0 1 0 0-6 3 3 0 0 0 0 6ZM20 12h2" />,
  weight: <path d="M12 2v3M12 5c3.5 4 5 7 5 10a5 5 0 0 1-10 0c0-3 1.5-6 5-10ZM3 22h18" />,
  tide: <path d="M2 9c3-4 6-4 9 0s7 4 11 0M2 16c3-4 6-4 9 0s7 4 11 0" />,
  print: <path d="M5 3h14v18H5zM8 12c2-3 5-3 7 0l2-1.500v3L15 12c-2 3-5 3-7 0Z" />,
  map: <path d="M12 21c-4-5-6.5-8-6.5-11.200a6.5 6.5 0 0 1 13 0C18.5 13 16 16 12 21Z" />,
  plan: <path d="M6 4h12v16H6zM9 9h6M9 13h6M9 17h3" />,
};

export default function ToolCards({ limit }: { limit?: number }) {
  return (
    <ul className="tools">
      {TOOLS.slice(0, limit).map((t) => {
        const body = (
          <>
            <svg width={30} height={30} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.7} strokeLinecap="round" strokeLinejoin="round" aria-hidden>
              {ICON[t.icon]}
            </svg>
            <span>
              <b>{t.name}</b>
              {!t.ready && <em>準備中</em>}
              <small>{t.text}</small>
            </span>
          </>
        );
        return <li key={t.href}>{t.ready ? <Link href={t.href}>{body}</Link> : <div className="soon">{body}</div>}</li>;
      })}
    </ul>
  );
}
