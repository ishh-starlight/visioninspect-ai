"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { User, api } from "@/lib/api";
import { getAccessToken } from "@/lib/auth";

export function useAuth() {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const router = useRouter();

  useEffect(() => {
    const token = getAccessToken();
    if (!token) {
      router.replace("/login");
      return;
    }
    api
      .me(token)
      .then(setUser)
      .catch(() => router.replace("/login"))
      .finally(() => setLoading(false));
  }, [router]);

  return { user, loading, token: getAccessToken() };
}
