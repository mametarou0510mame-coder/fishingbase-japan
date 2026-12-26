// お気に入りの地点。この端末のブラウザだけに保存する（登録不要。サーバーには送らない）。
// 釣り場は slug（例 "nanko-uotsuri-en"）、全国の潮位地点は "tide:<地点記号>"（例 "tide:OS"）で持つ。
const KEY = "tsuredoki:favorites";
const EVENT = "tsuredoki:favorites-changed";

export const tideFavId = (code: string) => `tide:${code}`;
export const tideCodeOf = (id: string) => (id.startsWith("tide:") ? id.slice(5) : null);

export function readFavorites(): string[] {
  try {
    const v = JSON.parse(localStorage.getItem(KEY) ?? "[]");
    return Array.isArray(v) ? [...new Set(v.filter((x): x is string => typeof x === "string"))] : [];
  } catch {
    return [];
  }
}

// 登録・解除して、新しい一覧を返す。保存できない環境では元のまま返す
export function toggleFavorite(id: string): string[] {
  const old = readFavorites();
  const list = old.includes(id) ? old.filter((x) => x !== id) : [...old, id];
  try {
    localStorage.setItem(KEY, JSON.stringify(list));
  } catch {
    return old;
  }
  window.dispatchEvent(new Event(EVENT));
  return list;
}

// 同じページのほかの★や、別のタブでの変更を受け取る
export function onFavoritesChange(f: () => void): () => void {
  const onStorage = (e: StorageEvent) => {
    if (e.key === KEY || e.key === null) f();
  };
  window.addEventListener(EVENT, f);
  window.addEventListener("storage", onStorage);
  return () => {
    window.removeEventListener(EVENT, f);
    window.removeEventListener("storage", onStorage);
  };
}
