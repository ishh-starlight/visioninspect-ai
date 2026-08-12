"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import InspectionCard from "@/components/InspectionCard";
import Navbar from "@/components/Navbar";
import { useAuth } from "@/components/useAuth";
import { InspectionSummary, User, api } from "@/lib/api";
import { isSupervisor } from "@/lib/auth";

export default function TeamOverviewPage() {
  const { user, loading, token } = useAuth();
  const router = useRouter();
  const [inspections, setInspections] = useState<InspectionSummary[]>([]);
  const [users, setUsers] = useState<User[]>([]);
  const [statusFilter, setStatusFilter] = useState("");

  const loadData = useCallback(async () => {
    if (!token) return;
    const [insp, usr] = await Promise.all([
      api.listInspections(token, statusFilter ? { status: statusFilter } : undefined),
      api.listUsers(token),
    ]);
    setInspections(insp);
    setUsers(usr);
  }, [token, statusFilter]);

  useEffect(() => {
    if (user && !isSupervisor(user.role)) {
      router.replace("/dashboard");
      return;
    }
    loadData();
  }, [user, router, loadData]);

  if (loading || !user) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <p className="text-slate-500">Loading…</p>
      </div>
    );
  }

  const stats = {
    total: inspections.length,
    pending: inspections.filter((i) => i.status === "pending").length,
    passed: inspections.filter((i) => i.status === "passed").length,
    needsReview: inspections.filter((i) => i.status === "needs_review").length,
    failed: inspections.filter((i) => i.status === "failed").length,
  };

  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar user={user} />
      <main className="mx-auto max-w-7xl px-4 py-8 sm:px-6">
        <div className="mb-6">
          <h1 className="text-2xl font-bold text-slate-900">Team Overview</h1>
          <p className="text-sm text-slate-500">All inspections across the factory floor</p>
        </div>

        <div className="mb-6 grid gap-4 sm:grid-cols-5">
          {[
            { label: "Total", value: stats.total, color: "text-slate-900" },
            { label: "Pending", value: stats.pending, color: "text-slate-600" },
            { label: "Passed", value: stats.passed, color: "text-emerald-600" },
            { label: "Needs Review", value: stats.needsReview, color: "text-amber-600" },
            { label: "Failed", value: stats.failed, color: "text-red-600" },
          ].map((s) => (
            <div key={s.label} className="card text-center">
              <p className={`text-3xl font-bold ${s.color}`}>{s.value}</p>
              <p className="text-sm text-slate-500">{s.label}</p>
            </div>
          ))}
        </div>

        <div className="mb-6 card">
          <h2 className="mb-3 font-semibold">Team Members ({users.length})</h2>
          <div className="flex flex-wrap gap-2">
            {users.map((u) => (
              <span
                key={u.id}
                className="rounded-full bg-slate-100 px-3 py-1 text-sm text-slate-700 capitalize"
              >
                {u.name} · {u.role.replace("_", " ")}
              </span>
            ))}
          </div>
        </div>

        <div className="mb-4 flex flex-wrap gap-2">
          {[
            { id: "", label: "All" },
            { id: "pending", label: "Pending" },
            { id: "passed", label: "Passed" },
            { id: "needs_review", label: "Needs Review" },
            { id: "failed", label: "Failed" },
          ].map((s) => (
            <button
              key={s.id || "all"}
              onClick={() => setStatusFilter(s.id)}
              className={`rounded-full px-4 py-1.5 text-sm font-medium transition ${
                statusFilter === s.id
                  ? "bg-brand-600 text-white"
                  : "bg-white text-slate-600 ring-1 ring-slate-200 hover:bg-slate-50"
              }`}
            >
              {s.label}
            </button>
          ))}
        </div>

        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {inspections.map((insp) => (
            <InspectionCard key={insp.id} inspection={insp} />
          ))}
        </div>
      </main>
    </div>
  );
}
