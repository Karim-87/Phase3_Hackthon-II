import { useState, useEffect, useCallback } from 'react';

const TOKEN_KEY = 'auth_token';
const USER_ID_KEY = 'user_id';

export function getAuthToken(): string {
  if (typeof window === 'undefined') return '';
  return localStorage.getItem(TOKEN_KEY) || '';
}

export function getUserId(): string {
  if (typeof window === 'undefined') return '';
  return localStorage.getItem(USER_ID_KEY) || '';
}

export function setAuthCredentials(token: string, userId: string): void {
  localStorage.setItem(TOKEN_KEY, token);
  localStorage.setItem(USER_ID_KEY, userId);
}

export function clearAuthCredentials(): void {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(USER_ID_KEY);
}

export function isAuthenticated(): boolean {
  return !!getAuthToken() && !!getUserId();
}

export function useAuth() {
  const [authenticated, setAuthenticated] = useState(false);
  const [userId, setUserId] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setAuthenticated(isAuthenticated());
    setUserId(getUserId());
    setLoading(false);
  }, []);

  const login = useCallback((token: string, uid: string) => {
    setAuthCredentials(token, uid);
    setAuthenticated(true);
    setUserId(uid);
  }, []);

  const logout = useCallback(() => {
    clearAuthCredentials();
    setAuthenticated(false);
    setUserId('');
  }, []);

  return { authenticated, userId, login, logout, loading };
}
