import React, { createContext, useContext, useState } from 'react';

const IngredientContext = createContext(null);

const DEFAULT_STARTERS = ['Rice', 'Tomato', 'Onion'];

export function IngredientProvider({ children }) {
  const [selectedIngredients, setSelectedIngredients] = useState(() => {
    try {
      const saved = localStorage.getItem('smart_kitchen_selected_ingredients');
      return saved ? JSON.parse(saved) : DEFAULT_STARTERS;
    } catch {
      return DEFAULT_STARTERS;
    }
  });

  const persist = (next) => {
    setSelectedIngredients(next);
    try {
      localStorage.setItem('smart_kitchen_selected_ingredients', JSON.stringify(next));
    } catch {
      // ignore storage quota errors
    }
  };

  const addIngredient = (name) => {
    const clean = (name || '').trim();
    if (!clean) return;
    const exists = selectedIngredients.some((item) => item.toLowerCase() === clean.toLowerCase());
    if (!exists) {
      persist([...selectedIngredients, clean]);
    }
  };

  const addMultipleIngredients = (names) => {
    const next = [...selectedIngredients];
    for (const raw of names || []) {
      const clean = (raw || '').trim();
      if (clean && !next.some((item) => item.toLowerCase() === clean.toLowerCase())) {
        next.push(clean);
      }
    }
    persist(next);
  };

  const removeIngredient = (name) => {
    persist(selectedIngredients.filter((item) => item.toLowerCase() !== name.toLowerCase()));
  };

  const clearIngredients = () => {
    persist([]);
  };

  return (
    <IngredientContext.Provider
      value={{
        selectedIngredients,
        addIngredient,
        addMultipleIngredients,
        removeIngredient,
        clearIngredients,
        setSelectedIngredients: persist,
      }}
    >
      {children}
    </IngredientContext.Provider>
  );
}

export function useIngredients() {
  return useContext(IngredientContext);
}
