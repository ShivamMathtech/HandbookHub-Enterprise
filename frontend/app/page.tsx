"use client";

import { useEffect, useMemo, useState } from "react";
import { BookOpen, Bookmark, Heart, Star } from "lucide-react";
import { useAuth } from "@/components/AuthProvider";
import { BookCard } from "@/components/BookCard";
import { RequireAuth } from "@/components/RequireAuth";
import { Shell } from "@/components/Shell";
import { catalogApi, libraryApi } from "@/lib/api";
import type { Handbook, LibraryDashboard } from "@/lib/types";

export default function HomePage() {
  const { token } = useAuth();
  const [dashboard, setDashboard] = useState<LibraryDashboard | null>(null);
  const [books, setBooks] = useState<Handbook[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!token) return;
    Promise.all([libraryApi.dashboard(token), catalogApi.list()])
      .then(([library, catalog]) => { setDashboard(library); setBooks(catalog.items); })
      .catch((e: Error) => setError(e.message));
  }, [token]);

  const enriched = useMemo(() => books.map((book) => {
    const item = dashboard?.items.find((entry) => entry.handbook.id === book.id);
    return { book, item };
  }), [books, dashboard]);

  return (
    <RequireAuth>
      <Shell>
        <section className="page-heading"><div><span className="eyebrow">PERSONAL LIBRARY</span><h1>Your handbook workspace</h1><p>Read your books, track progress, bookmark key resources, and give every handbook a star rating.</p></div><a className="primary-button" href="/catalog"><BookOpen size={18} /> Browse all books</a></section>
        {error && <div className="alert">{error}</div>}
        <section className="stats-grid">
          <div className="stat-card"><BookOpen /><span><strong>{dashboard?.totals.books_in_library ?? 0}</strong><small>Books in library</small></span></div>
          <div className="stat-card"><Bookmark /><span><strong>{dashboard?.totals.bookmarks ?? 0}</strong><small>Bookmarks</small></span></div>
          <div className="stat-card"><Heart /><span><strong>{dashboard?.totals.favorites ?? 0}</strong><small>Favorites</small></span></div>
          <div className="stat-card"><Star /><span><strong>{dashboard?.totals.average_rating_given ?? 0}</strong><small>Average rating</small></span></div>
        </section>
        <section className="section" id="library"><div className="section-heading"><div><h2>Your Library</h2><p>All published handbooks with your personal reading state.</p></div><a href="/catalog">View catalog →</a></div><div className="books-grid">{enriched.map(({ book, item }) => <BookCard key={book.id} book={book} progress={item?.percent_complete ?? 0} rating={item?.rating} favorite={item?.is_favorite} />)}</div></section>
        <section className="section" id="continue"><div className="section-heading"><div><h2>Continue Reading</h2><p>Pick up exactly where you left off.</p></div></div><div className="horizontal-list">{dashboard?.continue_reading.length ? dashboard.continue_reading.map((item) => <a className="continue-card" href={`/books/${item.handbook.slug}`} key={item.handbook.id}><div><span className="category-chip">Page {item.current_page}</span><h3>{item.handbook.title}</h3><p>{item.handbook.subtitle}</p><div className="progress"><span style={{ width: `${item.percent_complete}%` }} /></div><small>{Math.round(item.percent_complete)}% complete</small></div><span className="circle-action">▶</span></a>) : <div className="empty-state">Open any handbook and save a page to begin your reading history.</div>}</div></section>
        <section className="section split-sections"><div id="favorites"><div className="section-heading"><div><h2>Favorites</h2><p>Your starred collection.</p></div></div><div className="compact-list">{dashboard?.favorites.length ? dashboard.favorites.map((item) => <a href={`/books/${item.handbook.slug}`} key={item.handbook.id}><Heart fill="currentColor" /><span><strong>{item.handbook.title}</strong><small>{item.handbook.category}</small></span></a>) : <p className="empty-copy">No favorite books yet.</p>}</div></div><div id="rated"><div className="section-heading"><div><h2>Top Rated by You</h2><p>Handbooks you found most valuable.</p></div></div><div className="compact-list">{dashboard?.rated.length ? dashboard.rated.map((item) => <a href={`/books/${item.handbook.slug}`} key={item.handbook.id}><Star fill="currentColor" /><span><strong>{item.handbook.title}</strong><small>{item.rating}.0 out of 5</small></span></a>) : <p className="empty-copy">Rate a book after reading it.</p>}</div></div></section>
      </Shell>
    </RequireAuth>
  );
}
