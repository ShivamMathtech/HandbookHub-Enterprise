"use client";

import Image from "next/image";
import Link from "next/link";
import { Bookmark, ChevronLeft, ChevronRight, Download, Heart, MessageSquareText, Save } from "lucide-react";
import { useParams } from "next/navigation";
import { useEffect, useMemo, useState } from "react";
import { useAuth } from "@/components/AuthProvider";
import { RequireAuth } from "@/components/RequireAuth";
import { Shell } from "@/components/Shell";
import { Stars } from "@/components/Stars";
import { catalogApi, libraryApi } from "@/lib/api";
import type { Handbook, InteractionState } from "@/lib/types";

const fallback = "https://images.unsplash.com/photo-1543002588-bfa74002ed7e?auto=format&fit=crop&w=800&q=80";

export default function ReaderPage() {
  const params = useParams<{ slug: string }>();
  const { token } = useAuth();
  const [book, setBook] = useState<Handbook | null>(null);
  const [state, setState] = useState<InteractionState | null>(null);
  const [page, setPage] = useState(1);
  const [note, setNote] = useState("");
  const [message, setMessage] = useState("");

  useEffect(() => {
    if (!token) return;
    catalogApi.get(params.slug).then(async (data) => {
      setBook(data);
      const interaction = await libraryApi.state(token, data.id);
      setState(interaction); setPage(interaction.current_page); setNote(interaction.note);
    });
  }, [params.slug, token]);

  const pdfUrl = useMemo(() => book ? catalogApi.fileUrl(book.id) : "", [book]);
  async function savePage(nextPage: number) { if (!token || !book) return; const safe = Math.max(1, Math.min(nextPage, book.page_count)); setPage(safe); setState(await libraryApi.progress(token, book.id, safe)); }
  async function saveNote() { if (!token || !book) return; setState(await libraryApi.note(token, book.id, note)); setMessage("Note saved"); setTimeout(() => setMessage(""), 1800); }

  return <RequireAuth><Shell>{!book || !state ? <div className="center-screen"><div className="spinner" /></div> : <div className="reader-layout"><section className="reader-main"><div className="reader-title"><Link href="/"><ChevronLeft /> Back to library</Link><div><span className="eyebrow">{book.category}</span><h1>{book.title}</h1><p>{book.subtitle}</p></div></div><div className="pdf-stage">{book.has_file ? <iframe title={`${book.title} PDF reader`} src={`${pdfUrl}#page=${page}&view=FitH`} /> : <div className="pdf-placeholder"><div className="mock-page"><h2>{page}</h2><h3>{page === 1 ? "Introduction" : `Chapter page ${page}`}</h3><p>{book.description}</p><div className="diagram"><span>User</span><b>→</b><span>HandbookHub</span><b>→</b><span>Knowledge</span></div></div><p>The seeded catalog has metadata only. Sign in as admin and upload a PDF through the documented API to activate the real embedded reader.</p></div>}<div className="reader-controls"><button onClick={() => savePage(page - 1)} disabled={page <= 1}><ChevronLeft /></button><label>Page <input type="number" min={1} max={book.page_count} value={page} onChange={(e) => savePage(Number(e.target.value))} /> of {book.page_count}</label><button onClick={() => savePage(page + 1)} disabled={page >= book.page_count}><ChevronRight /></button><a href={pdfUrl} target="_blank" rel="noreferrer"><Download size={18} /> Open PDF</a></div></div></section><aside className="reader-sidebar"><div className="selected-book"><div className="selected-cover"><Image src={book.cover_url || fallback} alt="" fill sizes="180px" /></div><div><span className="category-chip">{book.category}</span><h2>{book.title}</h2><p>By {book.author}</p></div></div><div className="progress-panel"><div><strong>{Math.round(state.percent_complete)}%</strong><span>Reading progress</span></div><div className="progress"><span style={{ width: `${state.percent_complete}%` }} /></div><small>Last saved at page {state.current_page}</small></div><div className="reader-card"><h3>Your Rating</h3><p>How useful was this handbook?</p><Stars value={state.rating ?? 0} onChange={async (score) => token && setState(await libraryApi.rating(token, book.id, score))} /></div><div className="action-grid"><button className={state.is_favorite ? "active" : ""} onClick={async () => token && setState(await libraryApi.favorite(token, book.id, !state.is_favorite))}><Heart fill={state.is_favorite ? "currentColor" : "none"} />{state.is_favorite ? "Starred" : "Favorite"}</button><button className={state.is_bookmarked ? "active" : ""} onClick={async () => token && setState(await libraryApi.bookmark(token, book.id, !state.is_bookmarked))}><Bookmark fill={state.is_bookmarked ? "currentColor" : "none"} />{state.is_bookmarked ? "Bookmarked" : "Bookmark"}</button></div><div className="reader-card"><h3><MessageSquareText size={18} /> Private note</h3><textarea value={note} onChange={(e) => setNote(e.target.value)} placeholder="Add a personal note about this book..." /><button className="primary-button full" onClick={saveNote}><Save size={17} /> Save note</button>{message && <small className="success">{message}</small>}</div><div className="book-details"><p><strong>Pages</strong><span>{book.page_count}</span></p><p><strong>Community rating</strong><span>{book.average_rating || "New"}</span></p><p><strong>Tags</strong><span>{book.tags.join(", ")}</span></p></div></aside></div>}</Shell></RequireAuth>;
}
