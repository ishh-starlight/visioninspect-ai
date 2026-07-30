/**
 * Client-side auth token storage and helpers.
 */

const TOKEN_KEY = "vi_access_token";
const REFRESH_KEY = "vi_refresh_token";

export function saveTokens(access: string, refresh: string): void {
  if (typeof window === "undefined") return;
  localStorage.setItem(TOKEN_KEY, access);
  localStorage.setItem(REFRESH_KEY, refresh);
}

export function getAccessToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(TOKEN_KEY);
}

export function clearTokens(): void {
  if (typeof window === "undefined") return;
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(REFRESH_KEY);
}

export function isSupervisor(role: string): boolean {
  return role === "factory_supervisor" || role === "admin";
}
