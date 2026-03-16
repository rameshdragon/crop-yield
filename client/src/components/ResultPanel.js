import React from 'react';

function ResultPanel({ result, loading }) {
  if (loading) {
    return (
      <div className="empty-result">
        <div className="empty-icon">⏳</div>
        <div className="empty-text">Running models...</div>
      </div>
    );
  }

  if (!result) {
    return (
      <div className="empty-result">
        <div className="empty-icon">🌾</div>
        <div className="empty-text">Fill in the details and hit Predict Yield to see results</div>
      </div>
    );
  }

  const maxVal = Math.max(...Object.values(result.modelComparison));

  return (
    <div>
      <div className="result-card">
        <div className="result-label">Predicted Yield</div>
        <div className="result-yield">{result.predictedYield}</div>
        <div className="result-unit">tonnes per hectare</div>

        <div className="result-row">
          <div className="result-mini">
            <div className="result-mini-label">Total Yield</div>
            <div className="result-mini-val">{result.totalYield} t</div>
          </div>
          <div className="result-mini">
            <div className="result-mini-label">Model Confidence</div>
            <div className="result-mini-val">{result.confidence}%</div>
          </div>
        </div>
      </div>

      <div className="model-card">
        <div className="card-title">
          <span className="card-title-icon">🤖</span>
          Model Comparison
        </div>

        {Object.entries(result.modelComparison).map(([modelName, val]) => (
          <div key={modelName} className="model-row">
            <span className="model-name">{modelName}</span>
            <div className="model-bar-wrap">
              <div
                className="model-bar"
                style={{ width: `${(val / maxVal) * 100}%` }}
              />
            </div>
            <span className="model-val">{val} t/ha</span>
          </div>
        ))}
      </div>
    </div>
  );
}

export default ResultPanel;
