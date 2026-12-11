import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Clock, Flame, Heart, IndianRupee } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { FALLBACK_RECIPE_IMAGE } from '../utils/helpers';

export default function RecipeCard({ recipe, showMatch = true }) {
  const { favouriteIds, toggleFavourite } = useAuth();
  const { language, t } = useLanguage();
  const navigate = useNavigate();

  const isFav = favouriteIds.has(recipe.id);
  const matchPct = recipe.match_percentage;
  const totalTime =
    recipe.total_time_minutes ?? (recipe.prep_time_minutes || 0) + (recipe.cook_time_minutes || 0);

  const badgeClass =
    matchPct >= 99.9 ? 'match-green' : matchPct >= 50 ? 'match-orange' : 'match-muted';

  const handleFavClick = async (e) => {
    e.preventDefault();
    e.stopPropagation();
    const res = await toggleFavourite(recipe.id);
    if (res?.requiresAuth) {
      navigate('/login');
    }
  };

  return (
    <article className="recipe-card">
      <div className="recipe-card-img-wrap">
        <img
          src={recipe.image_url || FALLBACK_RECIPE_IMAGE}
          alt={recipe.name}
          onError={(e) => {
            e.currentTarget.src = FALLBACK_RECIPE_IMAGE;
          }}
        />
        {showMatch && typeof matchPct === 'number' && (
          <span className={`match-badge ${badgeClass}`}>
            {matchPct}% Match
          </span>
        )}
        <button
          type="button"
          className={`fav-icon-btn ${isFav ? 'is-fav' : ''}`}
          onClick={handleFavClick}
          title={isFav ? 'Remove from favourites' : 'Save to favourites'}
        >
          <Heart size={18} fill={isFav ? '#e11d48' : 'none'} />
        </button>
      </div>

      <div style={{ padding: '1.1rem', display: 'flex', flexDirection: 'column', gap: '0.65rem', flex: 1 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '0.5rem' }}>
          <div>
            <h3 style={{ fontSize: '1.08rem', lineHeight: 1.25 }}>
              {language === 'kn' && recipe.kannada_name ? recipe.kannada_name : recipe.name}
            </h3>
            {language === 'en' && recipe.kannada_name && (
              <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>{recipe.kannada_name}</span>
            )}
          </div>
          <span className="pill pill-cream" style={{ flexShrink: 0 }}>{recipe.cuisine}</span>
        </div>

        {/* Metadata row */}
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.75rem', fontSize: '0.82rem', color: 'var(--text-muted)' }}>
          <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.25rem' }}>
            <Clock size={14} />
            Prep {recipe.prep_time_minutes}m + Cook {recipe.cook_time_minutes}m
          </span>
          <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.25rem' }}>
            <Flame size={14} />
            {recipe.difficulty}
          </span>
          <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.15rem' }}>
            <IndianRupee size={13} />
            ~{Math.round(recipe.estimated_cost_inr || 0)}
          </span>
        </div>

        {/* Expiry prioritization badge */}
        {recipe.uses_expiring_ingredients?.length > 0 && (
          <div className="pill pill-orange" style={{ alignSelf: 'flex-start' }}>
            Uses expiring: {recipe.uses_expiring_ingredients.join(', ')}
          </div>
        )}

        {/* Available & Missing Ingredient Chips */}
        {showMatch && Array.isArray(recipe.available_ingredients) && (
          <div style={{ fontSize: '0.8rem', display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
            {recipe.available_ingredients.length > 0 && (
              <div>
                <strong style={{ color: 'var(--primary-dark)' }}>Available: </strong>
                <span style={{ color: 'var(--text-muted)' }}>
                  {recipe.available_ingredients.slice(0, 4).map((i) => i.name).join(', ')}
                  {recipe.available_ingredients.length > 4 ? ` +${recipe.available_ingredients.length - 4}` : ''}
                </span>
              </div>
            )}
            {recipe.missing_ingredients?.length > 0 ? (
              <div>
                <strong style={{ color: 'var(--danger)' }}>Missing ({recipe.missing_ingredients.length}): </strong>
                <span style={{ color: 'var(--text-muted)' }}>
                  {recipe.missing_ingredients.slice(0, 4).map((i) => i.name).join(', ')}
                  {recipe.missing_ingredients.length > 4 ? ` +${recipe.missing_ingredients.length - 4}` : ''}
                </span>
              </div>
            ) : (
              <div style={{ color: 'var(--primary)', fontWeight: 600 }}>
                All required ingredients ready!
              </div>
            )}
          </div>
        )}

        <div style={{ marginTop: 'auto', paddingTop: '0.5rem', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '0.5rem' }}>
          <span className="pill pill-green">{recipe.diet_type}</span>
          <Link to={`/recipes/${recipe.id}`} className="btn btn-primary btn-sm">
            {t.common.viewRecipe} ({totalTime}m)
          </Link>
        </div>
      </div>
    </article>
  );
}
