/**
 * Centralized API client configuration, session token helpers, and HTTP utilities
 */

const isLocalHost =
  typeof window !== 'undefined' &&
  (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1');

export const API_BASE_URL: string =
  import.meta.env.VITE_API_BASE_URL ||
  (import.meta.env.DEV || isLocalHost ? 'http://localhost:8000/api/v1' : '');

if (!API_BASE_URL && import.meta.env.PROD) {
  console.error('VITE_API_BASE_URL is not configured for this production build.');
}

export const ALLOW_DEMO_FALLBACK =
  import.meta.env.VITE_ENABLE_MOCK_DATA === 'true';

const TOKEN_STORAGE_KEY = 'canteenai_auth_token';

export interface ApiResponse<T = unknown> {
  success: boolean;
  data?: T;
  message?: string;
  statusCode?: number;
}

type UnauthorizedCallback = () => void;
let onUnauthorized: UnauthorizedCallback | null = null;

export function registerUnauthorizedHandler(cb: UnauthorizedCallback | null): void {
  onUnauthorized = cb;
}

export function getStoredToken(): string | null {
  try {
    return window.sessionStorage.getItem(TOKEN_STORAGE_KEY);
  } catch {
    return null;
  }
}

export function setStoredToken(token: string): void {
  try {
    window.sessionStorage.setItem(TOKEN_STORAGE_KEY, token);
  } catch {
    // Ignore storage unavailability in restricted contexts
  }
}

export function clearStoredToken(): void {
  try {
    window.sessionStorage.removeItem(TOKEN_STORAGE_KEY);
  } catch {
    // Ignore storage unavailability
  }
}

export async function apiFetch(
  path: string,
  options: RequestInit & { timeoutMs?: number; skipAuth?: boolean } = {}
): Promise<Response> {
  const { timeoutMs = 5000, skipAuth = false, headers, ...rest } = options;
  const controller = new AbortController();
  const timeoutId = window.setTimeout(() => controller.abort(), timeoutMs);

  const mergedHeaders = new Headers(headers || {});
  if (!mergedHeaders.has('Content-Type') && !(rest.body instanceof FormData)) {
    mergedHeaders.set('Content-Type', 'application/json');
  }

  if (!skipAuth) {
    const token = getStoredToken();
    if (token && !mergedHeaders.has('Authorization')) {
      mergedHeaders.set('Authorization', `Bearer ${token}`);
    }
  }

  try {
    const response = await fetch(`${API_BASE_URL}${path}`, {
      ...rest,
      headers: mergedHeaders,
      signal: controller.signal,
    });

    if (response.status === 401 && !skipAuth && onUnauthorized) {
      onUnauthorized();
    }

    return response;
  } finally {
    window.clearTimeout(timeoutId);
  }
}
