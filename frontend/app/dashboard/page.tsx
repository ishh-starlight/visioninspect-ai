"use client";

import { useCallback, useEffect, useState } from "react";
import BoundingBoxOverlay, { formatTitle, getConfidenceStyle } from "@/components/BoundingBoxOverlay";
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
  const [predicting, setPredicting] = useState(false);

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

  async function handleRunPredict(id: number) {
    if (!token) return;
    setPredicting(true);
    try {
      const updated = await api.runPrediction(token, id);
      setSelected(updated);
      await loadData();
    } finally {
      setPredicting(false);
    }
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

        <div className="mb-6 flex flex-wrap gap-2">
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

        {fetching ? (
          <p className="text-slate-500">Loading inspections…</p>
        ) : inspections.length === 0 ? (
          <div className="card py-12 text-center">
            <p className="text-slate-500">No inspections yet. Upload your first image to get started.</p>
          </div>
        ) : (
          <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {inspections.map((insp) => (
              <InspectionCard
                key={insp.id}
                inspection={insp}
                onClick={() => openDetail(insp.id)}
                onRunPredict={() => handleRunPredict(insp.id)}
              />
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
          <div className="card max-h-[92vh] w-full max-w-3xl overflow-y-auto">
            <div className="mb-4 flex items-center justify-between border-b pb-3">
              <div>
                <h2 className="text-lg font-bold text-slate-900">Inspection #{selected.id}</h2>
                <p className="text-xs text-slate-500">{selected.product.name}</p>
              </div>
              <div className="flex items-center gap-2">
                <button
                  onClick={() => handleRunPredict(selected.id)}
                  disabled={predicting}
                  className="rounded-md bg-brand-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-brand-700 disabled:opacity-50 transition"
                >
                  {predicting ? "Analyzing..." : "⚡ Run AI Detection"}
                </button>
                <button onClick={() => setSelected(null)} className="text-slate-400 hover:text-slate-600 text-lg px-1">
                  ✕
                </button>
              </div>
            </div>

            <div className="mb-6">
              <BoundingBoxOverlay imageUrl={selected.image_url} defects={selected.defects} />
            </div>

            <dl className="mb-6 grid grid-cols-2 gap-4 text-sm sm:grid-cols-4 bg-slate-50 p-4 rounded-lg">
              <div>
                <dt className="text-xs text-slate-500">Product</dt>
                <dd className="font-semibold text-slate-900">{selected.product.name}</dd>
              </div>
              <div>
                <dt className="text-xs text-slate-500">Status</dt>
                <dd className="font-semibold capitalize text-slate-900">{selected.status.replace("_", " ")}</dd>
              </div>
              <div>
                <dt className="text-xs text-slate-500">Uploaded by</dt>
                <dd className="font-semibold text-slate-900">{selected.uploaded_by.name}</dd>
              </div>
              <div>
                <dt className="text-xs text-slate-500">Date</dt>
                <dd className="font-semibold text-slate-900">{new Date(selected.created_at).toLocaleString()}</dd>
              </div>
            </dl>

            <div className="mt-4">
              <h3 className="mb-3 font-bold text-slate-900">Detected Defect Metadata ({selected.defects.length})</h3>
              {selected.defects.length === 0 ? (
                <p className="text-sm text-slate-500 italic">No defects detected by YOLO model.</p>
              ) : (
                <div className="space-y-2">
                  {selected.defects.map((d) => {
                    const style = getConfidenceStyle(d.confidence_score);
                    const confPct = d.confidence_score ? Math.round(d.confidence_score * 100) : 0;
                    return (
                      <div
                        key={d.id}
                        className="flex flex-wrap items-center justify-between gap-2 rounded-md border p-3 text-sm bg-white shadow-sm"
                      >
                        <div>
                          <span className="font-semibold text-slate-900">
                            Category: {formatTitle(d.product_category) || "Product"} · Defect: {formatTitle(d.defect_type)}
                          </span>
                          {d.raw_class_name && (
                            <span className="ml-2 text-xs text-slate-400">({d.raw_class_name})</span>
                          )}
                        </div>
                        <div className="flex items-center gap-2">
                          <span
                            className={`rounded-full px-2.5 py-0.5 text-xs font-bold text-white`}
                            style={{ backgroundColor: style.borderColor }}
                          >
                            Confidence: {confPct}% ({style.label})
                          </span>
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
