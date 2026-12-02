"use client";

import React, { createContext, useContext, useEffect, useState } from "react";

export type MarcoZeroTheme = "sovereign" | "legacy";

interface ThemeContextValue {
  theme: MarcoZeroTheme;
  toggleTheme: () => void;
  setTheme: (theme: MarcoZeroTheme) => void;
}

const ThemeContext = createContext<ThemeContextValue>({
  theme: "sovereign",
  toggleTheme: () => {},
  setTheme: () => {},
});

const STORAGE_KEY = "marco_zero_theme_v1";

export function MarcoZeroThemeProvider({
  children,
}: {
  children: React.ReactNode;
}) {
  const [theme, setThemeState] = useState<MarcoZeroTheme>("sovereign");

  useEffect(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY) as MarcoZeroTheme | null;
      const initial: MarcoZeroTheme =
        saved === "legacy" || saved === "sovereign" ? saved : "sovereign";
      setThemeState(initial);
      document.documentElement.setAttribute("data-theme", initial);
    } catch {
      document.documentElement.setAttribute("data-theme", "sovereign");
    }
  }, []);

  const setTheme = (next: MarcoZeroTheme) => {
    setThemeState(next);
    try {
      localStorage.setItem(STORAGE_KEY, next);
    } catch {
      // ignore storage errors
    }
    if (typeof document !== "undefined") {
      document.documentElement.setAttribute("data-theme", next);
    }
  };

  const toggleTheme = () => {
    setTheme(theme === "sovereign" ? "legacy" : "sovereign");
  };

  return (
    <ThemeContext.Provider value={{ theme, toggleTheme, setTheme }}>
      {children}
    </ThemeContext.Provider>
  );
}

export function useMarcoZeroTheme() {
  return useContext(ThemeContext);
}
