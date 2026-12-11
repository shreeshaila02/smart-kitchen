import React from 'react';
import { Link } from 'react-router-dom';
import { Camera, CheckCircle2, ChefHat, ShoppingCart, Sparkles } from 'lucide-react';
import Navbar from '../components/Navbar';

export default function HowItWorksPage() {
  const steps = [
    {
      icon: Sparkles,
      title: '1. Enter or Scan Your Ingredients',
      desc: 'Type ingredients in English or Kannada, speak via browser voice input, or upload a photo for YOLO detection.',
    },
    {
      icon: CheckCircle2,
      title: '2. Smart Recipe Matching (Sections A, B & C)',
      desc: 'Our Python matching engine normalizes aliases, separates essential vs optional items, and prioritizes expiring food.',
    },
    {
      icon: ChefHat,
      title: '3. Scale Quantities & Cook Step-by-Step',
      desc: 'Adjust serving sizes (2, 4, 6+ people), inspect Green/Orange/Red pantry readiness, and use guided cooking mode.',
    },
    {
      icon: ShoppingCart,
      title: '4. Auto Shopping Lists & Weekly Meal Plans',
      desc: 'Send missing items directly to your shopping list with estimated INR costs and plan Monday–Sunday meals.',
    },
  ];

  return (
    <div className="app-shell">
      <Navbar />
      <main className="page-content" style={{ maxWidth: '1040px' }}>
        <div style={{ textAlign: 'center', marginBottom: '2.25rem' }}>
          <span className="pill pill-green" style={{ marginBottom: '0.5rem' }}>Workflow</span>
          <h1 style={{ fontSize: '2.1rem', marginBottom: '0.5rem' }}>How SMART KITCHEN Works</h1>
          <p style={{ color: 'var(--text-muted)', maxWidth: '640px', margin: '0 auto' }}>
            From whatever is in your fridge today to a stress-free, zero-waste home-cooked meal.
          </p>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(230px, 1fr))', gap: '1.25rem', marginBottom: '2rem' }}>
          {steps.map((s) => {
            const Icon = s.icon;
            return (
              <div key={s.title} className="card card-hover">
                <Icon size={28} color="var(--primary)" style={{ marginBottom: '0.75rem' }} />
                <h3 style={{ fontSize: '1.08rem', marginBottom: '0.45rem' }}>{s.title}</h3>
                <p style={{ fontSize: '0.9rem', color: 'var(--text-muted)' }}>{s.desc}</p>
              </div>
            );
          })}
        </div>

        <div style={{ textAlign: 'center' }}>
          <Link to="/what-can-i-make" className="btn btn-primary btn-lg">
            Try "What Can I Make?" Now
          </Link>
        </div>
      </main>
    </div>
  );
}
