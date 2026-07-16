"use client";

import Link from "next/link";
import { BookOpen, LockKeyhole, Mail, UserRound } from "lucide-react";
import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { authApi } from "@/lib/api";
import { useAuth } from "@/components/AuthProvider";

export default function RegisterPage() {
  const [form, setForm] = useState({ full_name: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const { saveSession } = useAuth();
  const router = useRouter();
  async function submit(event: FormEvent) { event.preventDefault(); setBusy(true); setError(""); try { const session = await authApi.register(form.email, form.full_name, form.password); saveSession(session); router.push("/"); } catch (e) { setError(e instanceof Error ? e.message : "Unable to register"); } finally { setBusy(false); } }
  return <main className="auth-page"><section className="auth-panel"><div className="auth-brand"><span><BookOpen /></span><strong>HandbookHub</strong></div><span className="eyebrow">CREATE ACCOUNT</span><h1>Build your personal handbook library.</h1><form onSubmit={submit}><label><span>Full name</span><div><UserRound size={18} /><input value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} required /></div></label><label><span>Email address</span><div><Mail size={18} /><input type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} required /></div></label><label><span>Password</span><div><LockKeyhole size={18} /><input type="password" minLength={8} value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} required /></div></label>{error && <div className="alert">{error}</div>}<button className="primary-button full" disabled={busy}>{busy ? "Creating account..." : "Create account"}</button></form><p className="auth-switch">Already have an account? <Link href="/login">Sign in</Link></p></section><section className="auth-visual"><div><span className="big-book">⭐</span><h2>Read deeply. Save progress. Share your rating.</h2><p>One learning workspace for every handbook.</p></div></section></main>;
}
