"use client";

import { FormEvent, useEffect, useState } from "react";
import { CheckCircle2, FileUp, PlusCircle, ShieldCheck } from "lucide-react";
import { useAuth } from "@/components/AuthProvider";
import { RequireAuth } from "@/components/RequireAuth";
import { Shell } from "@/components/Shell";
import { adminApi } from "@/lib/api";
import type { Handbook } from "@/lib/types";

const emptyForm = {
  title: "",
  slug: "",
  subtitle: "",
  description: "",
  author: "Shivam Singh",
  category: "Programming",
  tags: "",
  page_count: 1,
  status: "draft",
  is_featured: false,
  cover_url: "",
};

export default function AdminPage() {
  const { user, token } = useAuth();
  const [books, setBooks] = useState<Handbook[]>([]);
  const [form, setForm] = useState(emptyForm);
  const [file, setFile] = useState<File | null>(null);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [busy, setBusy] = useState(false);

  async function load() {
    if (!token || user?.role !== "admin") return;
    setBooks(await adminApi.list(token));
  }

  useEffect(() => { void load(); }, [token, user?.role]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!token) return;
    setBusy(true); setError(""); setSuccess("");
    try {
      const created = await adminApi.create(token, {
        ...form,
        tags: form.tags.split(",").map((tag) => tag.trim()).filter(Boolean),
        cover_url: form.cover_url || null,
      });
      if (file) await adminApi.upload(token, created.id, file);
      setSuccess(`Created ${created.title}${file ? " and uploaded its PDF" : ""}.`);
      setForm(emptyForm); setFile(null); await load();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Unable to create handbook");
    } finally { setBusy(false); }
  }

  async function publish(book: Handbook) {
    if (!token) return;
    await adminApi.update(token, book.id, { status: book.status === "published" ? "draft" : "published" });
    await load();
  }

  return <RequireAuth><Shell>{user?.role !== "admin" ? <div className="permission-card"><ShieldCheck size={42} /><h1>Administrator access required</h1><p>Sign in with the seeded admin account to open the publishing studio.</p></div> : <><section className="page-heading"><div><span className="eyebrow">ADMIN STUDIO</span><h1>Publish your handbooks</h1><p>Create catalog metadata, upload PDF files, feature selected titles, and control publication status.</p></div></section><div className="admin-layout"><form className="admin-form" onSubmit={submit}><div className="section-heading"><div><h2><PlusCircle size={22} /> New handbook</h2><p>Complete the metadata and optionally attach a PDF.</p></div></div><div className="form-grid"><label><span>Title</span><input value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value, slug: form.slug || e.target.value.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/(^-|-$)/g, "") })} required /></label><label><span>Slug</span><input value={form.slug} onChange={(e) => setForm({ ...form, slug: e.target.value })} required pattern="[a-z0-9]+(?:-[a-z0-9]+)*" /></label><label className="wide"><span>Subtitle</span><input value={form.subtitle} onChange={(e) => setForm({ ...form, subtitle: e.target.value })} /></label><label className="wide"><span>Description</span><textarea value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} /></label><label><span>Author</span><input value={form.author} onChange={(e) => setForm({ ...form, author: e.target.value })} /></label><label><span>Category</span><input value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })} /></label><label><span>Tags, comma separated</span><input value={form.tags} onChange={(e) => setForm({ ...form, tags: e.target.value })} /></label><label><span>Page count</span><input type="number" min={1} value={form.page_count} onChange={(e) => setForm({ ...form, page_count: Number(e.target.value) })} /></label><label className="wide"><span>Cover image URL</span><input type="url" value={form.cover_url} onChange={(e) => setForm({ ...form, cover_url: e.target.value })} /></label><label><span>Status</span><select value={form.status} onChange={(e) => setForm({ ...form, status: e.target.value })}><option value="draft">Draft</option><option value="published">Published</option></select></label><label className="check-label"><input type="checkbox" checked={form.is_featured} onChange={(e) => setForm({ ...form, is_featured: e.target.checked })} /><span>Feature this handbook</span></label><label className="upload-box wide"><FileUp /><span>{file ? file.name : "Select a PDF up to the configured upload limit"}</span><input type="file" accept="application/pdf" onChange={(e) => setFile(e.target.files?.[0] ?? null)} /></label></div>{error && <div className="alert">{error}</div>}{success && <div className="success-box"><CheckCircle2 />{success}</div>}<button className="primary-button" disabled={busy}>{busy ? "Publishing..." : "Create handbook"}</button></form><section className="admin-list"><div className="section-heading"><div><h2>Catalog management</h2><p>{books.length} handbook records</p></div></div>{books.map((book) => <article key={book.id}><div><span className="category-chip">{book.category}</span><h3>{book.title}</h3><p>{book.subtitle}</p><small>{book.has_file ? "PDF ready" : "No PDF"} · {book.page_count} pages</small></div><div><span className={`status-pill ${book.status}`}>{book.status}</span><button onClick={() => publish(book)}>{book.status === "published" ? "Move to draft" : "Publish"}</button></div></article>)}</section></div></>}</Shell></RequireAuth>;
}
