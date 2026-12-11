import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { CalendarDays, Plus, ShoppingCart, Trash2, X } from 'lucide-react';
import DashboardLayout from '../components/DashboardLayout';
import { mealPlanAPI, recipeAPI } from '../services/api';
import { DAYS_OF_WEEK, MEAL_SLOTS } from '../utils/helpers';

export default function MealPlannerPage() {
  const [plans, setPlans] = useState([]);
  const [requiredSummary, setRequiredSummary] = useState([]);
  const [recipes, setRecipes] = useState([]);
  const [modalSlot, setModalSlot] = useState(null); // { day, slot, existing }
  const [selectedRecipeId, setSelectedRecipeId] = useState('');
  const [servings, setServings] = useState(2);
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(true);

  const loadPlanner = async () => {
    setLoading(true);
    try {
      const [mpRes, recRes] = await Promise.all([mealPlanAPI.list(), recipeAPI.list()]);
      setPlans(mpRes.data?.plans || []);
      setRequiredSummary(mpRes.data?.required_ingredients_summary || []);
      const rList = recRes.data?.recipes || [];
      setRecipes(rList);
      if (rList.length > 0 && !selectedRecipeId) {
        setSelectedRecipeId(String(rList[0].id));
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadPlanner();
  }, []);

  const getPlanFor = (day, slot) =>
    plans.find((p) => p.day_of_week === day && p.meal_slot === slot);

  const openModal = (day, slot, existing) => {
    setModalSlot({ day, slot, existing });
    if (existing) {
      setSelectedRecipeId(String(existing.recipe_id));
      setServings(existing.servings || 2);
    } else if (recipes.length > 0) {
      setSelectedRecipeId(String(recipes[0].id));
      setServings(2);
    }
  };

  const handleSaveSlot = async (e) => {
    e.preventDefault();
    if (!modalSlot || !selectedRecipeId) return;
    await mealPlanAPI.upsert({
      day_of_week: modalSlot.day,
      meal_slot: modalSlot.slot,
      recipe_id: Number(selectedRecipeId),
      servings: Number(servings) || 2,
    });
    setModalSlot(null);
    setMessage(`Saved ${modalSlot.day} ${modalSlot.slot}.`);
    loadPlanner();
  };

  const handleRemoveSlot = async (planId) => {
    await mealPlanAPI.remove(planId);
    setMessage('Removed planned meal.');
    loadPlanner();
  };

  const handleGenerateShopping = async () => {
    try {
      const res = await mealPlanAPI.generateShoppingList();
      setMessage(res.data?.message || 'Shopping list generated from your weekly meal plan.');
    } catch (err) {
      setMessage(err?.response?.data?.detail || 'Could not generate shopping list.');
    }
  };

  return (
    <DashboardLayout title="Weekly Meal Planner">
      <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: '1rem', marginBottom: '1.25rem' }}>
        <div>
          <h2 style={{ fontSize: '1.4rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <CalendarDays size={22} color="var(--primary)" /> Monday – Sunday Meal Plan
          </h2>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
            Assign Breakfast, Lunch, and Dinner across the week and generate a combined shopping list.
          </p>
        </div>

        <button
          type="button"
          className="btn btn-primary"
          disabled={plans.length === 0}
          onClick={handleGenerateShopping}
        >
          <ShoppingCart size={17} /> Generate Combined Shopping List
        </button>
      </div>

      {message && <div className="alert-banner alert-info" style={{ marginBottom: '1rem' }}>{message}</div>}

      <div className="data-table-wrap" style={{ marginBottom: '1.75rem' }}>
        <table className="data-table">
          <thead>
            <tr>
              <th>Day</th>
              {MEAL_SLOTS.map((slot) => (
                <th key={slot}>{slot}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr><td colSpan={4}>Loading weekly meal plan...</td></tr>
            ) : (
              DAYS_OF_WEEK.map((day) => (
                <tr key={day}>
                  <td><strong>{day}</strong></td>
                  {MEAL_SLOTS.map((slot) => {
                    const entry = getPlanFor(day, slot);
                    return (
                      <td key={slot} style={{ minWidth: '200px' }}>
                        {entry ? (
                          <div style={{ background: 'var(--bg)', padding: '0.65rem', borderRadius: '10px', border: '1px solid var(--border)' }}>
                            <Link to={`/recipes/${entry.recipe_id}`} style={{ fontWeight: 700, color: 'var(--text-dark)', display: 'block' }}>
                              {entry.recipe?.name}
                            </Link>
                            <span style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                              {entry.servings} servings • {entry.recipe?.cuisine}
                            </span>
                            <div style={{ display: 'flex', gap: '0.4rem', marginTop: '0.45rem' }}>
                              <button type="button" className="btn btn-outline btn-sm" onClick={() => openModal(day, slot, entry)}>
                                Change
                              </button>
                              <button type="button" className="btn btn-danger-outline btn-sm" onClick={() => handleRemoveSlot(entry.id)}>
                                <Trash2 size={13} />
                              </button>
                            </div>
                          </div>
                        ) : (
                          <button type="button" className="btn btn-outline btn-sm" onClick={() => openModal(day, slot, null)}>
                            <Plus size={14} /> Add {slot}
                          </button>
                        )}
                      </td>
                    );
                  })}
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {/* Aggregated Required Ingredients */}
      <div className="card">
        <h3 style={{ fontSize: '1.15rem', marginBottom: '0.75rem' }}>
          Total Required Ingredients for Planned Meals
        </h3>
        {requiredSummary.length === 0 ? (
          <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
            Add recipes to your weekly planner to preview aggregated ingredient requirements.
          </p>
        ) : (
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
            {requiredSummary.map((ing, idx) => (
              <span key={`${ing.ingredient_id}-${idx}`} className="pill pill-cream">
                {ing.ingredient_name}: <strong>{ing.quantity} {ing.unit}</strong>
              </span>
            ))}
          </div>
        )}
      </div>

      {/* Add/Edit Slot Modal */}
      {modalSlot && (
        <div className="modal-backdrop">
          <div className="modal-card" style={{ maxWidth: '460px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
              <h3 style={{ fontSize: '1.2rem' }}>{modalSlot.day} — {modalSlot.slot}</h3>
              <button type="button" className="btn btn-outline btn-sm" onClick={() => setModalSlot(null)}>
                <X size={16} />
              </button>
            </div>
            <form onSubmit={handleSaveSlot} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              <div>
                <label style={{ display: 'block', fontWeight: 600, fontSize: '0.85rem', marginBottom: '0.35rem' }}>
                  Choose Recipe
                </label>
                <select className="select-field" value={selectedRecipeId} onChange={(e) => setSelectedRecipeId(e.target.value)}>
                  {recipes.map((r) => (
                    <option key={r.id} value={r.id}>
                      {r.name} ({r.cuisine} • {r.meal_type})
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label style={{ display: 'block', fontWeight: 600, fontSize: '0.85rem', marginBottom: '0.35rem' }}>
                  Servings
                </label>
                <input
                  type="number"
                  min="1"
                  max="20"
                  className="input-field"
                  value={servings}
                  onChange={(e) => setServings(e.target.value)}
                />
              </div>
              <button type="submit" className="btn btn-primary">Save Meal Plan</button>
            </form>
          </div>
        </div>
      )}
    </DashboardLayout>
  );
}
