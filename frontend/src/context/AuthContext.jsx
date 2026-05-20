import React, { createContext, useContext, useState, useEffect } from "react";
import { loginUser, getMe } from "../services/api";

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [token, setToken] = useState(() => localStorage.getItem("pm_token"));
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  // On mount, rehydrate user info from the stored token
  useEffect(() => {
    const init = async () => {
      if (token) {
        try {
          const me = await getMe();
          setUser(me);
        } catch {
          // Token expired or invalid — clear it
          localStorage.removeItem("pm_token");
          setToken(null);
        }
      }
      setLoading(false);
    };
    init();
  }, [token]);

  const login = async (email, password) => {
    const data = await loginUser(email, password);
    localStorage.setItem("pm_token", data.access_token);
    setToken(data.access_token);
    const me = await getMe();
    setUser(me);
    return me;
  };

  const logout = () => {
    localStorage.removeItem("pm_token");
    setToken(null);
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ token, user, login, logout, loading }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);
