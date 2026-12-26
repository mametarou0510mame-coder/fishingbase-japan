"use client";

import { useEffect, useState } from "react";
import { onFavoritesChange, readFavorites } from "@/lib/favorites";

// お気に入りの一覧。読み込む前（サーバーで作った画面）は null
export function useFavorites(): string[] | null {
  const [list, setList] = useState<string[] | null>(null);
  useEffect(() => {
    const read = () => setList(readFavorites());
    read();
    return onFavoritesChange(read);
  }, []);
  return list;
}
