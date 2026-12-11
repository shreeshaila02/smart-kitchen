import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Camera, Mic, MicOff, Plus, Search, Sparkles, Upload, X } from 'lucide-react';
import { ingredientAPI } from '../services/api';
import { useIngredients } from '../context/IngredientContext';
import { useLanguage } from '../context/LanguageContext';
import { useDebounce } from '../hooks/useDebounce';

const QUICK_PICKS = ['Rice', 'Tomato', 'Onion', 'Potato', 'Egg', 'Green Chilli', 'Paneer', 'Toor Dal'];

export default function IngredientInputWidget({ onSubmit, compact = false }) {
  const { selectedIngredients, addIngredient, removeIngredient, clearIngredients } = useIngredients();
  const { language, t } = useLanguage();
  const navigate = useNavigate();

  const [query, setQuery] = useState('');
  const [suggestions, setSuggestions] = useState([]);
  const [showDropdown, setShowDropdown] = useState(false);
  const [listening, setListening] = useState(false);
  const [voiceMessage, setVoiceMessage] = useState('');
  const debouncedQuery = useDebounce(query, 200);

  const SpeechRecognition =
    typeof window !== 'undefined' ? window.SpeechRecognition || window.webkitSpeechRecognition : null;

  useEffect(() => {
    if (!debouncedQuery.trim()) {
      setSuggestions([]);
      return;
    }
    ingredientAPI
      .getCatalog({ search: debouncedQuery.trim() })
      .then((res) => setSuggestions((res.data || []).slice(0, 8)))
      .catch(() => setSuggestions([]));
  }, [debouncedQuery]);

  const handleAdd = (val) => {
    const clean = (val || query).trim();
    if (!clean) return;
    addIngredient(clean);
    setQuery('');
    setSuggestions([]);
    setShowDropdown(false);
  };

  const handleVoiceInput = () => {
    if (!SpeechRecognition) {
      setVoiceMessage('Voice input is not supported in this browser.');
      return;
    }
    setVoiceMessage('');
    const recognition = new SpeechRecognition();
    recognition.lang = language === 'kn' ? 'kn-IN' : 'en-IN';
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    setListening(true);
    recognition.onresult = (event) => {
      const spoken = event.results?.[0]?.[0]?.transcript || '';
      const parts = spoken
        .split(/,|and|ಮತ್ತು|\s{2,}/i)
        .map((s) => s.trim())
        .filter(Boolean);
      if (parts.length > 1) {
        parts.forEach((p) => addIngredient(p));
      } else if (spoken.trim()) {
        addIngredient(spoken.trim());
      }
      setVoiceMessage(`Heard: "${spoken}"`);
    };
    recognition.onerror = () => {
      setVoiceMessage('Could not capture voice input. Please try typing or uploading a photo.');
    };
    recognition.onend = () => setListening(false);
    recognition.start();
  };

  const handleFindRecipes = () => {
    if (onSubmit) {
      onSubmit(selectedIngredients);
    } else {
      navigate('/what-can-i-make');
    }
  };

  return (
    <div className="ingredient-entry-card">
      <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: '0.75rem', marginBottom: '1rem' }}>
        <div>
          <h2 style={{ fontSize: compact ? '1.25rem' : '1.55rem' }}>{t.hero.entryHeading}</h2>
          <p style={{ fontSize: '0.9rem', color: 'var(--text-muted)' }}>
            Add ingredients in English or Kannada (e.g., Rice, Tomato, ಟೊಮೇಟೊ) — quantities are optional.
          </p>
        </div>

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
          <button
            type="button"
            className="btn btn-secondary btn-sm"
            onClick={() => navigate('/scan')}
          >
            <Upload size={15} />
            {t.hero.uploadPhoto}
          </button>
          <button
            type="button"
            className="btn btn-secondary btn-sm"
            onClick={() => navigate('/scan?mode=camera')}
          >
            <Camera size={15} />
            {t.hero.capturePhoto}
          </button>
          {SpeechRecognition && (
            <button
              type="button"
              className={`btn btn-sm ${listening ? 'btn-accent' : 'btn-outline'}`}
              onClick={handleVoiceInput}
            >
              {listening ? <MicOff size={15} /> : <Mic size={15} />}
              {listening ? 'Listening...' : t.hero.voiceInput}
            </button>
          )}
        </div>
      </div>

      {/* Search & Add Input */}
      <div style={{ display: 'flex', gap: '0.65rem', alignItems: 'stretch' }}>
        <div className="autocomplete-wrap">
          <div style={{ position: 'relative' }}>
            <Search
              size={18}
              style={{ position: 'absolute', left: '0.9rem', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }}
            />
            <input
              type="text"
              className="input-field"
              style={{ paddingLeft: '2.55rem' }}
              placeholder={t.hero.searchPlaceholder}
              value={query}
              onFocus={() => setShowDropdown(true)}
              onBlur={() => setTimeout(() => setShowDropdown(false), 180)}
              onChange={(e) => {
                setQuery(e.target.value);
                setShowDropdown(true);
              }}
              onKeyDown={(e) => {
                if (e.key === 'Enter') {
                  e.preventDefault();
                  handleAdd();
                }
              }}
            />
          </div>

          {showDropdown && suggestions.length > 0 && (
            <div className="autocomplete-dropdown">
              {suggestions.map((item) => (
                <button
                  key={item.id}
                  type="button"
                  className="autocomplete-item"
                  onMouseDown={() => handleAdd(item.name)}
                >
                  <span>
                    <strong>{item.name}</strong>
                    {item.kannada_name ? (
                      <span style={{ marginLeft: '0.5rem', color: 'var(--text-muted)', fontSize: '0.84rem' }}>
                        ({item.kannada_name})
                      </span>
                    ) : null}
                  </span>
                  <span className="pill pill-cream">{item.category}</span>
                </button>
              ))}
            </div>
          )}
        </div>

        <button type="button" className="btn btn-primary" onClick={() => handleAdd()}>
          <Plus size={18} />
          {t.hero.addBtn}
        </button>
      </div>

      {voiceMessage && (
        <p style={{ marginTop: '0.5rem', fontSize: '0.84rem', color: 'var(--primary-dark)' }}>{voiceMessage}</p>
      )}

      {/* Quick Suggestions */}
      <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: '0.45rem', marginTop: '0.75rem' }}>
        <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)', fontWeight: 600 }}>Quick add:</span>
        {QUICK_PICKS.map((pick) => {
          const added = selectedIngredients.some((s) => s.toLowerCase() === pick.toLowerCase());
          return (
            <button
              key={pick}
              type="button"
              className="btn btn-outline btn-sm"
              style={{
                padding: '0.24rem 0.65rem',
                fontSize: '0.78rem',
                opacity: added ? 0.5 : 1,
              }}
              disabled={added}
              onClick={() => addIngredient(pick)}
            >
              + {pick}
            </button>
          );
        })}
      </div>

      {/* Removable Ingredient Tags */}
      <div className="tag-list">
        {selectedIngredients.length === 0 ? (
          <span style={{ fontSize: '0.88rem', color: 'var(--text-muted)' }}>
            No ingredients selected yet. Add ingredients above or scan a photo.
          </span>
        ) : (
          selectedIngredients.map((ing) => (
            <span key={ing} className="ingredient-tag">
              {ing}
              <button
                type="button"
                aria-label={`Remove ${ing}`}
                onClick={() => removeIngredient(ing)}
              >
                <X size={14} />
              </button>
            </span>
          ))
        )}
        {selectedIngredients.length > 0 && (
          <button
            type="button"
            className="btn btn-outline btn-sm"
            style={{ borderRadius: '999px', padding: '0.3rem 0.75rem', fontSize: '0.78rem' }}
            onClick={clearIngredients}
          >
            Clear all
          </button>
        )}
      </div>

      {/* Main CTA */}
      <div style={{ marginTop: '1rem', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '0.55rem' }}>
        <button
          type="button"
          className="btn btn-primary btn-lg"
          style={{ width: '100%', maxWidth: '460px', fontSize: '1.08rem', letterSpacing: '0.02em' }}
          onClick={handleFindRecipes}
        >
          <Sparkles size={20} />
          {t.hero.whatCanIMake}
        </button>
        <p style={{ fontSize: '0.88rem', color: 'var(--text-muted)', textAlign: 'center' }}>
          {t.hero.belowCta}
        </p>
      </div>
    </div>
  );
}
