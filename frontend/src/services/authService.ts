/**
 * Authentication Service connected to FastAPI /api/v1/auth endpoints.
 * Maps backend snake_case fields cleanly and never fabricates sessions.
 */

import { apiFetch, type ApiResponse } from './api';

export interface LoginCredentials {
  email: string;
  password: string;
  rememberMe?: boolean;
}

export interface SignupData {
  fullName: string;
  email: string;
  password: string;
}

export interface AuthUser {
  id: string;
  email: string;
  fullName: string;
  role: string;
}

export interface AuthSession {
  token: string;
  user: AuthUser;
}

function mapUser(raw: any): AuthUser {
  return {
    id: String(raw.id),
    email: String(raw.email),
    fullName: String(raw.full_name ?? raw.fullName ?? raw.email),
    role: String(raw.role ?? 'canteen_admin'),
  };
}

class AuthService {
  async login(credentials: LoginCredentials): Promise<ApiResponse<AuthSession>> {
    try {
      const response = await apiFetch('/auth/login', {
        method: 'POST',
        skipAuth: true,
        body: JSON.stringify({
          email: credentials.email.trim(),
          password: credentials.password,
        }),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        return {
          success: false,
          statusCode: response.status,
          message: errorData.detail || `Authentication failed (HTTP ${response.status}).`,
        };
      }

      const data = await response.json();
      return {
        success: true,
        data: {
          token: data.token,
          user: mapUser(data.user),
        },
      };
    } catch {
      return {
        success: false,
        statusCode: 503,
        message: 'Unable to reach backend authentication service. The server may still be waking up—please try again in a few seconds.',
      };
    }
  }

  async signup(data: SignupData): Promise<ApiResponse<AuthSession>> {
    try {
      const response = await apiFetch('/auth/register', {
        method: 'POST',
        skipAuth: true,
        body: JSON.stringify({
          full_name: data.fullName.trim(),
          email: data.email.trim(),
          password: data.password,
        }),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        const detail = Array.isArray(errorData.detail)
          ? errorData.detail.map((d: any) => d.msg).join('; ')
          : errorData.detail;
        return {
          success: false,
          statusCode: response.status,
          message: detail || `Registration failed (HTTP ${response.status}).`,
        };
      }

      const responseData = await response.json();
      return {
        success: true,
        data: {
          token: responseData.token,
          user: mapUser(responseData.user),
        },
      };
    } catch {
      return {
        success: false,
        statusCode: 503,
        message: 'Unable to reach backend registration service. The server may still be waking up—please try again in a few seconds.',
      };
    }
  }

  async fetchCurrentUser(token: string): Promise<ApiResponse<AuthUser>> {
    try {
      const response = await apiFetch('/auth/me', {
        method: 'GET',
        skipAuth: true,
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      if (!response.ok) {
        return {
          success: false,
          statusCode: response.status,
          message: response.status === 401 ? 'Session invalid or expired.' : `Backend returned HTTP ${response.status}.`,
        };
      }

      const data = await response.json();
      return {
        success: true,
        data: mapUser(data),
      };
    } catch {
      return {
        success: false,
        statusCode: 503,
        message: 'Backend unavailable while validating session.',
      };
    }
  }

  async logout(token?: string | null): Promise<void> {
    if (!token) return;
    try {
      await apiFetch('/auth/logout', {
        method: 'POST',
        skipAuth: true,
        timeoutMs: 5000,
        retries: 0,
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });
    } catch {
      // Ignore network errors on stateless logout
    }
  }
}

export const authService = new AuthService();
