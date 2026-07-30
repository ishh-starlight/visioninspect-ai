"use client";

import { useCallback, useEffect, useState } from "react";
import InspectionCard from "@/components/InspectionCard";
import Navbar from "@/components/Navbar";
import UploadModal from "@/components/UploadModal";
import { useAuth } from "@/components/useAuth";
import { InspectionDetail, InspectionSummary, Product, api } from "@/lib/api";

export default function DashboardPage() {
  const { user, loading, token } = useAuth();
  const [inspections, setInspections] = useState<InspectionSummary[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [statusFilter, setStatusFilter] = useState("");
  const [showUpload, setShowUpload] = useState(false);
  const [selected, setSelected] = useState<InspectionDetail | null>(null);
  const [fetching, setFetching] = useState(true);

  const loadData = useCallback(async () => {
    if (!token) return;
    setFetching(true);
    try {
      const [insp, prods] = await Promise.all([
        api.listInspections(token, statusFilter ? { status: statusFilter } : undefined),
        api.listProducts(token),
      ]);
      setInspections(insp);
      setProducts(prods);
    } finally {
      setFetching(false);
    }
  }, [token, statusFilter]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  async function handleUpload(productId: number, files: File[]) {
    if (!token) return;
    if (files.length === 1) {
      await api.uploadInspection(token, productId, files[0]);
    } else {
      await api.uploadBatch(token, productId, files);
    }
    await loadData();
  }

  async function openDetail(id: number) {
    if (!token) return;
    const detail = await api.getInspection(token, id);
    setSelected(detail);
  }

  if (loading || !user) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <p className="text-slate-500">Loading…</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar user={user} />
      <main className="mx-auto max-w-7xl px-4 py-8 sm:px-6">
        <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">My Inspections</h1>
            <p className="text-sm text-slate-500">Upload and track product quality inspections</p>
          </div>
          <button onClick={() => setShowUpload(true)} className="btn-primary">
            + Upload Images
          </button>
        </div>

        <div className="mb-6 flex gap-2">
          {["", "pending", "passed", "failed"].map((s) => (
            <button
              key={s || "all"}
              onClick={() => setStatusFilter(s)}
              className={`rounded-full px-4 py-1.5 text-sm font-medium transition ${
                statusFilter === s
                  ? "bg-brand-600 text-white"
                  : "bg-white text-slate-600 ring-1 ring-slate-200 hover:bg-slate-50"
              }`}
            >
              {s ? s.charAt(0).toUpperCase() + s.slice(1) : "All"}
            </button>
          ))}
        </div>

        {fetching ? (
          <p className="text-slate-500">Loading inspections…</p>
        ) : inspections.length === 0 ? (
          <div className="card py-12 text-center">
            <p className="text-slate-500">No inspections yet. Upload your first image to get started.</p>
          </div>
        ) : (
          <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {inspections.map((insp) => (
              <InspectionCard key={insp.id} inspection={insp} onClick={() => openDetail(insp.id)} />
            ))}
          </div>
        )}
      </main>

      {showUpload && products.length > 0 && (
        <UploadModal
          products={products}
          onClose={() => setShowUpload(false)}
          onUpload={handleUpload}
        />
      )}

      {selected && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <div className="card max-h-[90vh] w-full max-w-2xl overflow-y-auto">
            <div className="mb-4 flex items-center justify-between">
              <h2 className="text-lg font-semibold">Inspection #{selected.id}</h2>
              <button onClick={() => setSelected(null)} className="text-slate-400 hover:text-slate-600">
                ✕
              </button>
            </div>
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src={selected.image_url}
              alt="Inspection detail"
              className="mb-4 w-full rounded-lg"
            />
            <dl className="grid grid-cols-2 gap-3 text-sm">
              <div>
                <dt className="text-slate-500">Product</dt>
                <dd className="font-medium">{selected.product.name}</dd>
              </div>
              <div>
                <dt className="text-slate-500">Status</dt>
                <dd className="font-medium capitalize">{selected.status}</dd>
              </div>
              <div>
                <dt className="text-slate-500">Uploaded by</dt>
                <dd className="font-medium">{selected.uploaded_by.name}</dd>
              </div>
              <div>
                <dt className="text-slate-500">Date</dt>
                <dd className="font-medium">{new Date(selected.created_at).toLocaleString()}</dd>
              </div>
            </dl>
            {selected.defects.length > 0 && (
              <div className="mt-4">
                <h3 className="mb-2 font-medium">Defects</h3>
                <ul className="space-y-1 text-sm text-slate-600">
                  {selected.defects.map((d) => (
                    <li key={d.id}>
                      {d.defect_type} (confidence: {d.confidence_score ?? "N/A"})
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
