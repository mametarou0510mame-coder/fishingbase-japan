"use client";

// 場所を探して★（お気に入り）に登録する小窓。名前で探す・現在地から近い順
import { useEffect, useRef, useState } from "react";
import Star from "@/app/components/Star";
import { tideFavId, toggleFavorite } from "@/lib/favorites";
import { loadSpotList, loadTideList } from "@/lib/point";

type Item = { id: string; name: string; sub: string; lat: number; lon: number };

export default function AddPoint({ open, favs, onClose, onAdd }: { open: boolean; favs: string[]; onClose: () => void; onAdd: (id: string) => void }) {
  const ref = useRef<HTMLDialogElement>(null);
  const [items, setItems] = useState<Item[] | null>(null);
  const [q, setQ] = useState("");
  const [me, setMe] = useState<{ lat: number; lon: number } | null>(null);
  const [msg, setMsg] = useState("");
  useEffect(() => {
    const d = ref.current;
    if (open && d && !d.open) d.showModal();
    if (!open && d?.open) d.close();
    if (!open || items) return;
    Promise.all([loadSpotList(), loadTideList()])
      .then(([s, t]) => {
        setMsg("");
        setItems([
          ...s.map((v) => ({ id: v.slug, name: v.name, sub: `${v.area}・${v.type}`, lat: v.lat, lon: v.lon })),
          ...t.map((v) => ({ id: tideFavId(v.code), name: v.name, sub: `${v.pref}・潮位地点`, lat: v.lat, lon: v.lon })),
        ]);
      })
      .catch(() => setMsg("地点の一覧を読み込めませんでした。電波の良い場所で開き直してください。"));
  }, [open, items]);

  const locate = () => {
    if (!navigator.geolocation) return setMsg("この端末では現在地を使えません。");
    setMsg("現在地を確認中…");
    navigator.geolocation.getCurrentPosition(
      (p) => {
        setMe({ lat: p.coords.latitude, lon: p.coords.longitude });
        setQ("");
        setMsg("");
      },
      () => setMsg("現在地を取得できませんでした。名前で探してください。"),
      { timeout: 10000, maximumAge: 600000 },
    );
  };
  const km = (i: Item) => (me ? Math.hypot((i.lat - me.lat) * 111, (i.lon - me.lon) * 111 * Math.cos((me.lat * Math.PI) / 180)) : 0);
  const words = q.trim().split(/\s+/).filter(Boolean);
  const hits = (items ?? []).filter((i) => words.every((w) => i.name.includes(w) || i.sub.includes(w)));
  // 現在地があれば近い順。なければ、名前に当たったものを府県・エリアだけに当たったものより先に
  const byName = (i: Item) => (words.length && words.every((w) => i.name.includes(w)) ? 0 : 1);
  const shown = [...hits].sort((a, b) => (me ? km(a) - km(b) : byName(a) - byName(b))).slice(0, 40);

  return (
    <dialog ref={ref} className="sheet" aria-label="場所を探す" onClose={onClose} onClick={(e) => e.target === ref.current && onClose()}>
      <div className="sheet-in">
        <header>
          <h2>場所を探して★に追加</h2>
          <button type="button" className="sheet-x" aria-label="閉じる" onClick={onClose}>
            ×
          </button>
        </header>
        <div className="ap-find">
          <input type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder="例：南港、和歌山、函館" aria-label="釣り場・港の名前や府県で探す" />
          <button type="button" onClick={locate}>
            近い順
          </button>
        </div>
        {msg && <p className="small">{msg}</p>}
        <ul className="ap-list">
          {shown.map((i) => {
            const on = favs.includes(i.id);
            return (
              <li key={i.id}>
                <button
                  type="button"
                  aria-pressed={on}
                  onClick={() => {
                    toggleFavorite(i.id);
                    if (!on) onAdd(i.id);
                  }}
                >
                  <span>
                    <b>{i.name}</b>
                    <small>
                      {i.sub}
                      {me && `・約${km(i) < 10 ? km(i).toFixed(1) : Math.round(km(i))}km`}
                    </small>
                  </span>
                  <i className={on ? "star on" : "star"} aria-hidden>
                    <Star on={on} />
                  </i>
                </button>
              </li>
            );
          })}
        </ul>
        {items && !shown.length && <p className="small">見つかりませんでした。府県名でも探せます。</p>}
        {hits.length > shown.length && <p className="small">ほか{hits.length - shown.length}地点。名前を入れると絞り込めます。</p>}
      </div>
    </dialog>
  );
}
