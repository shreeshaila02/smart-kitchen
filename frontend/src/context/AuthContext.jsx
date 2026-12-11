import React, { createContext, useContext, useEffect, useState } from 'react';
import { authAPI, favouriteAPI } from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [favouriteIds, setFavouriteIds] = useState(new Set());

  const refreshFavourites = async () => {
    try {
      const res = await favouriteAPI.list();
      setFavouriteIds(new Set((res.data || []).map((f) => f.recipe_id)));
    } catch {
      setFavouriteIds(new Set());
    }
  };

  useEffect(() => {
    const token = localStorage.getItem('smart_kitchen_token');
    if (!token) {
      setLoading(false);
      return;
    }
    authAPI
      .me()
      .then((res) => {
        setUser(res.data);
        return refreshFavourites();
      })
      .catch(() => {
        localStorage.removeItem('smart_kitchen_token');
        setUser(null);
      })
      .finally(() => setLoading(false));
  }, []);

  const login = async (email, password) => {
    const res = await authAPI.login({ email, password });
    localStorage.setItem('smart_kitchen_token', res.data.access_token);
    setUser(res.data.user);
    await refreshFavourites();
    return res.data;
  };

  const register = async (full_name, email, password, confirm_password) => {
    const res = await authAPI.register({ full_name, email, password, confirm_password });
    localStorage.setItem('smart_kitchen_token', res.data.access_token);
    setUser(res.data.user);
    await refreshFavourites();
    return res.data;
  };

  const logout = () => {
    localStorage.removeItem('smart_kitchen_token');
    setUser(null);
    setFavouriteIds(new Set());
  };

  const toggleFavourite = async (recipeId) => {
    if (!user) return { requiresAuth: true };
    if (favouriteIds.has(recipeId)) {
      await favouriteAPI.remove(recipeId);
      setFavouriteIds((prev) => {
        const next = new Set(prev);
        next.delete(recipeId);
        return next;
      });
      return { favourited: false };
    } else {
      await favouriteAPI.add(recipeId);
      setFavouriteIds((prev) => new Set(prev).add(recipeId));
      return { favourited: true };
    }
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        isAuthenticated: Boolean(user),
        favouriteIds,
        login,
        register,
        logout,
        toggleFavourite,
        refreshFavourites,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
