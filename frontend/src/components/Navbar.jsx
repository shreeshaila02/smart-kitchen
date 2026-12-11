import React from 'react';
import { Link, NavLink, useNavigate } from 'react-router-dom';
import { ChefHat, Globe, LayoutDashboard, LogOut } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';

export default function Navbar() {
  const { user, isAuthenticated, logout } = useAuth();
  const { language, toggleLanguage, t } = useLanguage();
  const navigate = useNavigate();

  return (
    <header className="navbar">
      <div className="navbar-inner">
        <Link to="/" className="brand-logo">
          <span className="brand-badge">
            <ChefHat size={20} />
          </span>
          <span>{t.brandName}</span>
        </Link>

        <nav className="nav-links">
          <NavLink to="/" end>{t.nav.home}</NavLink>
          <NavLink to="/explore">{t.nav.explore}</NavLink>
          <NavLink to="/how-it-works">{t.nav.howItWorks}</NavLink>
          <NavLink to="/about">{t.nav.about}</NavLink>
        </nav>

        <div className="nav-actions">
          <button
            type="button"
            className="btn btn-outline btn-sm"
            onClick={toggleLanguage}
            title="Switch English / Kannada"
          >
            <Globe size={15} />
            {language === 'en' ? 'ಕನ್ನಡ' : 'English'}
          </button>

          {isAuthenticated ? (
            <>
              <Link to="/dashboard" className="btn btn-primary btn-sm">
                <LayoutDashboard size={15} />
                {user?.full_name?.split(' ')[0] || t.nav.dashboard}
              </Link>
              <button
                type="button"
                className="btn btn-outline btn-sm"
                onClick={() => {
                  logout();
                  navigate('/');
                }}
              >
                <LogOut size={15} />
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="btn btn-outline btn-sm">{t.nav.login}</Link>
              <Link to="/register" className="btn btn-primary btn-sm">{t.nav.signup}</Link>
            </>
          )}
        </div>
      </div>
    </header>
  );
}
