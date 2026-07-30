import { InspectionSummary } from "@/lib/api";

const statusStyles: Record<string, string> = {
  pending: "bg-amber-100 text-amber-800 border-amber-200",
  passed: "bg-emerald-100 text-emerald-800 border-emerald-200",
  failed: "bg-red-100 text-red-800 border-red-200",
};

interface InspectionCardProps {
  inspection: InspectionSummary;
  onClick?: () => void;
}

export default function InspectionCard({ inspection, onClick }: InspectionCardProps) {
  return (
    <article
      className="card cursor-pointer overflow-hidden transition hover:shadow-md"
      onClick={onClick}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => e.key === "Enter" && onClick?.()}
    >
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
            className={`shrink-0 rounded-full border px-2.5 py-0.5 text-xs font-medium capitalize ${statusStyles[inspection.status]}`}
          >
            {inspection.status}
          </span>
        </div>
        <p className="text-sm text-slate-500">Uploaded by {inspection.uploaded_by_name}</p>
        <p className="text-xs text-slate-400">
          {new Date(inspection.created_at).toLocaleString()}
        </p>
      </div>
    </article>
  );
}
