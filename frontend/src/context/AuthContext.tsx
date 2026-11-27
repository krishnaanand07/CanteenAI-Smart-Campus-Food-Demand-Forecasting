import React, { createContext, useCallback, useContext, useEffect, useState } from 'react';
import {
  clearStoredToken,
  getStoredToken,
  registerUnauthorizedHandler,
  setStoredToken,
  warmUpBackend,
  type ApiResponse,
} from '@/services/api';
import {
  authService,
  type AuthSession,
  type AuthUser,
  type LoginCredentials,
  type SignupData,
} from '@/services/authService';

interface AuthContextValue {
  user: AuthUser | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  authNotice: string | null;
  clearAuthNotice: () => void;
  login: (credentials: LoginCredentials) => Promise<ApiResponse<AuthSession>>;
  signup: (data: SignupData) => Promise<ApiResponse<AuthSession>>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

function isJwtExpired(token: string): boolean {
  try {
    const parts = token.split('.');
    if (parts.length !== 3) return true;
    const payload = JSON.parse(atob(parts[1].replace(/-/g, '+').replace(/_/g, '/')));
    if (typeof payload.exp !== 'number') return false;
    return Date.now() >= payload.exp * 1000;
  } catch {
    return true;
  }
}

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [authNotice, setAuthNotice] = useState<string | null>(null);

  const handleSessionExpired = useCallback(() => {
    clearStoredToken();
    setToken(null);
    setUser(null);
    setAuthNotice('Your session expired or is unauthorized. Please sign in again.');
  }, []);

  useEffect(() => {
    registerUnauthorizedHandler(handleSessionExpired);
    return () => registerUnauthorizedHandler(null);
  }, [handleSessionExpired]);

  useEffect(() => {
    let active = true;

    async function verifyStoredSession() {
      const stored = getStoredToken();
      if (!stored) {
        void warmUpBackend();
        if (active) setIsLoading(false);
        return;
      }

      if (isJwtExpired(stored)) {
        clearStoredToken();
        void warmUpBackend();
        if (active) {
          setAuthNotice('Your previous session expired. Please sign in again.');
          setIsLoading(false);
        }
        return;
      }

      const res = await authService.fetchCurrentUser(stored);
      if (!active) return;

      if (res.success && res.data) {
        setToken(stored);
        setUser(res.data);
      } else if (res.statusCode === 401) {
        clearStoredToken();
        setAuthNotice('Your session is no longer valid. Please sign in again.');
      } else {
        // Backend unreachable even after cold-start window: clear token and inform user
        clearStoredToken();
        setAuthNotice('Unable to reach the backend server while verifying your session. Please sign in again.');
      }
      setIsLoading(false);
    }

    verifyStoredSession();
    return () => {
      active = false;
    };
  }, []);

  const login = useCallback(async (credentials: LoginCredentials): Promise<ApiResponse<AuthSession>> => {
    const res = await authService.login(credentials);
    if (res.success && res.data) {
      setStoredToken(res.data.token);
      setToken(res.data.token);
      setUser(res.data.user);
      setAuthNotice(null);
    }
    return res;
  }, []);

  const signup = useCallback(async (data: SignupData): Promise<ApiResponse<AuthSession>> => {
    const res = await authService.signup(data);
    if (res.success && res.data) {
      setStoredToken(res.data.token);
      setToken(res.data.token);
      setUser(res.data.user);
      setAuthNotice(null);
    }
    return res;
  }, []);

  const logout = useCallback(async () => {
    const activeToken = token;
    clearStoredToken();
    setToken(null);
    setUser(null);
    setAuthNotice(null);
    await authService.logout(activeToken);
  }, [token]);

  const clearAuthNotice = useCallback(() => setAuthNotice(null), []);

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        isAuthenticated: Boolean(token && user),
        isLoading,
        authNotice,
        clearAuthNotice,
        login,
        signup,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error('useAuth must be used within an AuthProvider.');
  }
  return ctx;
}
