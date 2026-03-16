import React, { useState, useEffect } from 'react';
import axios from 'axios';

const defaultVals = {
  crop: 'Rice',
  season: 'Kharif',
  soilType: 'Alluvial',
  rainfall: 1200,
  temperature: 27,
  humidity: 65,
  nitrogen: 80,
  phosphorus: 40,
  potassium: 50,
  ph: 6.5,
  area: 5
};

function PredictForm({ onResult, onLoading }) {
  const [formVals, setFormVals] = useState(defaultVals);
  const [options, setOptions] = useState({ crops: [], seasons: [], soilTypes: [] });
  const [errMsg, setErrMsg] = useState('');

  useEffect(() => {
    axios.get('/api/options').then(r => setOptions(r.data)).catch(() => {});
  }, []);

  const handleChange = (field, val) => {
    setFormVals(prev => ({ ...prev, [field]: val }));
    setErrMsg('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setErrMsg('');
    onLoading(true);
    try {
      const resp = await axios.post('/api/predict', formVals);
      onResult(resp.data);
    } catch (err) {
      setErrMsg(err.response?.data?.error || 'prediction failed, check server');
    } finally {
      onLoading(false);
    }
  };

  return (
    <div className="card">
      <div className="card-title">
        <span className="card-title-icon">🌱</span>
        Crop Details
      </div>

      <form onSubmit={handleSubmit}>
        <div className="form-grid">

          <div className="form-section-label">Crop Information</div>

          <div className="field">
            <label>Crop Type</label>
            <select value={formVals.crop} onChange={e => handleChange('crop', e.target.value)}>
              {options.crops.map(c => <option key={c}>{c}</option>)}
            </select>
          </div>

          <div className="field">
            <label>Season</label>
            <select value={formVals.season} onChange={e => handleChange('season', e.target.value)}>
              {options.seasons.map(s => <option key={s}>{s}</option>)}
            </select>
          </div>

          <div className="field form-full">
            <label>Soil Type</label>
            <select value={formVals.soilType} onChange={e => handleChange('soilType', e.target.value)}>
              {options.soilTypes.map(s => <option key={s}>{s}</option>)}
            </select>
          </div>

          <div className="field form-full">
            <label>Field Area (hectares)</label>
            <input
              type="number"
              step="0.1"
              min="0.1"
              value={formVals.area}
              onChange={e => handleChange('area', parseFloat(e.target.value))}
            />
          </div>

          <div className="form-section-label">Weather Conditions</div>

          <div className="field">
            <label>Rainfall (mm/year)</label>
            <input
              type="number"
              step="10"
              min="100"
              max="3000"
              value={formVals.rainfall}
              onChange={e => handleChange('rainfall', parseFloat(e.target.value))}
            />
          </div>

          <div className="field">
            <label>Temperature (°C)</label>
            <input
              type="number"
              step="0.5"
              min="5"
              max="50"
              value={formVals.temperature}
              onChange={e => handleChange('temperature', parseFloat(e.target.value))}
            />
          </div>

          <div className="field form-full">
            <label>Humidity (%)</label>
            <input
              type="number"
              step="1"
              min="10"
              max="100"
              value={formVals.humidity}
              onChange={e => handleChange('humidity', parseFloat(e.target.value))}
            />
          </div>

          <div className="form-section-label">Soil Nutrients</div>

          <div className="field">
            <label>Nitrogen (kg/ha)</label>
            <input
              type="number"
              step="1"
              min="0"
              value={formVals.nitrogen}
              onChange={e => handleChange('nitrogen', parseFloat(e.target.value))}
            />
          </div>

          <div className="field">
            <label>Phosphorus (kg/ha)</label>
            <input
              type="number"
              step="1"
              min="0"
              value={formVals.phosphorus}
              onChange={e => handleChange('phosphorus', parseFloat(e.target.value))}
            />
          </div>

          <div className="field">
            <label>Potassium (kg/ha)</label>
            <input
              type="number"
              step="1"
              min="0"
              value={formVals.potassium}
              onChange={e => handleChange('potassium', parseFloat(e.target.value))}
            />
          </div>

          <div className="field">
            <label>Soil pH</label>
            <input
              type="number"
              step="0.1"
              min="3"
              max="10"
              value={formVals.ph}
              onChange={e => handleChange('ph', parseFloat(e.target.value))}
            />
            <span className="field-hint">optimal: 6.0 – 7.0</span>
          </div>

        </div>

        {errMsg && <div className="error-banner">{errMsg}</div>}

        <button type="submit" className="predict-btn">
          Predict Yield →
        </button>
      </form>
    </div>
  );
}

export default PredictForm;
