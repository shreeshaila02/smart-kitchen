import React, { useCallback, useEffect, useState } from 'react';
import { Filter, IndianRupee, Sparkles } from 'lucide-react';
import DashboardLayout from '../components/DashboardLayout';
import IngredientInputWidget from '../components/IngredientInputWidget';
import RecipeCard from '../components/RecipeCard';
import { useAuth } from '../context/AuthContext';
import { useIngredients } from '../context/IngredientContext';
import { useLanguage } from '../context/LanguageContext';
import { recipeAPI } from '../services/api';

export default function WhatCanIMakePage() {
  const { isAuthenticated } = useAuth();
  const { selectedIngredients } = useIngredients();
  const { t } = useLanguage();

  const [cuisine, setCuisine] = useState('All');
  const [mealType, setMealType] = useState('All');
  const [dietType, setDietType] = useState('All');
  const [sortBy, setSortBy] = useState('best_match');
  const [maxBudget, setMaxBudget] = useState('');
  const [quickOnly, setQuickOnly] = useState(false);
  const [healthyOnly, setHealthyOnly] = useState(false);
  const [budgetFriendlyOnly, setBudgetFriendlyOnly] = useState(false);
  const [includePantry, setIncludePantry] = useState(false);

  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const runRecommendation = useCallback(
    async (ingredientsOverride) => {
      setLoading(true);
      setError('');
      try {
        const payload = {
          ingredients: ingredientsOverride ?? selectedIngredients,
          cuisine: cuisine === 'All' ? null : cuisine,
          meal_type: mealType === 'All' ? null : mealType,
          diet_type: dietType === 'All' ? null : dietType,
          max_time_minutes: quickOnly ? 20 : null,
          max_budget_inr: maxBudget ? Number(maxBudget) : null,
          is_healthy: healthyOnly ? true : null,
          is_budget_friendly: budgetFriendlyOnly ? true : null,
          sort_by: sortBy,
          use_inventory: includePantry,
          prioritize_expiring: true,
        };
        const res = await recipeAPI.recommend(payload);
        setResults(res.data);
      } catch (err) {
        setError(err?.response?.data?.detail || 'Could not load recipe recommendations.');
      } finally {
        setLoading(false);
      }
    },
    [
      selectedIngredients,
      cuisine,
      mealType,
      dietType,
      quickOnly,
      maxBudget,
      healthyOnly,
      budgetFriendlyOnly,
      sortBy,
      includePantry,
    ]
  );

  useEffect(() => {
    runRecommendation();
  }, [runRecommendation]);

  return (
    <DashboardLayout title={t.sidebar.whatCanIMake}>
      <div style={{ marginBottom: '1.5rem' }}>
        <IngredientInputWidget compact onSubmit={(ings) => runRecommendation(ings)} />
      </div>

      {/* Filters & Sorting Bar */}
      <div className="card" style={{ marginBottom: '1.75rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.9rem', fontWeight: 700, color: 'var(--text-dark)' }}>
          <Filter size={18} color="var(--primary)" />
          Filter & Sort Recommendations
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(170px, 1fr))', gap: '0.85rem' }}>
          <div>
            <label style={{ fontSize: '0.78rem', fontWeight: 600, color: 'var(--text-muted)' }}>Cuisine</label>
            <select className="select-field" value={cuisine} onChange={(e) => setCuisine(e.target.value)}>
              <option value="All">All Cuisines</option>
              <option value="Karnataka">Karnataka</option>
              <option value="South Indian">South Indian</option>
              <option value="North Indian">North Indian</option>
            </select>
          </div>

          <div>
            <label style={{ fontSize: '0.78rem', fontWeight: 600, color: 'var(--text-muted)' }}>Meal Type</label>
            <select className="select-field" value={mealType} onChange={(e) => setMealType(e.target.value)}>
              <option value="All">All Meals</option>
              <option value="Breakfast">Breakfast</option>
              <option value="Lunch">Lunch</option>
              <option value="Dinner">Dinner</option>
              <option value="Snacks">Snacks</option>
            </select>
          </div>

          <div>
            <label style={{ fontSize: '0.78rem', fontWeight: 600, color: 'var(--text-muted)' }}>Dietary Preference</label>
            <select className="select-field" value={dietType} onChange={(e) => setDietType(e.target.value)}>
              <option value="All">All Diets</option>
              <option value="Vegetarian">Vegetarian</option>
              <option value="Vegan">Vegan</option>
              <option value="Non-Vegetarian">Non-Vegetarian</option>
            </select>
          </div>

          <div>
            <label style={{ fontSize: '0.78rem', fontWeight: 600, color: 'var(--text-muted)' }}>Max Budget (₹ Est.)</label>
            <div style={{ position: 'relative' }}>
              <IndianRupee size={14} style={{ position: 'absolute', left: '0.75rem', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
              <input
                type="number"
                min="0"
                className="input-field"
                style={{ paddingLeft: '2rem' }}
                placeholder="e.g. 100"
                value={maxBudget}
                onChange={(e) => setMaxBudget(e.target.value)}
              />
            </div>
          </div>

          <div>
            <label style={{ fontSize: '0.78rem', fontWeight: 600, color: 'var(--text-muted)' }}>Sort By</label>
            <select className="select-field" value={sortBy} onChange={(e) => setSortBy(e.target.value)}>
              <option value="best_match">Best Match</option>
              <option value="fastest">Fastest Cooking</option>
              <option value="fewest_missing">Fewest Missing Ingredients</option>
              <option value="lowest_cost">Lowest Estimated Cost</option>
              <option value="most_popular">Most Popular</option>
            </select>
          </div>
        </div>

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '1rem', marginTop: '0.95rem', fontSize: '0.88rem' }}>
          <label style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem', cursor: 'pointer' }}>
            <input type="checkbox" checked={quickOnly} onChange={(e) => setQuickOnly(e.target.checked)} />
            Quick Recipes (≤ 20 mins)
          </label>
          <label style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem', cursor: 'pointer' }}>
            <input type="checkbox" checked={healthyOnly} onChange={(e) => setHealthyOnly(e.target.checked)} />
            Healthy Recipes
          </label>
          <label style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem', cursor: 'pointer' }}>
            <input type="checkbox" checked={budgetFriendlyOnly} onChange={(e) => setBudgetFriendlyOnly(e.target.checked)} />
            Budget-Friendly
          </label>
          {isAuthenticated && (
            <label style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem', cursor: 'pointer' }}>
              <input type="checkbox" checked={includePantry} onChange={(e) => setIncludePantry(e.target.checked)} />
              Merge with My Pantry Inventory
            </label>
          )}
        </div>
      </div>

      {error && <div className="alert-banner alert-error" style={{ marginBottom: '1rem' }}>{error}</div>}
      {loading && <div className="alert-banner alert-info" style={{ marginBottom: '1rem' }}>Analyzing ingredients and ranking recipes...</div>}

      {results && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '2.25rem' }}>
          {/* SECTION A */}
          <section>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', marginBottom: '1rem' }}>
              <span className="pill pill-green">100% Required Ready</span>
              <h2 style={{ fontSize: '1.4rem' }}>{t.sections.makeNow} ({results.counts.you_can_make_now})</h2>
            </div>
            {results.you_can_make_now.length === 0 ? (
              <div className="card" style={{ color: 'var(--text-muted)' }}>
                No recipes have 100% of required ingredients yet. Check "Almost Ready" below or add pantry basics like Oil & Salt!
              </div>
            ) : (
              <div className="recipes-grid">
                {results.you_can_make_now.map((r) => (
                  <RecipeCard key={r.id} recipe={r} />
                ))}
              </div>
            )}
          </section>

          {/* SECTION B */}
          <section>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', marginBottom: '1rem' }}>
              <span className="pill pill-orange">1–3 Missing Items</span>
              <h2 style={{ fontSize: '1.4rem' }}>{t.sections.almostReady} ({results.counts.almost_ready})</h2>
            </div>
            {results.almost_ready.length === 0 ? (
              <div className="card" style={{ color: 'var(--text-muted)' }}>
                No almost-ready matches found under your current filters.
              </div>
            ) : (
              <div className="recipes-grid">
                {results.almost_ready.map((r) => (
                  <RecipeCard key={r.id} recipe={r} />
                ))}
              </div>
            )}
          </section>

          {/* SECTION C */}
          <section>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', marginBottom: '1rem' }}>
              <Sparkles size={18} color="var(--primary)" />
              <h2 style={{ fontSize: '1.4rem' }}>{t.sections.moreIdeas} ({results.counts.more_food_ideas})</h2>
            </div>
            {results.more_food_ideas.length === 0 ? (
              <div className="card" style={{ color: 'var(--text-muted)' }}>
                No additional dishes match the selected filters.
              </div>
            ) : (
              <div className="recipes-grid">
                {results.more_food_ideas.map((r) => (
                  <RecipeCard key={r.id} recipe={r} />
                ))}
              </div>
            )}
          </section>
        </div>
      )}
    </DashboardLayout>
  );
}
