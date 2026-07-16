"use client";

import Link from "next/link";
import { BookOpen, LockKeyhole, Mail } from "lucide-react";
import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { authApi } from "@/lib/api";
import { useAuth } from "@/components/AuthProvider";

export default function LoginPage() {
  const [email, setEmail] = useState("reader@handbookhub.local");
  const [password, setPassword] = useState("Reader@12345");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const { saveSession } = useAuth();
  const router = useRouter();
  async function submit(event: FormEvent) { event.preventDefault(); setBusy(true); setError(""); try { const session = await authApi.login(email, password); saveSession(session); router.push("/"); } catch (e) { setError(e instanceof Error ? e.message : "Unable to sign in"); } finally { setBusy(false); } }
  return <main className="auth-page"><section className="auth-panel"><div className="auth-brand"><span><BookOpen /></span><strong>HandbookHub</strong></div><span className="eyebrow">WELCOME BACK</span><h1>Continue your learning journey.</h1><p>Access your books, reading progress, bookmarks, notes, favorites, and ratings from one workspace.</p><form onSubmit={submit}><label><span>Email address</span><div><Mail size={18} /><input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required /></div></label><label><span>Password</span><div><LockKeyhole size={18} /><input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required /></div></label>{error && <div className="alert">{error}</div>}<button className="primary-button full" disabled={busy}>{busy ? "Signing in..." : "Sign in"}</button></form><p className="auth-switch">New reader? <Link href="/register">Create an account</Link></p></section><section className="auth-visual"><div><span className="big-book">📚</span><h2>Your knowledge deserves a beautiful home.</h2><p>Publish. Read. Remember. Rate.</p></div></section></main>;
}
