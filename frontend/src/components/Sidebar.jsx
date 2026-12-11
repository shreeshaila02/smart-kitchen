import React from 'react';
import { Link, NavLink } from 'react-router-dom';
import {
  Activity,
  Bot,
  CalendarDays,
  Camera,
  ChefHat,
  Compass,
  Heart,
  LayoutDashboard,
  Refrigerator,
  Settings,
  ShoppingCart,
  Sparkles,
  X,
} from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';

export default function Sidebar({ isOpen, onClose }) {
  const { t } = useLanguage();

  const items = [
    { to: '/dashboard', label: t.sidebar.dashboard, icon: LayoutDashboard },
    { to: '/what-can-i-make', label: t.sidebar.whatCanIMake, icon: Sparkles },
    { to: '/explore', label: t.sidebar.explore, icon: Compass },
    { to: '/ingredients', label: t.sidebar.ingredients, icon: Refrigerator },
    { to: '/scan', label: t.sidebar.scan, icon: Camera },
    { to: '/assistant', label: t.sidebar.assistant, icon: Bot },
    { to: '/meal-planner', label: t.sidebar.mealPlanner, icon: CalendarDays },
    { to: '/shopping-list', label: t.sidebar.shoppingList, icon: ShoppingCart },
    { to: '/favourites', label: t.sidebar.favourites, icon: Heart },
    { to: '/nutrition', label: t.sidebar.nutrition, icon: Activity },
    { to: '/settings', label: t.sidebar.settings, icon: Settings },
  ];

  return (
    <aside className={`sidebar ${isOpen ? 'open' : ''}`}>
      <div>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0.25rem 0.5rem' }}>
          <Link to="/" className="brand-logo" onClick={onClose}>
            <span className="brand-badge">
              <ChefHat size={20} />
            </span>
            <span style={{ fontSize: '1.05rem' }}>{t.brandName}</span>
          </Link>
          <button
            type="button"
            className="btn btn-outline btn-sm mobile-menu-btn"
            onClick={onClose}
            aria-label="Close menu"
          >
            <X size={16} />
          </button>
        </div>

        <nav className="sidebar-nav">
          {items.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
                onClick={onClose}
              >
                <Icon size={18} />
                <span>{item.label}</span>
              </NavLink>
            );
          })}
        </nav>
      </div>

      <div style={{ marginTop: '1.5rem', padding: '0.9rem', borderRadius: '14px', background: 'var(--secondary)', border: '1px solid #eadcc4', fontSize: '0.8rem' }}>
        <strong style={{ color: 'var(--text-dark)', display: 'block', marginBottom: '0.25rem' }}>
          Zero Food Waste Tip
        </strong>
        <span style={{ color: 'var(--text-muted)' }}>
          Track expiry dates in My Ingredients to prioritize soon-to-expire items in recommendations.
        </span>
      </div>
    </aside>
  );
}
