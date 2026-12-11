import React from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { LanguageProvider } from './context/LanguageContext';
import { IngredientProvider } from './context/IngredientContext';
import ProtectedRoute from './components/ProtectedRoute';

import LandingPage from './pages/LandingPage';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import HowItWorksPage from './pages/HowItWorksPage';
import AboutPage from './pages/AboutPage';
import DashboardPage from './pages/DashboardPage';
import WhatCanIMakePage from './pages/WhatCanIMakePage';
import ExploreRecipesPage from './pages/ExploreRecipesPage';
import RecipeDetailsPage from './pages/RecipeDetailsPage';
import MyIngredientsPage from './pages/MyIngredientsPage';
import ScanIngredientsPage from './pages/ScanIngredientsPage';
import CookingAssistantPage from './pages/CookingAssistantPage';
import MealPlannerPage from './pages/MealPlannerPage';
import ShoppingListPage from './pages/ShoppingListPage';
import FavouritesPage from './pages/FavouritesPage';
import NutritionPage from './pages/NutritionPage';
import SettingsPage from './pages/SettingsPage';

export default function App() {
  return (
    <LanguageProvider>
      <AuthProvider>
        <IngredientProvider>
          <BrowserRouter>
            <Routes>
              <Route path="/" element={<LandingPage />} />
              <Route path="/login" element={<LoginPage />} />
              <Route path="/register" element={<RegisterPage />} />
              <Route path="/how-it-works" element={<HowItWorksPage />} />
              <Route path="/about" element={<AboutPage />} />

              {/* Publicly accessible core discovery tools */}
              <Route path="/what-can-i-make" element={<WhatCanIMakePage />} />
              <Route path="/explore" element={<ExploreRecipesPage />} />
              <Route path="/recipes/:id" element={<RecipeDetailsPage />} />
              <Route path="/scan" element={<ScanIngredientsPage />} />
              <Route path="/assistant" element={<CookingAssistantPage />} />
              <Route path="/nutrition" element={<NutritionPage />} />

              {/* Protected user kitchen management routes */}
              <Route
                path="/dashboard"
                element={
                  <ProtectedRoute>
                    <DashboardPage />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/ingredients"
                element={
                  <ProtectedRoute>
                    <MyIngredientsPage />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/meal-planner"
                element={
                  <ProtectedRoute>
                    <MealPlannerPage />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/shopping-list"
                element={
                  <ProtectedRoute>
                    <ShoppingListPage />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/favourites"
                element={
                  <ProtectedRoute>
                    <FavouritesPage />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/settings"
                element={
                  <ProtectedRoute>
                    <SettingsPage />
                  </ProtectedRoute>
                }
              />

              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </BrowserRouter>
        </IngredientProvider>
      </AuthProvider>
    </LanguageProvider>
  );
}
