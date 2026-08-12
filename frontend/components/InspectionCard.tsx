import { InspectionSummary } from "@/lib/api";

const statusStyles: Record<string, string> = {
  pending: "bg-slate-100 text-slate-700 border-slate-200",
  passed: "bg-emerald-100 text-emerald-800 border-emerald-200",
  failed: "bg-red-100 text-red-800 border-red-200",
  needs_review: "bg-amber-100 text-amber-900 border-amber-300 font-semibold",
};

interface InspectionCardProps {
  inspection: InspectionSummary;
  onClick?: () => void;
  onRunPredict?: (e: React.MouseEvent) => void;
}

export default function InspectionCard({ inspection, onClick, onRunPredict }: InspectionCardProps) {
  const displayStatus = inspection.status.replace("_", " ");

  return (
    <article
      className="card cursor-pointer overflow-hidden transition hover:shadow-md flex flex-col justify-between"
      onClick={onClick}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => e.key === "Enter" && onClick?.()}
    >
      <div>
        <div className="relative mb-4 aspect-video overflow-hidden rounded-lg bg-slate-100">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            src={inspection.image_url}
            alt={`Inspection ${inspection.id}`}
            className="h-full w-full object-cover"
          />
        </div>
        <div className="space-y-2">
          <div className="flex items-start justify-between gap-2">
            <h3 className="font-semibold text-slate-900">{inspection.product_name}</h3>
            <span
              className={`shrink-0 rounded-full border px-2.5 py-0.5 text-xs font-medium capitalize ${statusStyles[inspection.status] || "bg-slate-100 text-slate-700"}`}
            >
              {displayStatus}
            </span>
          </div>
          <p className="text-sm text-slate-500">Uploaded by {inspection.uploaded_by_name}</p>
          {inspection.defect_summary && (
            <p className="text-xs font-semibold text-amber-900 bg-amber-50 rounded-md px-2.5 py-1 border border-amber-200">
              {inspection.defect_summary}
            </p>
          )}
          <p className="text-xs text-slate-400">
            {new Date(inspection.created_at).toLocaleString()}
          </p>
        </div>
      </div>

      {inspection.status === "pending" && onRunPredict && (
        <div className="mt-4 pt-3 border-t border-slate-100">
          <button
            onClick={(e) => {
              e.stopPropagation();
              onRunPredict(e);
            }}
            className="w-full rounded-md bg-brand-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-brand-700 transition"
          >
            ⚡ Run AI Detection
          </button>
        </div>
      )}
    </article>
  );
}
