import React, { useEffect, useRef, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { AlertTriangle, Camera, CheckCircle2, Plus, Sparkles, Trash2, Upload, X } from 'lucide-react';
import DashboardLayout from '../components/DashboardLayout';
import { useIngredients } from '../context/IngredientContext';
import { aiAPI } from '../services/api';

export default function ScanIngredientsPage() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const { addMultipleIngredients } = useIngredients();

  const [file, setFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState('');
  const [cameraActive, setCameraActive] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [analysis, setAnalysis] = useState(null);
  const [editableDetections, setEditableDetections] = useState([]);
  const [manualCorrection, setManualCorrection] = useState('');
  const [error, setError] = useState('');

  const videoRef = useRef(null);
  const streamRef = useRef(null);

  const stopCamera = () => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
    }
    setCameraActive(false);
  };

  const startCamera = async () => {
    setError('');
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } });
      streamRef.current = stream;
      setCameraActive(true);
      setTimeout(() => {
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
        }
      }, 100);
    } catch {
      setError('Camera access denied or unavailable on this device. Please upload an image file instead.');
    }
  };

  useEffect(() => {
    if (searchParams.get('mode') === 'camera') {
      startCamera();
    }
    return () => stopCamera();
  }, [searchParams]);

  const handleFileChange = (e) => {
    const chosen = e.target.files?.[0];
    if (!chosen) return;
    stopCamera();
    setFile(chosen);
    setPreviewUrl(URL.createObjectURL(chosen));
    setAnalysis(null);
    setEditableDetections([]);
    setError('');
  };

  const captureFromCamera = () => {
    if (!videoRef.current) return;
    const canvas = document.createElement('canvas');
    canvas.width = videoRef.current.videoWidth || 640;
    canvas.height = videoRef.current.videoHeight || 480;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(videoRef.current, 0, 0, canvas.width, canvas.height);
    canvas.toBlob((blob) => {
      if (!blob) return;
      const captured = new File([blob], 'camera-capture.jpg', { type: 'image/jpeg' });
      setFile(captured);
      setPreviewUrl(URL.createObjectURL(captured));
      stopCamera();
      setAnalysis(null);
      setEditableDetections([]);
    }, 'image/jpeg');
  };

  const removeImage = () => {
    setFile(null);
    setPreviewUrl('');
    setAnalysis(null);
    setEditableDetections([]);
    setError('');
  };

  const runDetection = async () => {
    if (!file) return;
    setAnalyzing(true);
    setError('');
    try {
      const res = await aiAPI.detectIngredients(file);
      setAnalysis(res.data);
      setEditableDetections(
        (res.data.detections || []).map((d, idx) => ({
          id: `${d.ingredient_name}-${idx}`,
          name: d.ingredient_name,
          confidence: d.confidence,
          is_uncertain: d.is_uncertain,
        }))
      );
    } catch (err) {
      setError(err?.response?.data?.detail || 'Image analysis failed. Please try another photo or add ingredients manually.');
    } finally {
      setAnalyzing(false);
    }
  };

  const addManualCorrection = () => {
    const clean = manualCorrection.trim();
    if (!clean) return;
    setEditableDetections((prev) => [
      ...prev,
      { id: `manual-${Date.now()}`, name: clean, confidence: 1.0, is_uncertain: false, manual: true },
    ]);
    setManualCorrection('');
  };

  const confirmAndAdd = () => {
    const confirmedNames = editableDetections.map((d) => d.name.trim()).filter(Boolean);
    if (confirmedNames.length === 0) return;
    addMultipleIngredients(confirmedNames);
    navigate('/what-can-i-make');
  };

  return (
    <DashboardLayout title="AI Ingredient Scanner (YOLO)">
      <div className="card" style={{ marginBottom: '1.5rem' }}>
        <h2 style={{ fontSize: '1.35rem', marginBottom: '0.35rem' }}>Scan Ingredients With Photo or Camera</h2>
        <p style={{ color: 'var(--text-muted)', fontSize: '0.92rem', marginBottom: '1.15rem' }}>
          Upload a kitchen photo or capture via camera. YOLO analyzes the image and displays confidence scores so you can confirm or correct items before saving.
        </p>

        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.75rem', marginBottom: '1rem' }}>
          <label className="btn btn-primary" style={{ cursor: 'pointer' }}>
            <Upload size={17} /> Upload Photo
            <input type="file" accept=".jpg,.jpeg,.png,.webp" hidden onChange={handleFileChange} />
          </label>

          {!cameraActive ? (
            <button type="button" className="btn btn-secondary" onClick={startCamera}>
              <Camera size={17} /> Use Camera
            </button>
          ) : (
            <>
              <button type="button" className="btn btn-accent" onClick={captureFromCamera}>
                <Camera size={17} /> Capture Snapshot
              </button>
              <button type="button" className="btn btn-outline" onClick={stopCamera}>
                <X size={17} /> Stop Camera
              </button>
            </>
          )}

          {file && (
            <>
              <button type="button" className="btn btn-primary" disabled={analyzing} onClick={runDetection}>
                <Sparkles size={17} /> {analyzing ? 'Analyzing with YOLO...' : 'Analyze Image'}
              </button>
              <button type="button" className="btn btn-danger-outline" onClick={removeImage}>
                <Trash2 size={16} /> Remove Image
              </button>
            </>
          )}
        </div>

        {error && <div className="alert-banner alert-error" style={{ marginBottom: '1rem' }}>{error}</div>}

        {cameraActive && (
          <div style={{ borderRadius: '16px', overflow: 'hidden', maxWidth: '520px', border: '2px solid var(--border)', marginBottom: '1rem' }}>
            <video ref={videoRef} autoPlay playsInline style={{ width: '100%' }} />
          </div>
        )}

        {previewUrl && (
          <div style={{ maxWidth: '460px', borderRadius: '16px', overflow: 'hidden', border: '1px solid var(--border)' }}>
            <img src={previewUrl} alt="Ingredient upload preview" style={{ width: '100%', maxHeight: '340px', objectFit: 'cover' }} />
          </div>
        )}
      </div>

      {/* Analysis & Confirmation Panel */}
      {analysis && (
        <div className="card">
          <div className={`alert-banner ${analysis.model_available ? 'alert-info' : 'alert-warning'}`} style={{ marginBottom: '1rem' }}>
            <AlertTriangle size={18} style={{ flexShrink: 0 }} />
            <div>
              <strong>{analysis.model_available ? `YOLO Model (${analysis.model_name})` : 'AI Model Unavailable'}:</strong>{' '}
              {analysis.message}
              {analysis.limitations && (
                <div style={{ fontSize: '0.82rem', marginTop: '0.35rem', opacity: 0.9 }}>
                  {analysis.limitations}
                </div>
              )}
            </div>
          </div>

          <h3 style={{ fontSize: '1.15rem', marginBottom: '0.75rem' }}>
            Confirm or Correct Detected Ingredients
          </h3>
          <p style={{ fontSize: '0.86rem', color: 'var(--text-muted)', marginBottom: '0.85rem' }}>
            Uncertain detections are never saved automatically. Edit names, remove false detections, or add missing items manually below.
          </p>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem', marginBottom: '1rem' }}>
            {editableDetections.length === 0 ? (
              <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
                No ingredients in confirmation list yet. Add items manually below.
              </p>
            ) : (
              editableDetections.map((det) => (
                <div
                  key={det.id}
                  style={{
                    display: 'flex',
                    flexWrap: 'wrap',
                    alignItems: 'center',
                    gap: '0.65rem',
                    padding: '0.65rem 0.85rem',
                    borderRadius: '12px',
                    background: 'var(--bg)',
                    border: '1px solid var(--border)',
                  }}
                >
                  <input
                    type="text"
                    className="input-field"
                    style={{ flex: '1 1 180px', padding: '0.45rem 0.75rem' }}
                    value={det.name}
                    onChange={(e) =>
                      setEditableDetections((prev) =>
                        prev.map((p) => (p.id === det.id ? { ...p, name: e.target.value } : p))
                      )
                    }
                  />
                  <span className={`pill ${det.confidence >= 0.5 ? 'pill-green' : 'pill-orange'}`}>
                    {det.manual ? 'Manual' : `Confidence: ${Math.round(det.confidence * 100)}%`}
                  </span>
                  <button
                    type="button"
                    className="btn btn-danger-outline btn-sm"
                    onClick={() => setEditableDetections((prev) => prev.filter((p) => p.id !== det.id))}
                  >
                    <X size={14} /> Remove
                  </button>
                </div>
              ))
            )}
          </div>

          {/* Add manual correction */}
          <div style={{ display: 'flex', gap: '0.6rem', marginBottom: '1.25rem' }}>
            <input
              type="text"
              className="input-field"
              placeholder="Add missed ingredient (e.g., Onion, Tomato, Potato)..."
              value={manualCorrection}
              onChange={(e) => setManualCorrection(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter') {
                  e.preventDefault();
                  addManualCorrection();
                }
              }}
            />
            <button type="button" className="btn btn-outline" onClick={addManualCorrection}>
              <Plus size={16} /> Add
            </button>
          </div>

          <button
            type="button"
            className="btn btn-primary btn-lg"
            disabled={editableDetections.length === 0}
            onClick={confirmAndAdd}
          >
            <CheckCircle2 size={18} /> Confirm & Find Recipes
          </button>
        </div>
      )}
    </DashboardLayout>
  );
}
