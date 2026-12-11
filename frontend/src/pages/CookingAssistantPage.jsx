import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Bot, Send, User } from 'lucide-react';
import DashboardLayout from '../components/DashboardLayout';
import { useIngredients } from '../context/IngredientContext';
import { aiAPI } from '../services/api';

const SAMPLE_PROMPTS = [
  'What can I cook today?',
  'What can I prepare using rice and potatoes?',
  'Suggest Karnataka breakfast',
  'Suggest dinner under ₹100',
  'What can I cook in 15 minutes?',
  'What can I cook without vegetables?',
  'How much rice is needed for five people?',
  'Suggest a recipe using leftover rice',
];

export default function CookingAssistantPage() {
  const { selectedIngredients } = useIngredients();
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      text: 'Namaskara! Ask me anything about what to cook today, Karnataka or Indian dishes, budget meals under ₹100, or quantity scaling for guests.',
      recipes: [],
    },
  ]);
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);

  const sendQuery = async (text) => {
    const clean = (text || input).trim();
    if (!clean) return;
    setMessages((prev) => [...prev, { role: 'user', text: clean }]);
    setInput('');
    setSending(true);
    try {
      const res = await aiAPI.chatAssistant(clean, selectedIngredients);
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: res.data.reply,
          recipes: res.data.suggested_recipes || [],
        },
      ]);
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: 'Sorry, I could not connect to the cooking assistant backend right now.',
          recipes: [],
        },
      ]);
    } finally {
      setSending(false);
    }
  };

  return (
    <DashboardLayout title="AI Cooking Assistant">
      <div className="card" style={{ marginBottom: '1rem' }}>
        <div style={{ fontSize: '0.84rem', fontWeight: 700, color: 'var(--text-dark)', marginBottom: '0.5rem' }}>
          Try asking:
        </div>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.45rem' }}>
          {SAMPLE_PROMPTS.map((prompt) => (
            <button
              key={prompt}
              type="button"
              className="btn btn-secondary btn-sm"
              onClick={() => sendQuery(prompt)}
            >
              {prompt}
            </button>
          ))}
        </div>
      </div>

      {/* Chat Stream */}
      <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem', minHeight: '420px', maxHeight: '600px', overflowY: 'auto', marginBottom: '1rem' }}>
        {messages.map((msg, idx) => (
          <div
            key={idx}
            style={{
              alignSelf: msg.role === 'user' ? 'flex-end' : 'flex-start',
              maxWidth: '82%',
              background: msg.role === 'user' ? 'var(--primary)' : 'var(--secondary)',
              color: msg.role === 'user' ? '#fff' : 'var(--text-charcoal)',
              padding: '0.95rem 1.15rem',
              borderRadius: '16px',
              border: msg.role === 'user' ? 'none' : '1px solid #eadcc4',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', fontSize: '0.78rem', fontWeight: 700, marginBottom: '0.35rem', opacity: 0.85 }}>
              {msg.role === 'user' ? <User size={14} /> : <Bot size={14} />}
              {msg.role === 'user' ? 'You' : 'SMART KITCHEN Assistant'}
            </div>
            <div style={{ whiteSpace: 'pre-line', fontSize: '0.94rem' }}>{msg.text}</div>

            {msg.recipes?.length > 0 && (
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem', marginTop: '0.75rem' }}>
                {msg.recipes.map((r) => (
                  <Link key={r.id} to={`/recipes/${r.id}`} className="btn btn-outline btn-sm">
                    View {r.name}
                  </Link>
                ))}
              </div>
            )}
          </div>
        ))}
        {sending && <p style={{ color: 'var(--text-muted)', fontSize: '0.88rem' }}>Thinking...</p>}
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          sendQuery();
        }}
        style={{ display: 'flex', gap: '0.65rem' }}
      >
        <input
          type="text"
          className="input-field"
          placeholder="Ask about recipes, budget meals, or ingredient quantities..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
        />
        <button type="submit" className="btn btn-primary" disabled={sending}>
          <Send size={17} /> Send
        </button>
      </form>
    </DashboardLayout>
  );
}
