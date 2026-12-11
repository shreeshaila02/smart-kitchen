import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertTriangle,
  BookOpen,
  ChefHat,
  Heart,
  Refrigerator,
  Search,
  Sparkles,
} from 'lucide-react';
import DashboardLayout from '../components/DashboardLayout';
import RecipeCard from '../components/RecipeCard';
import { useAuth } from '../context/AuthContext';
import { useIngredients } from '../context/IngredientContext';
import { ingredientAPI, preferenceAPI, recipeAPI } from '../services/api';

export default function DashboardPage() {
  const { user, favouriteIds } = useAuth();
  const { setSelectedIngredients } = useIngredients();

  const [inventoryCount, setInventoryCount] = useState(0);
  const [totalRecipes, setTotalRecipes] = useState(0);
  const [expiring, setExpiring] = useState({ expiring_soon: [], expired: [] });
  const [prefs, setPrefs] = useState({ recent_searches: [], recent_viewed_recipes: [] });
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      ingredientAPI.getInventory().catch(() => ({ data: [] })),
      ingredientAPI.getExpiring(3).catch(() => ({ data: { expiring_soon: [], expired: [] } })),
      recipeAPI.list().catch(() => ({ data: { total: 0, recipes: [] } })),
      preferenceAPI.get().catch(() => ({ data: { recent_searches: [], recent_viewed_recipes: [] } })),
      recipeAPI.recommend({ ingredients: [], use_inventory: true, sort_by: 'best_match' }).catch(() => ({
        data: { you_can_make_now: [], almost_ready: [], more_food_ideas: [] },
      })),
    ])
      .then(([invRes, expRes, recListRes, prefRes, recRes]) => {
        setInventoryCount((invRes.data || []).length);
        setExpiring(expRes.data || { expiring_soon: [], expired: [] });
        setTotalRecipes(recListRes.data?.total || 0);
        setPrefs(prefRes.data || { recent_searches: [], recent_viewed_recipes: [] });

        const todayTop = [
          ...(recRes.data?.you_can_make_now || []),
          ...(recRes.data?.almost_ready || []),
          ...(recRes.data?.more_food_ideas || []),
        ].slice(0, 3);
        setRecommendations(todayTop);
      })
      .finally(() => setLoading(false));
  }, []);

  const expiringTotal = (expiring.expiring_soon?.length || 0) + (expiring.expired?.length || 0);

  return (
    <DashboardLayout title="Dashboard">
      <div style={{ marginBottom: '1.5rem', display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: '1rem' }}>
        <div>
          <h1 style={{ fontSize: '1.75rem' }}>
            Welcome back, {user?.full_name || 'Chef'}!
          </h1>
          <p style={{ color: 'var(--text-muted)' }}>
            Here is your smart kitchen overview — pantry status, expiring items, and today's meal ideas.
          </p>
        </div>
        <Link to="/what-can-i-make" className="btn btn-primary">
          <Sparkles size={18} />
          What Can I Make?
        </Link>
      </div>

      {/* Stats Grid */}
      <div className="stats-grid">
        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ color: 'var(--text-muted)', fontSize: '0.88rem', fontWeight: 600 }}>Available Ingredients</span>
            <Refrigerator size={20} color="var(--primary)" />
          </div>
          <div style={{ fontSize: '2rem', fontWeight: 800, color: 'var(--text-dark)', marginTop: '0.35rem' }}>
            {inventoryCount}
          </div>
          <Link to="/ingredients" style={{ fontSize: '0.82rem', color: 'var(--primary)', fontWeight: 600 }}>
            Manage pantry →
          </Link>
        </div>

        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ color: 'var(--text-muted)', fontSize: '0.88rem', fontWeight: 600 }}>Total Recipes</span>
            <BookOpen size={20} color="var(--accent)" />
          </div>
          <div style={{ fontSize: '2rem', fontWeight: 800, color: 'var(--text-dark)', marginTop: '0.35rem' }}>
            {totalRecipes}
          </div>
          <Link to="/explore" style={{ fontSize: '0.82rem', color: 'var(--primary)', fontWeight: 600 }}>
            Explore recipes →
          </Link>
        </div>

        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ color: 'var(--text-muted)', fontSize: '0.88rem', fontWeight: 600 }}>Favourite Recipes</span>
            <Heart size={20} color="#e11d48" />
          </div>
          <div style={{ fontSize: '2rem', fontWeight: 800, color: 'var(--text-dark)', marginTop: '0.35rem' }}>
            {favouriteIds.size}
          </div>
          <Link to="/favourites" style={{ fontSize: '0.82rem', color: 'var(--primary)', fontWeight: 600 }}>
            View favourites →
          </Link>
        </div>

        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ color: 'var(--text-muted)', fontSize: '0.88rem', fontWeight: 600 }}>Expiring / Expired</span>
            <AlertTriangle size={20} color="var(--warning)" />
          </div>
          <div style={{ fontSize: '2rem', fontWeight: 800, color: expiringTotal > 0 ? 'var(--warning)' : 'var(--text-dark)', marginTop: '0.35rem' }}>
            {expiringTotal}
          </div>
          <Link to="/ingredients" style={{ fontSize: '0.82rem', color: 'var(--primary)', fontWeight: 600 }}>
            Check expiry dates →
          </Link>
        </div>
      </div>

      {/* Expiring Reminder Banner */}
      {expiring.expiring_soon?.length > 0 && (
        <div className="alert-banner alert-warning" style={{ marginBottom: '1.5rem' }}>
          <AlertTriangle size={20} style={{ flexShrink: 0 }} />
          <div>
            <strong>Expiring Soon Reminder:</strong>{' '}
            {expiring.expiring_soon
              .map((i) => `${i.ingredient_name} (${i.days_until_expiry === 0 ? 'today' : `in ${i.days_until_expiry}d`})`)
              .join(', ')}
            . Use these first in <Link to="/what-can-i-make" style={{ textDecoration: 'underline', fontWeight: 700 }}>What Can I Make?</Link>
          </div>
        </div>
      )}

      {/* Recently Searched & Viewed */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '1.25rem', marginBottom: '2rem' }}>
        <div className="card">
          <h3 style={{ fontSize: '1.08rem', marginBottom: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.45rem' }}>
            <Search size={18} color="var(--primary)" /> Recently Searched Ingredients
          </h3>
          {prefs.recent_searches?.length > 0 ? (
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.45rem' }}>
              {prefs.recent_searches.map((item) => (
                <Link
                  key={item}
                  to="/what-can-i-make"
                  onClick={() => setSelectedIngredients([item])}
                  className="pill pill-green"
                >
                  {item}
                </Link>
              ))}
            </div>
          ) : (
            <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
              Search ingredients in What Can I Make? to see your recent picks here.
            </p>
          )}
        </div>

        <div className="card">
          <h3 style={{ fontSize: '1.08rem', marginBottom: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.45rem' }}>
            <ChefHat size={18} color="var(--accent)" /> Recently Viewed Recipes
          </h3>
          {prefs.recent_viewed_recipes?.length > 0 ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
              {prefs.recent_viewed_recipes.slice(0, 4).map((r) => (
                <Link
                  key={r.id}
                  to={`/recipes/${r.id}`}
                  style={{ display: 'flex', justifyContent: 'space-between', padding: '0.45rem 0.65rem', borderRadius: '10px', background: 'var(--bg)', fontSize: '0.9rem', fontWeight: 600 }}
                >
                  <span>{r.name}</span>
                  <span style={{ color: 'var(--text-muted)', fontWeight: 500 }}>{r.cuisine} • {r.total_time_minutes}m</span>
                </Link>
              ))}
            </div>
          ) : (
            <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
              Open any recipe to track your recently viewed dishes.
            </p>
          )}
        </div>
      </div>

      {/* Today's Recommendations */}
      <section>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
          <h2 style={{ fontSize: '1.35rem' }}>Today's Recommendations</h2>
          <Link to="/what-can-i-make" className="btn btn-outline btn-sm">See All Matches</Link>
        </div>

        {loading ? (
          <p style={{ color: 'var(--text-muted)' }}>Analyzing your pantry...</p>
        ) : (
          <div className="recipes-grid">
            {recommendations.map((r) => (
              <RecipeCard key={r.id} recipe={r} showMatch />
            ))}
          </div>
        )}
      </section>
    </DashboardLayout>
  );
}
