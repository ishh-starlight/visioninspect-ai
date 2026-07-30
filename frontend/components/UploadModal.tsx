"use client";

import { useRef, useState } from "react";
import { Product } from "@/lib/api";

interface UploadModalProps {
  products: Product[];
  onClose: () => void;
  onUpload: (productId: number, files: File[]) => Promise<void>;
}

export default function UploadModal({ products, onClose, onUpload }: UploadModalProps) {
  const [productId, setProductId] = useState<number>(products[0]?.id ?? 0);
  const [files, setFiles] = useState<File[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const inputRef = useRef<HTMLInputElement>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!files.length) {
      setError("Select at least one image");
      return;
    }
    setLoading(true);
    setError("");
    try {
      await onUpload(productId, files);
      onClose();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
      <div className="card w-full max-w-md">
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-lg font-semibold">Upload Inspection Images</h2>
          <button onClick={onClose} className="text-slate-400 hover:text-slate-600">
            ✕
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="mb-1 block text-sm font-medium text-slate-700">Product</label>
            <select
              className="input-field"
              value={productId}
              onChange={(e) => setProductId(Number(e.target.value))}
            >
              {products.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name} ({p.product_code})
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="mb-1 block text-sm font-medium text-slate-700">
              Images (JPG, PNG, BMP, TIFF, WebP — max 10MB each)
            </label>
            <input
              ref={inputRef}
              type="file"
              accept=".jpg,.jpeg,.png,.bmp,.tiff,.webp"
              multiple
              className="input-field"
              onChange={(e) => setFiles(Array.from(e.target.files || []))}
            />
            {files.length > 0 && (
              <p className="mt-1 text-xs text-slate-500">{files.length} file(s) selected</p>
            )}
          </div>

          {error && <p className="text-sm text-red-600">{error}</p>}

          <div className="flex justify-end gap-2">
            <button type="button" onClick={onClose} className="btn-secondary">
              Cancel
            </button>
            <button type="submit" disabled={loading} className="btn-primary">
              {loading ? "Uploading…" : "Upload"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
