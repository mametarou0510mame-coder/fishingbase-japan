"use client";

import Star from "@/app/components/Star";
import { useFavorites } from "@/app/components/useFavorites";
import { toggleFavorite } from "@/lib/favorites";

// slug は釣り場の slug、または潮位地点の "tide:<地点記号>"。name を渡すと★だけの小さいボタンになる
export default function FavoriteButton({ slug, name }: { slug: string; name?: string }) {
  const on = (useFavorites() ?? []).includes(slug);
  if (name)
    return (
      <button type="button" className={on ? "star on" : "star"} aria-pressed={on} aria-label={`${name}をお気に入りに登録`} onClick={() => toggleFavorite(slug)}>
        <Star on={on} />
      </button>
    );
  return (
    <button type="button" className={on ? "fav on" : "fav"} aria-pressed={on} onClick={() => toggleFavorite(slug)}>
      {on ? "★ お気に入り登録済み" : "☆ お気に入りに追加"}
    </button>
  );
}
