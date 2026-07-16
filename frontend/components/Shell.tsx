"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { Bell, BookOpen, Bookmark, Grid3X3, Heart, Library, LogOut, Search, Settings, Star, UserRound } from "lucide-react";
import { FormEvent, useState } from "react";
import { useAuth } from "./AuthProvider";

const nav = [
  ["/", "My Library", Library],
  ["/catalog", "All Handbooks", Grid3X3],
  ["/#continue", "Continue Reading", BookOpen],
  ["/#favorites", "Favorites", Heart],
  ["/#rated", "Rated Books", Star],
];

export function Shell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const [query, setQuery] = useState("");
  const { user, logout } = useAuth();

  function submit(event: FormEvent) {
    event.preventDefault();
    router.push(`/catalog?q=${encodeURIComponent(query)}`);
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <Link href="/" className="brand"><span className="brand-mark"><BookOpen /></span>HandbookHub</Link>
        <form className="global-search" onSubmit={submit}><Search size={18} /><input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search handbooks, topics, keywords..." /></form>
        <div className="top-actions"><Link href="/catalog" className="top-button"><Grid3X3 size={18} /> Categories</Link><button className="icon-button"><Bell size={20} /><span className="badge">3</span></button><div className="profile"><span className="avatar"><UserRound /></span><span><strong>{user?.full_name ?? "Reader"}</strong><small>{user?.role ?? "guest"}</small></span></div>{user && <button className="icon-button" onClick={logout} aria-label="Sign out"><LogOut size={19} /></button>}</div>
      </header>
      <aside className="sidebar">
        <nav>{nav.map(([href, label, Icon]) => <Link key={label as string} href={href as string} className={pathname === href ? "active" : ""}><Icon size={19} />{label as string}</Link>)}{user?.role === "admin" && <Link href="/admin" className={pathname === "/admin" ? "active" : ""}><Settings size={19} />Admin Studio</Link>}</nav>
        <div className="sidebar-group"><p>EXPLORE</p>{["Programming", "System Design", "Databases", "DevOps", "AI/ML", "Interview Prep"].map((item) => <Link key={item} href={`/catalog?q=${encodeURIComponent(item)}`}><Bookmark size={17} />{item}</Link>)}</div>
        <div className="premium-card"><span>👑</span><h3>Creator Library</h3><p>Publish practical handbooks and build a learning community.</p><Link href="/catalog">Explore now</Link></div>
      </aside>
      <main className="main-content">{children}</main>
    </div>
  );
}
