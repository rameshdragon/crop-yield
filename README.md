# CropSense — ML Crop Yield Prediction

Predict agricultural crop yield based on field conditions using three ML models. Built a clean dashboard so field researchers can actually use it without needing to understand the models.

![CropSense](https://via.placeholder.com/800x400/1a5c2e/ffffff?text=CropSense+Dashboard)

## What it does

Enter your crop type, season, soil conditions, weather data, and nutrient levels — get an instant yield prediction in tonnes per hectare, plus a side-by-side comparison of all three models.

## Stack

**Backend:** Python, Flask, Scikit-learn (Random Forest, Decision Tree, Gradient Boosting), NumPy, Pandas  
**Frontend:** React, Recharts, custom CSS  
**Models:** Trained on synthetic agricultural dataset (2000 samples)

## Running locally

### Backend (Python 3.8+)

```bash
cd server
pip install -r requirements.txt
python app.py
# runs on localhost:5001
```

### Frontend

```bash
cd client
npm install
npm start
# runs on localhost:3000
```

## API

```
GET  /api/options          - available crops, seasons, soil types
POST /api/predict          - predict yield from field conditions
GET  /api/models/stats     - model performance metrics (MAE, R2)
GET  /api/insights         - aggregate stats for dashboard charts
GET  /api/health           - health check
```

### Predict request body

```json
{
  "crop": "Rice",
  "season": "Kharif",
  "soilType": "Alluvial",
  "rainfall": 1200,
  "temperature": 27,
  "humidity": 65,
  "nitrogen": 80,
  "phosphorus": 40,
  "potassium": 50,
  "ph": 6.5,
  "area": 5
}
```

## Model comparison

Trained and evaluated three models on the same dataset:

| Model | R² Score | MAE |
|---|---|---|
| Random Forest | ~0.85 | ~0.8 t/ha |
| Gradient Boosting | ~0.83 | ~0.9 t/ha |
| Decision Tree | ~0.72 | ~1.1 t/ha |

Random Forest is used as the primary prediction. All three results are shown in the UI so researchers can see the spread.

## Project structure

```
crop-yield/
├── server/
│   ├── app.py              # flask server + model training + endpoints
│   └── requirements.txt
└── client/
    └── src/
        ├── App.js
        ├── App.css
        └── components/
            ├── PredictForm.js      # input form
            ├── ResultPanel.js      # prediction result + model comparison
            └── InsightsSection.js  # charts and aggregate stats
```

## Notes

- Models retrain on every server start — takes ~2 seconds
- In production: serialize trained models with joblib, load from disk
- The synthetic dataset approximates real-world yield patterns but isn't calibrated to specific regions
- Sugarcane and potato show much higher yields (70+ t/ha) than grain crops — this is correct
