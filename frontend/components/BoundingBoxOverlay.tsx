"use client";

import { useState } from "react";
import { Defect } from "@/lib/api";

interface BoundingBoxOverlayProps {
  imageUrl: string;
  defects: Defect[];
}

export function formatTitle(str?: string | null): string {
  if (!str) return "";
  return str
    .split("_")
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1).toLowerCase())
    .join(" ");
}

export function getConfidenceStyle(conf: number | null | undefined) {
  const score = conf ?? 0;
  if (score >= 0.8) {
    return {
      borderColor: "#10b981", // green / emerald
      bgColor: "rgba(16, 185, 129, 0.15)",
      badgeBg: "bg-emerald-600",
      textColor: "#ffffff",
      label: "High Conf",
    };
  }
  if (score >= 0.5) {
    return {
      borderColor: "#f59e0b", // yellow / amber
      bgColor: "rgba(245, 158, 11, 0.15)",
      badgeBg: "bg-amber-500",
      textColor: "#ffffff",
      label: "Med Conf",
    };
  }
  return {
    borderColor: "#ef4444", // red
    bgColor: "rgba(239, 68, 68, 0.15)",
    badgeBg: "bg-red-600",
    textColor: "#ffffff",
    label: "Low Conf",
  };
}

export default function BoundingBoxOverlay({ imageUrl, defects }: BoundingBoxOverlayProps) {
  const [naturalDim, setNaturalDim] = useState<{ width: number; height: number } | null>(null);

  const handleImageLoad = (e: React.SyntheticEvent<HTMLImageElement>) => {
    const img = e.currentTarget;
    if (img.naturalWidth && img.naturalHeight) {
      setNaturalDim({ width: img.naturalWidth, height: img.naturalHeight });
    }
  };

  return (
    <div className="relative inline-block w-full overflow-hidden rounded-lg bg-slate-900">
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img
        src={imageUrl}
        alt="Inspection defect analysis"
        onLoad={handleImageLoad}
        className="block w-full h-auto object-contain"
      />

      {naturalDim &&
        defects.map((defect) => {
          if (
            defect.bbox_x_min == null ||
            defect.bbox_y_min == null ||
            defect.bbox_x_max == null ||
            defect.bbox_y_max == null
          ) {
            return null;
          }

          const leftPct = (defect.bbox_x_min / naturalDim.width) * 100;
          const topPct = (defect.bbox_y_min / naturalDim.height) * 100;
          const widthPct = ((defect.bbox_x_max - defect.bbox_x_min) / naturalDim.width) * 100;
          const heightPct = ((defect.bbox_y_max - defect.bbox_y_min) / naturalDim.height) * 100;

          const style = getConfidenceStyle(defect.confidence_score);
          const confPercent = defect.confidence_score ? Math.round(defect.confidence_score * 100) : 0;
          const categoryFormatted = formatTitle(defect.product_category);
          const defectTypeFormatted = formatTitle(defect.defect_type);

          return (
            <div
              key={defect.id}
              className="absolute pointer-events-auto transition-all"
              style={{
                left: `${leftPct}%`,
                top: `${topPct}%`,
                width: `${widthPct}%`,
                height: `${heightPct}%`,
                border: `2px solid ${style.borderColor}`,
                backgroundColor: style.bgColor,
              }}
            >
              <div
                className="absolute -top-7 left-0 flex items-center gap-1.5 whitespace-nowrap rounded px-2 py-0.5 text-xs font-semibold shadow-md"
                style={{
                  backgroundColor: style.borderColor,
                  color: style.textColor,
                }}
              >
                <span>
                  {categoryFormatted ? `${categoryFormatted} · ` : ""}
                  {defectTypeFormatted} ({confPercent}%)
                </span>
              </div>
            </div>
          );
        })}
    </div>
  );
}
