import React from 'react';
import { Link } from 'react-router-dom';
import Navbar from '../components/Navbar';

export default function AboutPage() {
  return (
    <div className="app-shell">
      <Navbar />
      <main className="page-content" style={{ maxWidth: '920px' }}>
        <div className="card" style={{ padding: '2rem' }}>
          <span className="pill pill-cream" style={{ marginBottom: '0.75rem' }}>About SMART KITCHEN</span>
          <h1 style={{ fontSize: '2rem', marginBottom: '0.85rem' }}>
            Cooking Smarter, Reducing Food Waste, Celebrating Indian Kitchens
          </h1>
          <p style={{ color: 'var(--text-muted)', marginBottom: '1rem' }}>
            SMART KITCHEN is an AI-powered ingredient-to-recipe recommendation and smart cooking assistant built with
            React, FastAPI, MySQL, OpenCV, and YOLO object detection.
          </p>
          <p style={{ color: 'var(--text-muted)', marginBottom: '1.35rem' }}>
            Whether you want traditional Karnataka dishes like Bisi Bele Bath, Ragi Mudde, Akki Rotti, and Neer Dosa,
            South Indian staples like Idli and Tomato Rice, or North Indian classics like Paneer Curry and Chole,
            SMART KITCHEN calculates exact scaled quantities, tracks pantry expiry dates, estimates costs in INR, and
            supports both English and Kannada (ಕನ್ನಡ).
          </p>
          <div style={{ display: 'flex', gap: '0.75rem', flexWrap: 'wrap' }}>
            <Link to="/what-can-i-make" className="btn btn-primary">Find Recipes Now</Link>
            <Link to="/explore" className="btn btn-outline">Browse Recipe Catalog</Link>
          </div>
        </div>
      </main>
    </div>
  );
}
