"use client";

import { createContext, useContext, useEffect, useMemo, useState } from "react";
import type { TokenPair } from "@/lib/api";
import type { User } from "@/lib/types";

type AuthContextValue = {
  user: User | null;
  token: string | null;
  ready: boolean;
  saveSession: (session: TokenPair) => void;
  logout: () => void;
};

const AuthContext = createContext<AuthContextValue | undefined>(undefined);
const STORAGE_KEY = "handbookhub.session";

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const session = JSON.parse(raw) as TokenPair;
        setUser(session.user);
        setToken(session.access_token);
      }
    } finally {
      setReady(true);
    }
  }, []);

  const value = useMemo<AuthContextValue>(() => ({
    user,
    token,
    ready,
    saveSession: (session) => {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(session));
      setUser(session.user);
      setToken(session.access_token);
    },
    logout: () => {
      localStorage.removeItem(STORAGE_KEY);
      setUser(null);
      setToken(null);
      window.location.href = "/login";
    },
  }), [user, token, ready]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used within AuthProvider");
  return context;
}
