"use client";

import { useSearchParams } from "next/navigation";
import { Suspense, useEffect, useMemo, useState } from "react";
import { Search, SlidersHorizontal } from "lucide-react";
import { BookCard } from "@/components/BookCard";
import { Shell } from "@/components/Shell";
import { catalogApi } from "@/lib/api";
import type { Handbook } from "@/lib/types";

function CatalogContent() {
  const params = useSearchParams();
  const initial = params.get("q") ?? "";
  const [query, setQuery] = useState(initial);
  const [books, setBooks] = useState<Handbook[]>([]);
  const [loading, setLoading] = useState(true);
  useEffect(() => { setLoading(true); catalogApi.list(initial).then((data) => setBooks(data.items)).finally(() => setLoading(false)); }, [initial]);
  const categories = useMemo(() => ["All", ...Array.from(new Set(books.map((book) => book.category)))], [books]);
  const [category, setCategory] = useState("All");
  const visible = books.filter((book) => category === "All" || book.category === category);
  function submit(event: React.FormEvent) { event.preventDefault(); window.location.href = `/catalog?q=${encodeURIComponent(query)}`; }
  return <Shell><section className="page-heading"><div><span className="eyebrow">DISCOVER</span><h1>All handbooks</h1><p>Search practical resources created for students, developers, educators, and working professionals.</p></div></section><form className="catalog-search" onSubmit={submit}><Search /><input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search title, topic, or keyword" /><button>Search</button></form><div className="filter-row"><span><SlidersHorizontal size={17} /> Category</span>{categories.map((item) => <button key={item} onClick={() => setCategory(item)} className={category === item ? "active" : ""}>{item}</button>)}</div>{loading ? <div className="center-screen small"><div className="spinner" /></div> : <div className="books-grid">{visible.map((book) => <BookCard key={book.id} book={book} />)}</div>}</Shell>;
}

export default function CatalogPage() { return <Suspense><CatalogContent /></Suspense>; }
