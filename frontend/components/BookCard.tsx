"use client";

import Image from "next/image";
import Link from "next/link";
import { Bookmark, Star } from "lucide-react";
import type { Handbook } from "@/lib/types";

const fallback = "https://images.unsplash.com/photo-1543002588-bfa74002ed7e?auto=format&fit=crop&w=800&q=80";

export function BookCard({ book, progress = 0, rating, favorite = false }: { book: Handbook; progress?: number; rating?: number | null; favorite?: boolean }) {
  return (
    <article className="book-card">
      <Link href={`/books/${book.slug}`} className="cover-wrap">
        <Image src={book.cover_url || fallback} alt={`${book.title} cover`} fill sizes="240px" className="cover-image" />
        <span className="category-chip">{book.category}</span>
      </Link>
      <div className="book-card-body">
        <div className="book-title-row">
          <div>
            <h3><Link href={`/books/${book.slug}`}>{book.title}</Link></h3>
            <p>{book.subtitle}</p>
          </div>
          <Bookmark size={18} fill={favorite ? "currentColor" : "none"} className={favorite ? "purple" : "muted"} />
        </div>
        <div className="progress-label"><span>{Math.round(progress)}% complete</span><span>{book.page_count} pages</span></div>
        <div className="progress"><span style={{ width: `${Math.min(100, progress)}%` }} /></div>
        <div className="book-meta"><span><Star size={16} fill="currentColor" /> {rating ?? (book.average_rating || "New")}</span><span>{book.author}</span></div>
      </div>
    </article>
  );
}
