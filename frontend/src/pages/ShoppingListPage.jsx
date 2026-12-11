import React, { useEffect, useState } from 'react';
import { CheckCircle2, Circle, Plus, ShoppingCart, Trash2 } from 'lucide-react';
import DashboardLayout from '../components/DashboardLayout';
import { shoppingAPI } from '../services/api';
import { SUPPORTED_UNITS } from '../utils/helpers';

export default function ShoppingListPage() {
  const [listData, setListData] = useState(null);
  const [name, setName] = useState('');
  const [quantity, setQuantity] = useState('1');
  const [unit, setUnit] = useState('pieces');
  const [estPrice, setEstPrice] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadList = async () => {
    setLoading(true);
    try {
      const res = await shoppingAPI.get();
      setListData(res.data);
    } catch {
      setError('Failed to load shopping list.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadList();
  }, []);

  const handleAdd = async (e) => {
    e.preventDefault();
    if (!name.trim()) return;
    try {
      const res = await shoppingAPI.add({
        ingredient_name: name.trim(),
        quantity: Number(quantity) || 1,
        unit,
        estimated_price_inr: estPrice !== '' ? Number(estPrice) : null,
      });
      setListData(res.data.shopping_list);
      setName('');
      setQuantity('1');
      setEstPrice('');
    } catch (err) {
      setError(err?.response?.data?.detail || 'Could not add item.');
    }
  };

  const handleUpdate = async (itemId, patch) => {
    const res = await shoppingAPI.update(itemId, patch);
    setListData(res.data);
  };

  const handleDelete = async (itemId) => {
    const res = await shoppingAPI.remove(itemId);
    setListData(res.data);
  };

  return (
    <DashboardLayout title="Shopping List">
      {error && <div className="alert-banner alert-error" style={{ marginBottom: '1rem' }}>{error}</div>}

      {/* Cost Summary */}
      <div className="stats-grid">
        <div className="card">
          <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>Total Items</span>
          <div style={{ fontSize: '1.85rem', fontWeight: 800, color: 'var(--text-dark)' }}>
            {listData?.total_items ?? 0}
          </div>
        </div>
        <div className="card">
          <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>Purchased</span>
          <div style={{ fontSize: '1.85rem', fontWeight: 800, color: 'var(--primary)' }}>
            {listData?.purchased_count ?? 0}
          </div>
        </div>
        <div className="card">
          <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>Estimated Total Cost</span>
          <div style={{ fontSize: '1.85rem', fontWeight: 800, color: 'var(--accent)' }}>
            ₹{Math.round(listData?.estimated_total_cost_inr ?? 0)}
          </div>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Estimated market prices</span>
        </div>
        <div className="card">
          <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>Remaining to Buy</span>
          <div style={{ fontSize: '1.85rem', fontWeight: 800, color: 'var(--text-dark)' }}>
            ₹{Math.round(listData?.estimated_remaining_cost_inr ?? 0)}
          </div>
        </div>
      </div>

      {/* Add Item Form */}
      <div className="card" style={{ marginBottom: '1.5rem' }}>
        <h3 style={{ fontSize: '1.1rem', marginBottom: '0.85rem' }}>Add Shopping Item</h3>
        <form onSubmit={handleAdd} style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))', gap: '0.75rem' }}>
          <input
            type="text"
            required
            className="input-field"
            placeholder="Ingredient name (e.g., Carrot)"
            value={name}
            onChange={(e) => setName(e.target.value)}
          />
          <input
            type="number"
            min="0.1"
            step="any"
            required
            className="input-field"
            placeholder="Quantity"
            value={quantity}
            onChange={(e) => setQuantity(e.target.value)}
          />
          <select className="select-field" value={unit} onChange={(e) => setUnit(e.target.value)}>
            {SUPPORTED_UNITS.map((u) => (
              <option key={u} value={u}>{u}</option>
            ))}
          </select>
          <input
            type="number"
            min="0"
            step="any"
            className="input-field"
            placeholder="Est. Price ₹ (optional)"
            value={estPrice}
            onChange={(e) => setEstPrice(e.target.value)}
          />
          <button type="submit" className="btn btn-primary">
            <Plus size={16} /> Add Item
          </button>
        </form>
      </div>

      {/* Items Table */}
      <div className="data-table-wrap">
        <table className="data-table">
          <thead>
            <tr>
              <th>Status</th>
              <th>Item</th>
              <th>Quantity</th>
              <th>Unit</th>
              <th>Est. Price (₹)</th>
              <th>Remove</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr><td colSpan={6}>Loading shopping list...</td></tr>
            ) : !listData?.items?.length ? (
              <tr>
                <td colSpan={6} style={{ color: 'var(--text-muted)' }}>
                  <ShoppingCart size={16} style={{ verticalAlign: 'middle', marginRight: '0.4rem' }} />
                  Your shopping list is empty. Add missing ingredients from any Recipe Details page or add manually above.
                </td>
              </tr>
            ) : (
              listData.items.map((item) => (
                <tr key={item.id} style={{ opacity: item.is_purchased ? 0.6 : 1 }}>
                  <td>
                    <button
                      type="button"
                      className="btn btn-outline btn-sm"
                      onClick={() => handleUpdate(item.id, { is_purchased: !item.is_purchased })}
                    >
                      {item.is_purchased ? <CheckCircle2 size={16} color="var(--primary)" /> : <Circle size={16} />}
                      {item.is_purchased ? 'Purchased' : 'Pending'}
                    </button>
                  </td>
                  <td>
                    <strong style={{ textDecoration: item.is_purchased ? 'line-through' : 'none' }}>
                      {item.ingredient_name}
                    </strong>
                  </td>
                  <td>
                    <input
                      type="number"
                      min="0.1"
                      step="any"
                      className="input-field"
                      style={{ width: '90px', padding: '0.35rem 0.55rem' }}
                      defaultValue={item.quantity}
                      onBlur={(e) => {
                        const val = Number(e.target.value);
                        if (val > 0 && val !== item.quantity) {
                          handleUpdate(item.id, { quantity: val });
                        }
                      }}
                    />
                  </td>
                  <td>{item.unit}</td>
                  <td>~₹{Math.round(item.estimated_price_inr)}</td>
                  <td>
                    <button type="button" className="btn btn-danger-outline btn-sm" onClick={() => handleDelete(item.id)}>
                      <Trash2 size={14} />
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </DashboardLayout>
  );
}
