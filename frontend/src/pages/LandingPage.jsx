import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, Calculator, Camera, ChefHat, Clock, Leaf, ShoppingBag, Sparkles } from 'lucide-react';
import Navbar from '../components/Navbar';
import IngredientInputWidget from '../components/IngredientInputWidget';
import RecipeCard from '../components/RecipeCard';
import { recipeAPI } from '../services/api';
import { useLanguage } from '../context/LanguageContext';

export default function LandingPage() {
  const { t } = useLanguage();
  const [featured, setFeatured] = useState([]);

  useEffect(() => {
    recipeAPI
      .list({ sort_by: 'most_popular' })
      .then((res) => setFeatured((res.data?.recipes || []).slice(0, 6)))
      .catch(() => setFeatured([]));
  }, []);

  return (
    <div className="app-shell">
      <Navbar />

      {/* Hero Section */}
      <section className="hero-section">
        <div className="hero-container">
          <div>
            <span className="pill pill-green" style={{ marginBottom: '0.85rem' }}>
              <Sparkles size={14} /> AI Ingredient-to-Recipe Kitchen Assistant
            </span>
            <h1 className="hero-title">{t.hero.heading}</h1>
            <p className="hero-subtitle">{t.hero.subtitle}</p>
            <div className="hero-cta-row">
              <Link to="/what-can-i-make" className="btn btn-primary btn-lg">
                <ChefHat size={20} />
                {t.hero.startCooking}
              </Link>
              <Link to="/explore" className="btn btn-secondary btn-lg">
                {t.hero.exploreRecipes}
                <ArrowRight size={18} />
              </Link>
            </div>
          </div>

          <div className="hero-visual-card">
            <img
              src="https://images.unsplash.com/photo-1589302168068-964664d93dc0?auto=format&fit=crop&w=1100&q=80"
              alt="Fresh Indian home-cooked meal"
            />
            <div className="hero-floating-pill">
              <div>
                <strong style={{ color: 'var(--text-dark)', display: 'block', fontSize: '0.92rem' }}>
                  30+ Authentic Indian & Karnataka Dishes
                </strong>
                <span style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                  Bisi Bele Bath • Neer Dosa • Tomato Rice • Paneer Curry
                </span>
              </div>
              <span className="pill pill-orange">AI Powered</span>
            </div>
          </div>
        </div>
      </section>

      {/* Main Ingredient Entry Section (Immediately visible without excessive scrolling) */}
      <section className="ingredient-hero-panel">
        <IngredientInputWidget />
      </section>

      {/* Feature Highlights */}
      <section style={{ maxWidth: '1280px', margin: '3rem auto 0', padding: '0 1.5rem' }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '1.15rem' }}>
          <div className="card card-hover">
            <Camera size={26} color="var(--primary)" style={{ marginBottom: '0.65rem' }} />
            <h3 style={{ fontSize: '1.05rem', marginBottom: '0.35rem' }}>YOLO Photo Recognition</h3>
            <p style={{ fontSize: '0.88rem', color: 'var(--text-muted)' }}>
              Upload or capture ingredient photos, review confidence scores, and confirm detected items into your list.
            </p>
          </div>
          <div className="card card-hover">
            <Calculator size={26} color="var(--accent)" style={{ marginBottom: '0.65rem' }} />
            <h3 style={{ fontSize: '1.05rem', marginBottom: '0.35rem' }}>Smart Quantity Calculator</h3>
            <p style={{ fontSize: '0.88rem', color: 'var(--text-muted)' }}>
              Scale ingredients from 2 to 4+ servings with automatic unit conversions and Green/Orange/Red pantry checks.
            </p>
          </div>
          <div className="card card-hover">
            <Leaf size={26} color="var(--primary)" style={{ marginBottom: '0.65rem' }} />
            <h3 style={{ fontSize: '1.05rem', marginBottom: '0.35rem' }}>Expiry & Budget Smart</h3>
            <p style={{ fontSize: '0.88rem', color: 'var(--text-muted)' }}>
              Prioritize expiring ingredients to cut waste and filter meals within your ₹ budget.
            </p>
          </div>
          <div className="card card-hover">
            <ShoppingBag size={26} color="var(--accent)" style={{ marginBottom: '0.65rem' }} />
            <h3 style={{ fontSize: '1.05rem', marginBottom: '0.35rem' }}>Instant Shopping & Meal Plans</h3>
            <p style={{ fontSize: '0.88rem', color: 'var(--text-muted)' }}>
              Generate shopping lists for missing ingredients and plan Monday–Sunday Breakfast, Lunch, and Dinner.
            </p>
          </div>
        </div>
      </section>

      {/* Popular Recipes Preview */}
      {featured.length > 0 && (
        <section style={{ maxWidth: '1280px', margin: '3rem auto 4rem', padding: '0 1.5rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
            <div>
              <h2 style={{ fontSize: '1.55rem' }}>Popular Kitchen Favourites</h2>
              <p style={{ color: 'var(--text-muted)', fontSize: '0.92rem' }}>
                Explore dishes across Karnataka, South Indian, and North Indian cuisines.
              </p>
            </div>
            <Link to="/explore" className="btn btn-outline">
              Explore All <ArrowRight size={16} />
            </Link>
          </div>

          <div className="recipes-grid">
            {featured.map((r) => (
              <RecipeCard key={r.id} recipe={r} showMatch={false} />
            ))}
          </div>
        </section>
      )}

      <footer style={{ marginTop: 'auto', borderTop: '1px solid var(--border)', background: '#fff', padding: '1.5rem', textAlign: 'center', color: 'var(--text-muted)', fontSize: '0.88rem' }}>
        SMART KITCHEN — AI-Powered Ingredient-to-Recipe Recommendation & Smart Cooking Assistant • English & ಕನ್ನಡ Supported
      </footer>
    </div>
  );
}
