import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Heart } from 'lucide-react';
import DashboardLayout from '../components/DashboardLayout';
import RecipeCard from '../components/RecipeCard';
import { favouriteAPI } from '../services/api';

export default function FavouritesPage() {
  const [favourites, setFavourites] = useState([]);
  const [loading, setLoading] = useState(true);

  const loadFavs = () => {
    setLoading(true);
    favouriteAPI
      .list()
      .then((res) => setFavourites(res.data || []))
      .catch(() => setFavourites([]))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadFavs();
  }, []);

  return (
    <DashboardLayout title="Favourite Recipes">
      <div style={{ marginBottom: '1.25rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h2 style={{ fontSize: '1.4rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <Heart size={20} color="#e11d48" fill="#e11d48" /> Your Saved Favourites ({favourites.length})
        </h2>
        <Link to="/explore" className="btn btn-outline btn-sm">Browse More Recipes</Link>
      </div>

      {loading ? (
        <p style={{ color: 'var(--text-muted)' }}>Loading favourites...</p>
      ) : favourites.length === 0 ? (
        <div className="card" style={{ color: 'var(--text-muted)' }}>
          You haven't saved any favourite recipes yet. Click the heart icon on any recipe card to save it here!
        </div>
      ) : (
        <div className="recipes-grid">
          {favourites.map((fav) => (
            <RecipeCard key={fav.id} recipe={fav.recipe} showMatch={false} />
          ))}
        </div>
      )}
    </DashboardLayout>
  );
}
