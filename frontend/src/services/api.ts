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
const DEFAULT_TIMEOUT_MS = 60000; // Covers Render free-tier cold starts (~30-50s)
const TRANSIENT_STATUS_CODES = new Set([502, 503, 504]);
const WARMUP_COOLDOWN_MS = 60000;

let lastWarmupStartedAt = 0;
let warmupPromise: Promise<void> | null = null;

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

function delay(ms: number): Promise<void> {
  return new Promise((resolve) => window.setTimeout(resolve, ms));
}

/**
 * Proactively pings the backend /health endpoint to wake a sleeping free-tier instance.
 * Deduplicated so multiple mounts or callers within 60s share one wake-up call.
 */
export function warmUpBackend(): Promise<void> {
  if (!API_BASE_URL || typeof window === 'undefined') {
    return Promise.resolve();
  }

  const now = Date.now();
  if (warmupPromise) {
    return warmupPromise;
  }
  if (now - lastWarmupStartedAt < WARMUP_COOLDOWN_MS) {
    return Promise.resolve();
  }

  lastWarmupStartedAt = now;
  const controller = new AbortController();
  const timeoutId = window.setTimeout(() => controller.abort(), DEFAULT_TIMEOUT_MS);

  warmupPromise = fetch(`${API_BASE_URL}/health`, {
    method: 'GET',
    cache: 'no-store',
    signal: controller.signal,
  })
    .then(() => undefined)
    .catch(() => {
      // Allow immediate re-attempt on next trigger if warm-up failed
      lastWarmupStartedAt = 0;
    })
    .finally(() => {
      window.clearTimeout(timeoutId);
      warmupPromise = null;
    });

  return warmupPromise;
}

export async function apiFetch(
  path: string,
  options: RequestInit & { timeoutMs?: number; skipAuth?: boolean; retries?: number } = {}
): Promise<Response> {
  const {
    timeoutMs = DEFAULT_TIMEOUT_MS,
    skipAuth = false,
    retries = 2,
    headers,
    signal: callerSignal,
    ...rest
  } = options;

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

  const deadline = Date.now() + timeoutMs;
  let lastError: unknown;

  for (let attempt = 0; attempt <= retries; attempt++) {
    const remainingMs = deadline - Date.now();
    if (remainingMs <= 0) {
      break;
    }

    const controller = new AbortController();
    const onCallerAbort = () => controller.abort();
    if (callerSignal) {
      if (callerSignal.aborted) {
        controller.abort();
      } else {
        callerSignal.addEventListener('abort', onCallerAbort, { once: true });
      }
    }

    const timeoutId = window.setTimeout(() => controller.abort(), remainingMs);

    try {
      const response = await fetch(`${API_BASE_URL}${path}`, {
        ...rest,
        headers: mergedHeaders,
        signal: controller.signal,
      });

      if (response.status === 401 && !skipAuth && onUnauthorized) {
        onUnauthorized();
      }

      // Retry transient proxy errors while backend is booting up
      if (TRANSIENT_STATUS_CODES.has(response.status) && attempt < retries && Date.now() + 2000 < deadline) {
        await delay(2000);
        continue;
      }

      return response;
    } catch (err) {
      lastError = err;
      const isAbort = err instanceof DOMException && err.name === 'AbortError';
      if (isAbort || callerSignal?.aborted || attempt >= retries || Date.now() + 2000 >= deadline) {
        throw err;
      }
      // Retry network/connection-reset errors while Render spins up the container
      await delay(2000);
    } finally {
      window.clearTimeout(timeoutId);
      if (callerSignal) {
        callerSignal.removeEventListener('abort', onCallerAbort);
      }
    }
  }

  throw lastError ?? new DOMException('Request timed out', 'AbortError');
}
