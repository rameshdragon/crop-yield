import React, { useState, useEffect } from 'react';
import axios from 'axios';
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  Cell, PieChart, Pie, Legend
} from 'recharts';

const GREEN_SHADES = ['#1a5c2e', '#2d8048', '#4caf72', '#7dcf99', '#aae4be', '#d4f4e0'];

function InsightsSection() {
  const [insightsData, setInsightsData] = useState(null);
  const [modelStats, setModelStats] = useState(null);

  useEffect(() => {
    axios.get('/api/insights').then(r => setInsightsData(r.data)).catch(() => {});
    axios.get('/api/models/stats').then(r => setModelStats(r.data.stats)).catch(() => {});
  }, []);

  if (!insightsData) return null;

  const cropChartData = Object.entries(insightsData.cropAverages).map(([name, val]) => ({
    name,
    yield: val
  }));

  const seasonChartData = Object.entries(insightsData.seasonAverages).map(([name, val]) => ({
    name,
    value: val
  }));

  return (
    <div>
      <div className="stat-chips">
        <div className="stat-chip">
          <div className="stat-chip-label">Training Samples</div>
          <div className="stat-chip-val">{insightsData.totalSamples.toLocaleString()}</div>
        </div>
        <div className="stat-chip">
          <div className="stat-chip-label">Best Crop</div>
          <div className="stat-chip-val">{insightsData.bestCrop}</div>
        </div>
        <div className="stat-chip">
          <div className="stat-chip-label">Best Season</div>
          <div className="stat-chip-val">{insightsData.bestSeason}</div>
        </div>
        <div className="stat-chip">
          <div className="stat-chip-label">Models Trained</div>
          <div className="stat-chip-val">3</div>
        </div>
      </div>

      <div className="insights-grid">
        <div className="insight-card">
          <div className="insight-title">
            📊 Average Yield by Crop (t/ha)
          </div>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={cropChartData} margin={{ top: 4, right: 8, left: -20, bottom: 0 }}>
              <XAxis dataKey="name" tick={{ fontSize: 11, fill: '#7a9a86' }} />
              <YAxis tick={{ fontSize: 11, fill: '#7a9a86' }} />
              <Tooltip
                contentStyle={{ background: '#fff', border: '1px solid #e2ede6', borderRadius: 8, fontSize: 13 }}
              />
              <Bar dataKey="yield" radius={[4, 4, 0, 0]}>
                {cropChartData.map((_, i) => (
                  <Cell key={i} fill={GREEN_SHADES[i % GREEN_SHADES.length]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="insight-card">
          <div className="insight-title">
            🌤 Yield by Season
          </div>
          <ResponsiveContainer width="100%" height={220}>
            <PieChart>
              <Pie
                data={seasonChartData}
                dataKey="value"
                nameKey="name"
                cx="50%"
                cy="50%"
                outerRadius={80}
                label={({ name, value }) => `${name}: ${value}`}
                labelLine={false}
              >
                {seasonChartData.map((_, i) => (
                  <Cell key={i} fill={GREEN_SHADES[i % GREEN_SHADES.length]} />
                ))}
              </Pie>
              <Legend wrapperStyle={{ fontSize: 12 }} />
              <Tooltip contentStyle={{ borderRadius: 8, fontSize: 13 }} />
            </PieChart>
          </ResponsiveContainer>
        </div>

        {modelStats && (
          <div className="insight-card" style={{ gridColumn: '1 / -1' }}>
            <div className="insight-title">
              🧠 Model Performance (test set)
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 16 }}>
              {Object.entries(modelStats).map(([name, stats]) => (
                <div key={name} style={{
                  background: '#f4fbf6',
                  border: '1px solid #e2ede6',
                  borderRadius: 10,
                  padding: '16px 20px'
                }}>
                  <div style={{ fontSize: 13, fontWeight: 600, color: '#1a5c2e', marginBottom: 10 }}>{name}</div>
                  <div style={{ fontSize: 12, color: '#7a9a86', marginBottom: 2 }}>R² Score</div>
                  <div style={{ fontSize: 22, fontWeight: 700, color: '#1a5c2e', marginBottom: 8 }}>
                    {(stats.r2 * 100).toFixed(1)}%
                  </div>
                  <div style={{ fontSize: 12, color: '#7a9a86', marginBottom: 2 }}>MAE</div>
                  <div style={{ fontSize: 16, fontWeight: 600, color: '#2d8048' }}>{stats.mae} t/ha</div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default InsightsSection;
