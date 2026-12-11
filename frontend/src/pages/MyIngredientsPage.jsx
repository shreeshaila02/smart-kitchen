import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { AlertTriangle, Edit3, Plus, Search, Sparkles, Trash2 } from 'lucide-react';
import DashboardLayout from '../components/DashboardLayout';
import { useIngredients } from '../context/IngredientContext';
import { ingredientAPI } from '../services/api';
import { INGREDIENT_CATEGORIES, SUPPORTED_UNITS } from '../utils/helpers';

const INITIAL_FORM = {
  ingredient_name: '',
  category: 'Vegetables',
  quantity: '',
  unit: 'grams',
  purchase_date: '',
  expiry_date: '',
  notes: '',
};

export default function MyIngredientsPage() {
  const navigate = useNavigate();
  const { setSelectedIngredients } = useIngredients();

  const [items, setItems] = useState([]);
  const [expiringInfo, setExpiringInfo] = useState({ counts: { fresh: 0, expiring_soon: 0, expired: 0 } });
  const [form, setForm] = useState(INITIAL_FORM);
  const [editingId, setEditingId] = useState(null);
  const [search, setSearch] = useState('');
  const [filterCat, setFilterCat] = useState('All');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [feedback, setFeedback] = useState('');

  const loadData = async () => {
    setLoading(true);
    try {
      const [invRes, expRes] = await Promise.all([
        ingredientAPI.getInventory({
          search: search || undefined,
          category: filterCat === 'All' ? undefined : filterCat,
        }),
        ingredientAPI.getExpiring(3),
      ]);
      setItems(invRes.data || []);
      setExpiringInfo(expRes.data || { counts: { fresh: 0, expiring_soon: 0, expired: 0 } });
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to load pantry inventory.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [search, filterCat]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setFeedback('');

    const payload = {
      ingredient_name: form.ingredient_name.trim(),
      category: form.category,
      quantity: form.quantity !== '' ? Number(form.quantity) : null,
      unit: form.unit,
      purchase_date: form.purchase_date || null,
      expiry_date: form.expiry_date || null,
      notes: form.notes || null,
    };

    try {
      if (editingId) {
        await ingredientAPI.updateInventory(editingId, payload);
        setFeedback('Ingredient updated in your pantry.');
      } else {
        await ingredientAPI.addInventory(payload);
        setFeedback('Ingredient added to your pantry.');
      }
      setForm(INITIAL_FORM);
      setEditingId(null);
      loadData();
    } catch (err) {
      setError(err?.response?.data?.detail || 'Could not save ingredient.');
    }
  };

  const startEdit = (item) => {
    setEditingId(item.id);
    setForm({
      ingredient_name: item.ingredient_name,
      category: item.category,
      quantity: item.quantity ?? '',
      unit: item.unit || 'grams',
      purchase_date: item.purchase_date || '',
      expiry_date: item.expiry_date || '',
      notes: item.notes || '',
    });
  };

  const handleDelete = async (id) => {
    try {
      await ingredientAPI.deleteInventory(id);
      setFeedback('Ingredient removed.');
      loadData();
    } catch {
      setError('Could not delete item.');
    }
  };

  const handleFindRecipesWithPantry = () => {
    const names = items.map((i) => i.ingredient_name);
    if (names.length > 0) {
      setSelectedIngredients(names);
    }
    navigate('/what-can-i-make');
  };

  return (
    <DashboardLayout title="My Ingredients & Expiry">
      {/* Expiry Summary Pills */}
      <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: '1rem', marginBottom: '1.25rem' }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.6rem' }}>
          <span className="pill pill-green">Fresh: {expiringInfo.counts?.fresh ?? 0}</span>
          <span className="pill pill-orange">Expiring Soon (≤3d): {expiringInfo.counts?.expiring_soon ?? 0}</span>
          <span className="pill pill-red">Expired: {expiringInfo.counts?.expired ?? 0}</span>
        </div>
        <button
          type="button"
          className="btn btn-primary"
          disabled={items.length === 0}
          onClick={handleFindRecipesWithPantry}
        >
          <Sparkles size={17} /> Cook With My Pantry ({items.length})
        </button>
      </div>

      {expiringInfo.counts?.expiring_soon > 0 && (
        <div className="alert-banner alert-warning" style={{ marginBottom: '1.25rem' }}>
          <AlertTriangle size={18} />
          <span>
            You have {expiringInfo.counts.expiring_soon} ingredient(s) approaching expiry. Recipes using them are automatically prioritized in What Can I Make!
          </span>
        </div>
      )}

      {error && <div className="alert-banner alert-error" style={{ marginBottom: '1rem' }}>{error}</div>}
      {feedback && <div className="alert-banner alert-info" style={{ marginBottom: '1rem' }}>{feedback}</div>}

      {/* Manual Ingredient Entry Form */}
      <div className="card" style={{ marginBottom: '1.5rem' }}>
        <h2 style={{ fontSize: '1.25rem', marginBottom: '0.85rem' }}>
          {editingId ? 'Edit Ingredient' : 'Add Ingredient Manually'}
        </h2>
        <form onSubmit={handleSubmit} style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(175px, 1fr))', gap: '0.85rem' }}>
          <div>
            <label style={{ fontSize: '0.78rem', fontWeight: 600 }}>Ingredient Name *</label>
            <input
              type="text"
              required
              className="input-field"
              placeholder="e.g., Rice, Tomato, ಟೊಮೇಟೊ"
              value={form.ingredient_name}
              onChange={(e) => setForm({ ...form, ingredient_name: e.target.value })}
            />
          </div>

          <div>
            <label style={{ fontSize: '0.78rem', fontWeight: 600 }}>Category</label>
            <select
              className="select-field"
              value={form.category}
              onChange={(e) => setForm({ ...form, category: e.target.value })}
            >
              {INGREDIENT_CATEGORIES.map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
          </div>

          <div>
            <label style={{ fontSize: '0.78rem', fontWeight: 600 }}>Quantity (Optional)</label>
            <input
              type="number"
              min="0"
              step="any"
              className="input-field"
              placeholder="Leave blank if unsure"
              value={form.quantity}
              onChange={(e) => setForm({ ...form, quantity: e.target.value })}
            />
          </div>

          <div>
            <label style={{ fontSize: '0.78rem', fontWeight: 600 }}>Unit</label>
            <select
              className="select-field"
              value={form.unit}
              onChange={(e) => setForm({ ...form, unit: e.target.value })}
            >
              {SUPPORTED_UNITS.map((u) => (
                <option key={u} value={u}>{u}</option>
              ))}
            </select>
          </div>

          <div>
            <label style={{ fontSize: '0.78rem', fontWeight: 600 }}>Purchase Date</label>
            <input
              type="date"
              className="input-field"
              value={form.purchase_date}
              onChange={(e) => setForm({ ...form, purchase_date: e.target.value })}
            />
          </div>

          <div>
            <label style={{ fontSize: '0.78rem', fontWeight: 600 }}>Expiry Date</label>
            <input
              type="date"
              className="input-field"
              value={form.expiry_date}
              onChange={(e) => setForm({ ...form, expiry_date: e.target.value })}
            />
          </div>

          <div style={{ display: 'flex', alignItems: 'flex-end', gap: '0.5rem' }}>
            <button type="submit" className="btn btn-primary" style={{ flex: 1 }}>
              <Plus size={16} /> {editingId ? 'Save Changes' : 'Add Item'}
            </button>
            {editingId && (
              <button
                type="button"
                className="btn btn-outline"
                onClick={() => {
                  setEditingId(null);
                  setForm(INITIAL_FORM);
                }}
              >
                Cancel
              </button>
            )}
          </div>
        </form>
      </div>

      {/* Search & Filter */}
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.75rem', marginBottom: '1rem' }}>
        <div style={{ position: 'relative', flex: '1 1 240px' }}>
          <Search size={16} style={{ position: 'absolute', left: '0.85rem', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
          <input
            type="text"
            className="input-field"
            style={{ paddingLeft: '2.35rem' }}
            placeholder="Search your pantry..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>

        <select
          className="select-field"
          style={{ width: '210px' }}
          value={filterCat}
          onChange={(e) => setFilterCat(e.target.value)}
        >
          <option value="All">All Categories</option>
          {INGREDIENT_CATEGORIES.map((c) => (
            <option key={c} value={c}>{c}</option>
          ))}
        </select>
      </div>

      {/* Inventory Table */}
      <div className="data-table-wrap">
        <table className="data-table">
          <thead>
            <tr>
              <th>Ingredient</th>
              <th>Category</th>
              <th>Quantity</th>
              <th>Expiry Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr><td colSpan={5}>Loading pantry...</td></tr>
            ) : items.length === 0 ? (
              <tr><td colSpan={5} style={{ color: 'var(--text-muted)' }}>No pantry ingredients saved yet. Add your first ingredient above!</td></tr>
            ) : (
              items.map((item) => {
                const badge =
                  item.expiry_status === 'expired'
                    ? 'pill-red'
                    : item.expiry_status === 'expiring_soon'
                    ? 'pill-orange'
                    : 'pill-green';
                const label =
                  item.expiry_status === 'expired'
                    ? `Expired (${item.expiry_date})`
                    : item.expiry_status === 'expiring_soon'
                    ? `Expiring in ${item.days_until_expiry}d (${item.expiry_date})`
                    : item.expiry_date
                    ? `Fresh (${item.expiry_date})`
                    : 'Fresh';
                return (
                  <tr key={item.id}>
                    <td><strong>{item.ingredient_name}</strong></td>
                    <td><span className="pill pill-cream">{item.category}</span></td>
                    <td>{item.quantity !== null && item.quantity !== undefined ? `${item.quantity} ${item.unit}` : 'Not specified'}</td>
                    <td><span className={`pill ${badge}`}>{label}</span></td>
                    <td>
                      <div style={{ display: 'flex', gap: '0.45rem' }}>
                        <button type="button" className="btn btn-outline btn-sm" onClick={() => startEdit(item)}>
                          <Edit3 size={14} /> Edit
                        </button>
                        <button type="button" className="btn btn-danger-outline btn-sm" onClick={() => handleDelete(item.id)}>
                          <Trash2 size={14} />
                        </button>
                      </div>
                    </td>
                  </tr>
                );
              })
            )}
          </tbody>
        </table>
      </div>
    </DashboardLayout>
  );
}
