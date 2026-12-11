import React, { useEffect, useState } from 'react';
import { Save } from 'lucide-react';
import DashboardLayout from '../components/DashboardLayout';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { ingredientAPI, preferenceAPI } from '../services/api';

export default function SettingsPage() {
  const { user } = useAuth();
  const { language, setLanguage } = useLanguage();

  const [dietary, setDietary] = useState('All');
  const [maxBudget, setMaxBudget] = useState('');
  const [defaultServings, setDefaultServings] = useState(2);
  const [catalog, setCatalog] = useState([]);
  const [message, setMessage] = useState('');

  useEffect(() => {
    preferenceAPI
      .get()
      .then((res) => {
        setDietary(res.data.dietary_preference || 'All');
        setMaxBudget(res.data.max_budget_inr ?? '');
        setDefaultServings(res.data.default_servings || 2);
        if (res.data.language) setLanguage(res.data.language);
      })
      .catch(() => {});

    ingredientAPI
      .getCatalog()
      .then((res) => setCatalog((res.data || []).slice(0, 15)))
      .catch(() => {});
  }, []);

  const savePrefs = async (e) => {
    e.preventDefault();
    try {
      await preferenceAPI.update({
        language,
        dietary_preference: dietary,
        max_budget_inr: maxBudget !== '' ? Number(maxBudget) : null,
        default_servings: Number(defaultServings) || 2,
      });
      setMessage('Preferences saved successfully.');
    } catch {
      setMessage('Failed to save preferences.');
    }
  };

  const updateIngredientPrice = async (id, price) => {
    try {
      await ingredientAPI.updatePrice(id, Number(price));
      setMessage('Estimated ingredient price updated.');
    } catch {
      setMessage('Could not update price.');
    }
  };

  return (
    <DashboardLayout title="Settings & Preferences">
      {message && <div className="alert-banner alert-info" style={{ marginBottom: '1rem' }}>{message}</div>}

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '1.5rem', marginBottom: '1.5rem' }}>
        {/* Profile Card */}
        <div className="card">
          <h2 style={{ fontSize: '1.25rem', marginBottom: '0.75rem' }}>User Profile</h2>
          <p style={{ marginBottom: '0.35rem' }}><strong>Name:</strong> {user?.full_name}</p>
          <p style={{ marginBottom: '0.35rem' }}><strong>Email:</strong> {user?.email}</p>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
            Account secured with bcrypt hashing and JWT authentication.
          </p>
        </div>

        {/* Preferences Form */}
        <div className="card">
          <h2 style={{ fontSize: '1.25rem', marginBottom: '0.85rem' }}>Kitchen Preferences</h2>
          <form onSubmit={savePrefs} style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
            <div>
              <label style={{ fontSize: '0.82rem', fontWeight: 600 }}>Language (English / ಕನ್ನಡ)</label>
              <select className="select-field" value={language} onChange={(e) => setLanguage(e.target.value)}>
                <option value="en">English</option>
                <option value="kn">ಕನ್ನಡ (Kannada)</option>
              </select>
            </div>

            <div>
              <label style={{ fontSize: '0.82rem', fontWeight: 600 }}>Dietary Preference</label>
              <select className="select-field" value={dietary} onChange={(e) => setDietary(e.target.value)}>
                <option value="All">All</option>
                <option value="Vegetarian">Vegetarian</option>
                <option value="Vegan">Vegan</option>
                <option value="Non-Vegetarian">Non-Vegetarian</option>
              </select>
            </div>

            <div>
              <label style={{ fontSize: '0.82rem', fontWeight: 600 }}>Preferred Max Budget (₹ Est.)</label>
              <input
                type="number"
                min="0"
                className="input-field"
                placeholder="e.g. 100"
                value={maxBudget}
                onChange={(e) => setMaxBudget(e.target.value)}
              />
            </div>

            <div>
              <label style={{ fontSize: '0.82rem', fontWeight: 600 }}>Default Servings</label>
              <input
                type="number"
                min="1"
                max="20"
                className="input-field"
                value={defaultServings}
                onChange={(e) => setDefaultServings(e.target.value)}
              />
            </div>

            <button type="submit" className="btn btn-primary">
              <Save size={16} /> Save Preferences
            </button>
          </form>
        </div>
      </div>

      {/* Editable Estimated Ingredient Prices */}
      <div className="card">
        <h2 style={{ fontSize: '1.25rem', marginBottom: '0.35rem' }}>Editable Estimated Ingredient Prices</h2>
        <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginBottom: '1rem' }}>
          Costs across SMART KITCHEN are estimates. Customize local prices below for more accurate budget & shopping calculations.
        </p>
        <div className="data-table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Ingredient</th>
                <th>Kannada</th>
                <th>Basis</th>
                <th>Estimated Price (₹)</th>
              </tr>
            </thead>
            <tbody>
              {catalog.map((ing) => (
                <tr key={ing.id}>
                  <td><strong>{ing.name}</strong></td>
                  <td>{ing.kannada_name || '—'}</td>
                  <td>per {ing.price_basis_quantity} {ing.price_basis_unit}</td>
                  <td>
                    <input
                      type="number"
                      min="1"
                      step="any"
                      className="input-field"
                      style={{ width: '110px', padding: '0.35rem 0.6rem' }}
                      defaultValue={ing.estimated_price_inr}
                      onBlur={(e) => {
                        const val = Number(e.target.value);
                        if (val > 0 && val !== ing.estimated_price_inr) {
                          updateIngredientPrice(ing.id, val);
                        }
                      }}
                    />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </DashboardLayout>
  );
}
