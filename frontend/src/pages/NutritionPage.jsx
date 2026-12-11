import React, { useEffect, useState } from 'react';
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import DashboardLayout from '../components/DashboardLayout';
import { recipeAPI } from '../services/api';

export default function NutritionPage() {
  const [recipes, setRecipes] = useState([]);
  const [selectedId, setSelectedId] = useState('');

  useEffect(() => {
    recipeAPI
      .list({ sort_by: 'most_popular' })
      .then((res) => {
        const list = res.data?.recipes || [];
        setRecipes(list);
        if (list.length > 0) setSelectedId(String(list[0].id));
      })
      .catch(() => setRecipes([]));
  }, []);

  const activeRecipe = recipes.find((r) => String(r.id) === selectedId);
  const chartData = recipes.slice(0, 8).map((r) => ({
    name: r.name.length > 14 ? `${r.name.slice(0, 12)}…` : r.name,
    Calories: r.calories_per_serving,
    Protein: r.protein_g,
    Carbs: r.carbs_g,
    Fat: r.fat_g,
    Fibre: r.fibre_g,
  }));

  return (
    <DashboardLayout title="Nutrition Estimates">
      <div className="alert-banner alert-info" style={{ marginBottom: '1.25rem' }}>
        <span>
          <strong>Nutrition Estimate Notice:</strong> All Calories, Protein, Carbohydrates, Fat, and Fibre figures below are approximate per-serving estimates derived from standard ingredient composition tables.
        </span>
      </div>

      {/* Selected Recipe Inspector */}
      <div className="card" style={{ marginBottom: '1.5rem' }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: '1rem', marginBottom: '1rem' }}>
          <h2 style={{ fontSize: '1.3rem' }}>Recipe Nutrition Breakdown (Per Serving)</h2>
          <select
            className="select-field"
            style={{ maxWidth: '300px' }}
            value={selectedId}
            onChange={(e) => setSelectedId(e.target.value)}
          >
            {recipes.map((r) => (
              <option key={r.id} value={r.id}>{r.name} ({r.cuisine})</option>
            ))}
          </select>
        </div>

        {activeRecipe && (
          <div className="stats-grid" style={{ marginBottom: 0 }}>
            <div className="card" style={{ background: 'var(--bg)' }}>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Calories (Est.)</span>
              <div style={{ fontSize: '1.65rem', fontWeight: 800 }}>{activeRecipe.calories_per_serving} kcal</div>
            </div>
            <div className="card" style={{ background: 'var(--bg)' }}>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Protein (Est.)</span>
              <div style={{ fontSize: '1.65rem', fontWeight: 800, color: 'var(--primary)' }}>{activeRecipe.protein_g} g</div>
            </div>
            <div className="card" style={{ background: 'var(--bg)' }}>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Carbohydrates (Est.)</span>
              <div style={{ fontSize: '1.65rem', fontWeight: 800, color: 'var(--accent)' }}>{activeRecipe.carbs_g} g</div>
            </div>
            <div className="card" style={{ background: 'var(--bg)' }}>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Fat (Est.)</span>
              <div style={{ fontSize: '1.65rem', fontWeight: 800 }}>{activeRecipe.fat_g} g</div>
            </div>
            <div className="card" style={{ background: 'var(--bg)' }}>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Fibre (Est.)</span>
              <div style={{ fontSize: '1.65rem', fontWeight: 800, color: 'var(--primary-dark)' }}>{activeRecipe.fibre_g} g</div>
            </div>
          </div>
        )}
      </div>

      {/* Macros Comparison Chart */}
      <div className="card">
        <h3 style={{ fontSize: '1.15rem', marginBottom: '1rem' }}>Macronutrient Comparison Across Popular Dishes (g / serving)</h3>
        <div style={{ width: '100%', height: '330px' }}>
          <ResponsiveContainer>
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#E2EAE4" />
              <XAxis dataKey="name" tick={{ fontSize: 12 }} />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="Protein" fill="#1B7F4B" radius={[4, 4, 0, 0]} />
              <Bar dataKey="Carbs" fill="#F48C3B" radius={[4, 4, 0, 0]} />
              <Bar dataKey="Fat" fill="#64748B" radius={[4, 4, 0, 0]} />
              <Bar dataKey="Fibre" fill="#3B82F6" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </DashboardLayout>
  );
}
