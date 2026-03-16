import React, { useState } from 'react';
import PredictForm from './components/PredictForm';
import ResultPanel from './components/ResultPanel';
import InsightsSection from './components/InsightsSection';
import './App.css';

function App() {
  const [predResult, setPredResult] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [activeTab, setActiveTab] = useState('predict');

  return (
    <div>
      <nav className="navbar">
        <div className="nav-brand">
          <span className="nav-leaf">🌿</span>
          <div>
            <div className="nav-title">CropSense</div>
            <div className="nav-sub">ML Yield Prediction</div>
          </div>
        </div>
        <div className="nav-badge">3 Models · Random Forest · Decision Tree · Gradient Boosting</div>
      </nav>

      <div className="hero">
        <div className="hero-content">
          <div className="hero-tag">🧠 Machine Learning · Agriculture</div>
          <h1 className="hero-title">
            Predict Crop Yield<br />with Precision
          </h1>
          <p className="hero-desc">
            Enter your field conditions and get instant yield predictions
            powered by three ML models trained on agricultural data.
          </p>
          <div className="hero-stats">
            <div className="hero-stat">
              <div className="hero-stat-num">3</div>
              <div className="hero-stat-label">ML Models</div>
            </div>
            <div className="hero-stat">
              <div className="hero-stat-num">8</div>
              <div className="hero-stat-label">Crop Types</div>
            </div>
            <div className="hero-stat">
              <div className="hero-stat-num">2k+</div>
              <div className="hero-stat-label">Training Samples</div>
            </div>
          </div>
        </div>
      </div>

      <div className="page-body">
        <div style={{ display: 'flex', gap: 4, marginBottom: 28 }}>
          {['predict', 'insights'].map(tab => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              style={{
                background: activeTab === tab ? '#1a5c2e' : 'transparent',
                color: activeTab === tab ? '#fff' : '#4a6355',
                border: '1.5px solid',
                borderColor: activeTab === tab ? '#1a5c2e' : '#e2ede6',
                borderRadius: 8,
                padding: '8px 20px',
                fontSize: 14,
                fontWeight: 500,
                cursor: 'pointer',
                fontFamily: 'inherit',
                transition: 'all 0.15s',
                textTransform: 'capitalize'
              }}
            >
              {tab === 'predict' ? '🌱 Predict' : '📊 Insights'}
            </button>
          ))}
        </div>

        {activeTab === 'predict' ? (
          <div className="two-col">
            <PredictForm
              onResult={setPredResult}
              onLoading={setIsLoading}
            />
            <div>
              <ResultPanel result={predResult} loading={isLoading} />
            </div>
          </div>
        ) : (
          <InsightsSection />
        )}
      </div>

      <footer className="footer">
        CropSense · Built with React, Flask, Scikit-learn · Random Forest · Decision Tree · Gradient Boosting
      </footer>
    </div>
  );
}

export default App;
