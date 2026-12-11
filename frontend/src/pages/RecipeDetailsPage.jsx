import React, { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import {
  ArrowLeft,
  ArrowRight,
  Calculator,
  CheckCircle2,
  ChefHat,
  Clock,
  Flame,
  Heart,
  IndianRupee,
  Play,
  ShoppingCart,
  Users,
  X,
} from 'lucide-react';
import DashboardLayout from '../components/DashboardLayout';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { recipeAPI, shoppingAPI } from '../services/api';
import { FALLBACK_RECIPE_IMAGE } from '../utils/helpers';

export default function RecipeDetailsPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { isAuthenticated, favouriteIds, toggleFavourite } = useAuth();
  const { language } = useLanguage();

  const [recipe, setRecipe] = useState(null);
  const [servings, setServings] = useState(2);
  const [calcData, setCalcData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [cookingStepIdx, setCookingStepIdx] = useState(null);
  const [actionMsg, setActionMsg] = useState('');

  useEffect(() => {
    setLoading(true);
    recipeAPI
      .getDetails(id)
      .then((res) => {
        setRecipe(res.data);
        setServings(res.data.default_servings || 2);
      })
      .catch(() => setRecipe(null))
      .finally(() => setLoading(false));
  }, [id]);

  useEffect(() => {
    if (!recipe) return;
    recipeAPI
      .calculateQuantities({ recipe_id: recipe.id, servings })
      .then((res) => setCalcData(res.data))
      .catch(() => setCalcData(null));
  }, [recipe, servings]);

  const handleAddMissingToShopping = async () => {
    if (!isAuthenticated) {
      navigate('/login');
      return;
    }
    try {
      const res = await shoppingAPI.add({ recipe_id: recipe.id, servings });
      setActionMsg(`Added ${res.data.added_count} missing ingredient(s) to your Shopping List.`);
    } catch (err) {
      setActionMsg(err?.response?.data?.detail || 'Could not update shopping list.');
    }
  };

  if (loading) {
    return (
      <DashboardLayout title="Recipe Details">
        <p style={{ color: 'var(--text-muted)' }}>Loading recipe details...</p>
      </DashboardLayout>
    );
  }

  if (!recipe) {
    return (
      <DashboardLayout title="Recipe Not Found">
        <div className="card">Recipe could not be found.</div>
      </DashboardLayout>
    );
  }

  const isFav = favouriteIds.has(recipe.id);
  const steps = recipe.instructions || [];

  return (
    <DashboardLayout title={recipe.name}>
      <button type="button" className="btn btn-outline btn-sm" onClick={() => navigate(-1)} style={{ marginBottom: '1rem' }}>
        <ArrowLeft size={16} /> Back
      </button>

      {actionMsg && (
        <div className="alert-banner alert-info" style={{ marginBottom: '1rem' }}>
          {actionMsg}
        </div>
      )}

      {/* Hero Header Card */}
      <div className="card" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(290px, 1fr))', gap: '1.5rem', marginBottom: '1.5rem', padding: '1.5rem' }}>
        <div style={{ borderRadius: '16px', overflow: 'hidden', maxHeight: '340px' }}>
          <img
            src={recipe.image_url || FALLBACK_RECIPE_IMAGE}
            alt={recipe.name}
            style={{ width: '100%', height: '100%', objectFit: 'cover' }}
            onError={(e) => {
              e.currentTarget.src = FALLBACK_RECIPE_IMAGE;
            }}
          />
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between', gap: '1rem' }}>
          <div>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem', marginBottom: '0.6rem' }}>
              <span className="pill pill-cream">{recipe.cuisine}</span>
              <span className="pill pill-green">{recipe.diet_type}</span>
              <span className="pill pill-orange">{recipe.meal_type}</span>
            </div>

            <h1 style={{ fontSize: '1.9rem', marginBottom: '0.25rem' }}>
              {language === 'kn' && recipe.kannada_name ? recipe.kannada_name : recipe.name}
            </h1>
            {recipe.kannada_name && (
              <p style={{ color: 'var(--text-muted)', fontSize: '0.95rem', marginBottom: '0.65rem' }}>
                {language === 'en' ? recipe.kannada_name : recipe.name}
              </p>
            )}
            <p style={{ color: 'var(--text-charcoal)' }}>{recipe.description}</p>
          </div>

          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '1rem', fontSize: '0.9rem', color: 'var(--text-muted)' }}>
            <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}>
              <Clock size={16} /> Prep: {recipe.prep_time_minutes}m • Cook: {recipe.cook_time_minutes}m
            </span>
            <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}>
              <Flame size={16} /> {recipe.difficulty}
            </span>
            <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}>
              <Users size={16} /> Default: {recipe.default_servings} servings
            </span>
            <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.25rem' }}>
              <IndianRupee size={15} /> ~{Math.round(calcData?.estimated_total_cost_inr ?? recipe.estimated_cost_inr)} (Est.)
            </span>
          </div>

          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.75rem' }}>
            <button
              type="button"
              className="btn btn-primary"
              disabled={steps.length === 0}
              onClick={() => setCookingStepIdx(0)}
            >
              <Play size={17} /> Start Cooking (Step-by-Step)
            </button>

            <button
              type="button"
              className="btn btn-secondary"
              onClick={handleAddMissingToShopping}
            >
              <ShoppingCart size={17} /> Add Missing to Shopping List
            </button>

            <button
              type="button"
              className="btn btn-outline"
              onClick={async () => {
                const res = await toggleFavourite(recipe.id);
                if (res?.requiresAuth) navigate('/login');
              }}
            >
              <Heart size={17} fill={isFav ? '#e11d48' : 'none'} color={isFav ? '#e11d48' : 'currentColor'} />
              {isFav ? 'Saved' : 'Favourite'}
            </button>
          </div>
        </div>
      </div>

      {/* Smart Quantity Calculator */}
      <div className="card" style={{ marginBottom: '1.5rem' }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: '1rem', marginBottom: '1rem' }}>
          <div>
            <h2 style={{ fontSize: '1.35rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <Calculator size={20} color="var(--primary)" /> Smart Quantity Calculator
            </h2>
            <p style={{ fontSize: '0.88rem', color: 'var(--text-muted)' }}>
              Scale exact ingredient quantities for any number of people and compare against your kitchen pantry.
            </p>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
            <label style={{ fontWeight: 700, fontSize: '0.9rem' }}>Number of People:</label>
            {[1, 2, 4, 6, 8].map((n) => (
              <button
                key={n}
                type="button"
                className={`btn btn-sm ${servings === n ? 'btn-primary' : 'btn-outline'}`}
                onClick={() => setServings(n)}
              >
                {n}
              </button>
            ))}
            <input
              type="number"
              min="1"
              max="50"
              className="input-field"
              style={{ width: '74px', padding: '0.4rem 0.6rem' }}
              value={servings}
              onChange={(e) => setServings(Math.max(1, Number(e.target.value) || 1))}
            />
          </div>
        </div>

        <div className="data-table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Ingredient</th>
                <th>Required ({servings} servings)</th>
                <th>Available in Pantry</th>
                <th>Status</th>
                <th>Est. Cost</th>
              </tr>
            </thead>
            <tbody>
              {(calcData?.ingredients || []).map((row) => {
                const badgeClass =
                  row.color === 'green'
                    ? 'pill-green'
                    : row.color === 'orange'
                    ? 'pill-orange'
                    : 'pill-red';
                return (
                  <tr key={row.ingredient_id}>
                    <td>
                      <strong>{row.ingredient_name}</strong>
                      {row.kannada_name && (
                        <span style={{ marginLeft: '0.45rem', color: 'var(--text-muted)', fontSize: '0.82rem' }}>
                          ({row.kannada_name})
                        </span>
                      )}
                      {row.is_optional && <span className="pill pill-cream" style={{ marginLeft: '0.45rem' }}>Optional</span>}
                      {row.conversion_note && (
                        <div style={{ fontSize: '0.76rem', color: 'var(--text-muted)' }}>
                          {row.is_approximate ? 'Approx: ' : ''}{row.conversion_note}
                        </div>
                      )}
                    </td>
                    <td>
                      <strong>{row.required_quantity} {row.unit}</strong>
                    </td>
                    <td>
                      {isAuthenticated
                        ? row.quantity_unspecified
                          ? 'In pantry (qty unspecified)'
                          : `${row.available_quantity} ${row.unit}`
                        : 'Log in to compare'}
                    </td>
                    <td>
                      <span className={`pill ${badgeClass}`}>
                        {row.status_label}
                      </span>
                    </td>
                    <td>~₹{Math.round(row.estimated_cost_inr)}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
        {calcData?.cost_disclaimer && (
          <p style={{ marginTop: '0.65rem', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
            {calcData.cost_disclaimer}
          </p>
        )}
      </div>

      {/* Instructions & Nutrition Grid */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '1.5rem' }}>
        <div className="card">
          <h2 style={{ fontSize: '1.3rem', marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.45rem' }}>
            <ChefHat size={20} color="var(--primary)" /> Cooking Instructions
          </h2>
          <ol style={{ paddingLeft: '1.25rem', display: 'flex', flexDirection: 'column', gap: '0.9rem' }}>
            {steps.map((s) => (
              <li key={s.step_number}>
                <p style={{ fontWeight: 500 }}>
                  {language === 'kn' && s.kannada_instruction ? s.kannada_instruction : s.instruction_text}
                </p>
                <span style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                  Approx. {s.duration_minutes || 5} mins
                </span>
              </li>
            ))}
          </ol>
        </div>

        <div className="card">
          <h2 style={{ fontSize: '1.3rem', marginBottom: '0.75rem' }}>Approximate Nutrition (Per Serving)</h2>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '1rem' }}>
            {recipe.nutrition_disclaimer}
          </p>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem' }}>
            <div style={{ padding: '0.85rem', borderRadius: '12px', background: 'var(--bg)' }}>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Calories</span>
              <div style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--text-dark)' }}>{recipe.calories_per_serving} kcal</div>
            </div>
            <div style={{ padding: '0.85rem', borderRadius: '12px', background: 'var(--bg)' }}>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Protein</span>
              <div style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--primary)' }}>{recipe.protein_g} g</div>
            </div>
            <div style={{ padding: '0.85rem', borderRadius: '12px', background: 'var(--bg)' }}>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Carbohydrates</span>
              <div style={{ fontSize: '1.35rem', fontWeight: 800, color: 'var(--accent)' }}>{recipe.carbs_g} g</div>
            </div>
            <div style={{ padding: '0.85rem', borderRadius: '12px', background: 'var(--bg)' }}>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Fat / Fibre</span>
              <div style={{ fontSize: '1.2rem', fontWeight: 800, color: 'var(--text-dark)' }}>{recipe.fat_g}g / {recipe.fibre_g}g</div>
            </div>
          </div>
        </div>
      </div>

      {/* Step-by-Step Guided Cooking Modal */}
      {cookingStepIdx !== null && steps[cookingStepIdx] && (
        <div className="modal-backdrop">
          <div className="modal-card">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
              <span className="pill pill-green">
                Step {cookingStepIdx + 1} of {steps.length}
              </span>
              <button type="button" className="btn btn-outline btn-sm" onClick={() => setCookingStepIdx(null)}>
                <X size={16} /> Close
              </button>
            </div>

            <h2 style={{ fontSize: '1.35rem', marginBottom: '0.75rem' }}>{recipe.name}</h2>
            <p style={{ fontSize: '1.15rem', lineHeight: 1.65, padding: '1.25rem', borderRadius: '14px', background: 'var(--secondary)', marginBottom: '1.25rem' }}>
              {language === 'kn' && steps[cookingStepIdx].kannada_instruction
                ? steps[cookingStepIdx].kannada_instruction
                : steps[cookingStepIdx].instruction_text}
            </p>

            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <button
                type="button"
                className="btn btn-outline"
                disabled={cookingStepIdx === 0}
                onClick={() => setCookingStepIdx((i) => Math.max(0, i - 1))}
              >
                <ArrowLeft size={16} /> Previous
              </button>

              {cookingStepIdx < steps.length - 1 ? (
                <button
                  type="button"
                  className="btn btn-primary"
                  onClick={() => setCookingStepIdx((i) => i + 1)}
                >
                  Next Step <ArrowRight size={16} />
                </button>
              ) : (
                <button
                  type="button"
                  className="btn btn-accent"
                  onClick={() => setCookingStepIdx(null)}
                >
                  <CheckCircle2 size={17} /> Finish Cooking!
                </button>
              )}
            </div>
          </div>
        </div>
      )}
    </DashboardLayout>
  );
}
