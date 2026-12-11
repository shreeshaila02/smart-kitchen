import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Globe, LogOut, Menu, User } from 'lucide-react';
import Sidebar from './Sidebar';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';

export default function DashboardLayout({ title, children }) {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const { user, isAuthenticated, logout } = useAuth();
  const { language, toggleLanguage, t } = useLanguage();
  const navigate = useNavigate();

  return (
    <div className="dashboard-shell">
      <Sidebar isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />

      <div className="dashboard-main">
        <header className="topbar">
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            <button
              type="button"
              className="btn btn-outline btn-sm mobile-menu-btn"
              onClick={() => setSidebarOpen(true)}
            >
              <Menu size={18} />
            </button>
            <h2 style={{ fontSize: '1.15rem' }}>{title || t.brandName}</h2>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
            <button
              type="button"
              className="btn btn-outline btn-sm"
              onClick={toggleLanguage}
            >
              <Globe size={15} />
              {language === 'en' ? 'ಕನ್ನಡ' : 'EN'}
            </button>

            {isAuthenticated ? (
              <>
                <span className="pill pill-green">
                  <User size={14} />
                  {user?.full_name}
                </span>
                <button
                  type="button"
                  className="btn btn-outline btn-sm"
                  onClick={() => {
                    logout();
                    navigate('/');
                  }}
                >
                  <LogOut size={15} />
                  {t.nav.logout}
                </button>
              </>
            ) : (
              <>
                <Link to="/login" className="btn btn-outline btn-sm">{t.nav.login}</Link>
                <Link to="/register" className="btn btn-primary btn-sm">{t.nav.signup}</Link>
              </>
            )}
          </div>
        </header>

        <main className="page-content">{children}</main>
      </div>
    </div>
  );
}
