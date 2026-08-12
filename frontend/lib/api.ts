/**
 * Typed API client for VisionInspect backend.
 */

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface User {
  id: number;
  name: string;
  email: string;
  role: string;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface Product {
  id: number;
  name: string;
  product_code: string;
  category: string;
}

export interface InspectionSummary {
  id: number;
  product_id: number;
  product_name: string;
  image_url: string;
  status: "pending" | "passed" | "failed" | "needs_review";
  uploaded_by_user_id: number;
  uploaded_by_name: string;
  created_at: string;
  defect_count?: number;
  defect_summary?: string | null;
}

export interface Defect {
  id: number;
  defect_type: string;
  product_category?: string | null;
  raw_class_name?: string | null;
  bbox_x_min?: number | null;
  bbox_y_min?: number | null;
  bbox_x_max?: number | null;
  bbox_y_max?: number | null;
  severity_score?: number | null;
  confidence_score?: number | null;
}

export interface InspectionDetail {
  id: number;
  product: Product;
  image_url: string;
  status: string;
  uploaded_by: User;
  defects: Defect[];
  created_at: string;
}

class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function request<T>(
  path: string,
  options: RequestInit = {},
  token?: string | null,
): Promise<T> {
  const headers: Record<string, string> = {
    ...(options.headers as Record<string, string>),
  };

  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  if (!(options.body instanceof FormData)) {
    headers["Content-Type"] = headers["Content-Type"] || "application/json";
  }

  const res = await fetch(`${API_URL}${path}`, { ...options, headers });

  if (!res.ok) {
    let message = "Request failed";
    try {
      const data = await res.json();
      message = data.detail || JSON.stringify(data);
    } catch {
      message = res.statusText;
    }
    throw new ApiError(res.status, message);
  }

  if (res.status === 204) return {} as T;
  return res.json();
}

export const api = {
  signup: (body: { name: string; email: string; password: string; role: string }) =>
    request<User>("/auth/signup", { method: "POST", body: JSON.stringify(body) }),

  login: (body: { email: string; password: string }) =>
    request<TokenResponse>("/auth/login", { method: "POST", body: JSON.stringify(body) }),

  me: (token: string) => request<User>("/auth/me", {}, token),

  listProducts: (token: string) => request<Product[]>("/products", {}, token),

  listInspections: (
    token: string,
    params?: { status?: string; product_id?: number; user_id?: number },
  ) => {
    const search = new URLSearchParams();
    if (params?.status) search.set("status", params.status);
    if (params?.product_id) search.set("product_id", String(params.product_id));
    if (params?.user_id) search.set("user_id", String(params.user_id));
    const qs = search.toString();
    return request<InspectionSummary[]>(`/inspections${qs ? `?${qs}` : ""}`, {}, token);
  },

  getInspection: (token: string, id: number) =>
    request<InspectionDetail>(`/inspections/${id}`, {}, token),

  runPrediction: (token: string, id: number) =>
    request<InspectionDetail>(`/inspections/${id}/predict`, { method: "POST" }, token),

  uploadInspection: (token: string, productId: number, file: File) => {
    const form = new FormData();
    form.append("product_id", String(productId));
    form.append("file", file);
    return request<InspectionSummary>("/inspections/upload", { method: "POST", body: form }, token);
  },

  uploadBatch: (token: string, productId: number, files: File[]) => {
    const form = new FormData();
    form.append("product_id", String(productId));
    files.forEach((f) => form.append("files", f));
    return request<InspectionSummary[]>("/inspections/upload-batch", { method: "POST", body: form }, token);
  },

  listUsers: (token: string) => request<User[]>("/admin/users", {}, token),
};

export { ApiError };
