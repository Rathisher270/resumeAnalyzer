import React, { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { authAPI } from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      const saved = localStorage.getItem('resumeiq_user');
      return saved ? JSON.parse(saved) : null;
    } catch {
      return null;
    }
  });
  const [token, setToken] = useState(() => localStorage.getItem('resumeiq_token'));
  const [loading, setLoading] = useState(Boolean(localStorage.getItem('resumeiq_token')));

  const refreshUser = useCallback(async () => {
    const activeToken = localStorage.getItem('resumeiq_token');
    if (!activeToken) {
      setLoading(false);
      return null;
    }
    try {
      const { data } = await authAPI.getProfile();
      setUser(data.user);
      localStorage.setItem('resumeiq_user', JSON.stringify(data.user));
      return data;
    } catch {
      localStorage.removeItem('resumeiq_token');
      localStorage.removeItem('resumeiq_user');
      setToken(null);
      setUser(null);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshUser();
  }, [refreshUser]);

  const loginSuccess = (newToken, newUser) => {
    localStorage.setItem('resumeiq_token', newToken);
    localStorage.setItem('resumeiq_user', JSON.stringify(newUser));
    setToken(newToken);
    setUser(newUser);
  };

  const logout = async () => {
    try {
      await authAPI.logout();
    } catch {
      // Ignore network failure on logout cleanup
    }
    localStorage.removeItem('resumeiq_token');
    localStorage.removeItem('resumeiq_user');
    setToken(null);
    setUser(null);
  };

  const updateUserState = (updatedUser) => {
    setUser(updatedUser);
    localStorage.setItem('resumeiq_user', JSON.stringify(updatedUser));
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        loading,
        isAuthenticated: Boolean(token && user),
        loginSuccess,
        logout,
        refreshUser,
        updateUserState,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return ctx;
}
