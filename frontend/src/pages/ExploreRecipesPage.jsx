import React, { useEffect, useState } from 'react';
import { Search } from 'lucide-react';
import DashboardLayout from '../components/DashboardLayout';
import RecipeCard from '../components/RecipeCard';
import { recipeAPI } from '../services/api';
import { useDebounce } from '../hooks/useDebounce';

export default function ExploreRecipesPage() {
  const [search, setSearch] = useState('');
  const [cuisine, setCuisine] = useState('All');
  const [mealType, setMealType] = useState('All');
  const [dietType, setDietType] = useState('All');
  const [maxBudget, setMaxBudget] = useState('');
  const [sortBy, setSortBy] = useState('most_popular');
  const [recipes, setRecipes] = useState([]);
  const [loading, setLoading] = useState(true);

  const debouncedSearch = useDebounce(search, 250);

  useEffect(() => {
    setLoading(true);
    recipeAPI
      .list({
        search: debouncedSearch || undefined,
        cuisine: cuisine === 'All' ? undefined : cuisine,
        meal_type: mealType === 'All' ? undefined : mealType,
        diet_type: dietType === 'All' ? undefined : dietType,
        max_budget: maxBudget ? Number(maxBudget) : undefined,
        sort_by: sortBy,
      })
      .then((res) => setRecipes(res.data?.recipes || []))
      .catch(() => setRecipes([]))
      .finally(() => setLoading(false));
  }, [debouncedSearch, cuisine, mealType, dietType, maxBudget, sortBy]);

  return (
    <DashboardLayout title="Explore Recipes">
      <div className="card" style={{ marginBottom: '1.5rem' }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(175px, 1fr))', gap: '0.85rem' }}>
          <div style={{ position: 'relative' }}>
            <Search size={16} style={{ position: 'absolute', left: '0.85rem', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
            <input
              type="text"
              className="input-field"
              style={{ paddingLeft: '2.35rem' }}
              placeholder="Search recipes (English / ಕನ್ನಡ)..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>

          <select className="select-field" value={cuisine} onChange={(e) => setCuisine(e.target.value)}>
            <option value="All">All Cuisines</option>
            <option value="Karnataka">Karnataka</option>
            <option value="South Indian">South Indian</option>
            <option value="North Indian">North Indian</option>
          </select>

          <select className="select-field" value={mealType} onChange={(e) => setMealType(e.target.value)}>
            <option value="All">All Meal Types</option>
            <option value="Breakfast">Breakfast</option>
            <option value="Lunch">Lunch</option>
            <option value="Dinner">Dinner</option>
            <option value="Snacks">Snacks</option>
          </select>

          <select className="select-field" value={dietType} onChange={(e) => setDietType(e.target.value)}>
            <option value="All">All Diets</option>
            <option value="Vegetarian">Vegetarian</option>
            <option value="Vegan">Vegan</option>
            <option value="Non-Vegetarian">Non-Vegetarian</option>
          </select>

          <input
            type="number"
            min="0"
            className="input-field"
            placeholder="Max Budget ₹ (Est.)"
            value={maxBudget}
            onChange={(e) => setMaxBudget(e.target.value)}
          />

          <select className="select-field" value={sortBy} onChange={(e) => setSortBy(e.target.value)}>
            <option value="most_popular">Most Popular</option>
            <option value="fastest">Fastest Cooking</option>
            <option value="lowest_cost">Lowest Estimated Cost</option>
          </select>
        </div>
      </div>

      {loading ? (
        <p style={{ color: 'var(--text-muted)' }}>Loading recipes...</p>
      ) : recipes.length === 0 ? (
        <div className="card" style={{ color: 'var(--text-muted)' }}>
          No recipes found matching your filters.
        </div>
      ) : (
        <div className="recipes-grid">
          {recipes.map((r) => (
            <RecipeCard key={r.id} recipe={r} showMatch={false} />
          ))}
        </div>
      )}
    </DashboardLayout>
  );
}
