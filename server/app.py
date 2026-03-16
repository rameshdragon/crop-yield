from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.tree import DecisionTreeRegressor
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
import json
import random

app = Flask(__name__)
CORS(app)

# ---- generate synthetic training data ----
# in prod this would come from a real dataset (kaggle crop yield dataset etc)
# keeping it self-contained so the repo just works on clone

CROPS = ['Rice', 'Wheat', 'Maize', 'Soybean', 'Cotton', 'Sugarcane', 'Potato', 'Tomato']
SEASONS = ['Kharif', 'Rabi', 'Whole Year']
SOIL_TYPES = ['Alluvial', 'Black', 'Red', 'Laterite', 'Sandy', 'Loamy']

def generate_training_data(n=2000):
    rows = []
    for _ in range(n):
        crop = random.choice(CROPS)
        season = random.choice(SEASONS)
        soil = random.choice(SOIL_TYPES)

        rainfall = random.uniform(300, 2500)        # mm per year
        temp = random.uniform(15, 40)               # celsius
        humidity = random.uniform(30, 90)           # percent
        nitrogen = random.uniform(20, 120)          # kg/ha
        phosphorus = random.uniform(10, 80)         # kg/ha
        potassium = random.uniform(10, 100)         # kg/ha
        ph = random.uniform(5.0, 8.5)
        area = random.uniform(0.5, 50)              # hectares

        # simulate yield based on conditions
        # these formulas are simplified approximations
        base_yield = {
            'Rice': 4.5, 'Wheat': 3.2, 'Maize': 5.0,
            'Soybean': 2.5, 'Cotton': 2.0, 'Sugarcane': 70.0,
            'Potato': 25.0, 'Tomato': 30.0
        }[crop]

        # rainfall effect
        optimal_rain = 1200
        rain_factor = 1 - abs(rainfall - optimal_rain) / 3000

        # temp effect
        temp_factor = 1 - abs(temp - 27) / 40

        # nutrient effect
        nutrient_factor = (nitrogen + phosphorus + potassium) / 300

        # ph effect (optimal ~6.5)
        ph_factor = 1 - abs(ph - 6.5) / 5

        noise = random.uniform(0.8, 1.2)
        yield_val = base_yield * (0.4 + 0.6 * (rain_factor + temp_factor + nutrient_factor + ph_factor) / 4) * noise
        yield_val = max(0.1, yield_val)

        rows.append({
            'crop': crop,
            'season': season,
            'soil_type': soil,
            'rainfall': round(rainfall, 1),
            'temperature': round(temp, 1),
            'humidity': round(humidity, 1),
            'nitrogen': round(nitrogen, 1),
            'phosphorus': round(phosphorus, 1),
            'potassium': round(potassium, 1),
            'ph': round(ph, 2),
            'area': round(area, 2),
            'yield': round(yield_val, 2)
        })

    return pd.DataFrame(rows)

# train models on startup
print("generating training data...")
df = generate_training_data(2000)

le_crop = LabelEncoder()
le_season = LabelEncoder()
le_soil = LabelEncoder()

df['crop_enc'] = le_crop.fit_transform(df['crop'])
df['season_enc'] = le_season.fit_transform(df['season'])
df['soil_enc'] = le_soil.fit_transform(df['soil_type'])

feature_cols = ['crop_enc', 'season_enc', 'soil_enc', 'rainfall', 'temperature',
                'humidity', 'nitrogen', 'phosphorus', 'potassium', 'ph', 'area']

X = df[feature_cols]
y = df['yield']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# train 3 models - compare them like we did at icrisat
print("training models...")

rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
rf_model.fit(X_train_scaled, y_train)
rf_pred = rf_model.predict(X_test_scaled)
rf_mae = mean_absolute_error(y_test, rf_pred)
rf_r2 = r2_score(y_test, rf_pred)

dt_model = DecisionTreeRegressor(max_depth=8, random_state=42)
dt_model.fit(X_train_scaled, y_train)
dt_pred = dt_model.predict(X_test_scaled)
dt_mae = mean_absolute_error(y_test, dt_pred)
dt_r2 = r2_score(y_test, dt_pred)

gb_model = GradientBoostingRegressor(n_estimators=100, random_state=42)
gb_model.fit(X_train_scaled, y_train)
gb_pred = gb_model.predict(X_test_scaled)
gb_mae = mean_absolute_error(y_test, gb_pred)
gb_r2 = r2_score(y_test, gb_pred)

print(f"RF  -> MAE: {rf_mae:.3f}, R2: {rf_r2:.3f}")
print(f"DT  -> MAE: {dt_mae:.3f}, R2: {dt_r2:.3f}")
print(f"GB  -> MAE: {gb_mae:.3f}, R2: {gb_r2:.3f}")
print("models ready")

model_stats = {
    'Random Forest': {'mae': round(rf_mae, 3), 'r2': round(rf_r2, 3)},
    'Decision Tree': {'mae': round(dt_mae, 3), 'r2': round(dt_r2, 3)},
    'Gradient Boosting': {'mae': round(gb_mae, 3), 'r2': round(gb_r2, 3)}
}

def encode_input(crop, season, soil):
    try:
        crop_enc = le_crop.transform([crop])[0]
    except:
        crop_enc = 0
    try:
        season_enc = le_season.transform([season])[0]
    except:
        season_enc = 0
    try:
        soil_enc = le_soil.transform([soil])[0]
    except:
        soil_enc = 0
    return crop_enc, season_enc, soil_enc


@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'ok': True})


@app.route('/api/predict', methods=['POST'])
def predict():
    data = request.get_json()

    required = ['crop', 'season', 'soilType', 'rainfall', 'temperature',
                'humidity', 'nitrogen', 'phosphorus', 'potassium', 'ph', 'area']

    for field in required:
        if field not in data:
            return jsonify({'error': f'missing field: {field}'}), 400

    try:
        crop_enc, season_enc, soil_enc = encode_input(
            data['crop'], data['season'], data['soilType']
        )

        features = np.array([[
            crop_enc, season_enc, soil_enc,
            float(data['rainfall']),
            float(data['temperature']),
            float(data['humidity']),
            float(data['nitrogen']),
            float(data['phosphorus']),
            float(data['potassium']),
            float(data['ph']),
            float(data['area'])
        ]])

        features_scaled = scaler.transform(features)

        rf_result = float(rf_model.predict(features_scaled)[0])
        dt_result = float(dt_model.predict(features_scaled)[0])
        gb_result = float(gb_model.predict(features_scaled)[0])

        # use random forest as primary (best performer usually)
        primary = rf_result
        total_yield = primary * float(data['area'])

        return jsonify({
            'ok': True,
            'predictedYield': round(primary, 2),
            'totalYield': round(total_yield, 2),
            'unit': 'tonnes/hectare',
            'modelComparison': {
                'Random Forest': round(rf_result, 2),
                'Decision Tree': round(dt_result, 2),
                'Gradient Boosting': round(gb_result, 2)
            },
            'confidence': round(rf_r2 * 100, 1)
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/models/stats', methods=['GET'])
def model_stats_endpoint():
    return jsonify({'stats': model_stats})


@app.route('/api/options', methods=['GET'])
def options():
    return jsonify({
        'crops': CROPS,
        'seasons': SEASONS,
        'soilTypes': SOIL_TYPES
    })


@app.route('/api/insights', methods=['GET'])
def insights():
    # some aggregate stats from training data for the dashboard
    crop_avg = df.groupby('crop')['yield'].mean().round(2).to_dict()
    season_avg = df.groupby('season')['yield'].mean().round(2).to_dict()

    return jsonify({
        'cropAverages': crop_avg,
        'seasonAverages': season_avg,
        'totalSamples': len(df),
        'bestCrop': max(crop_avg, key=crop_avg.get),
        'bestSeason': max(season_avg, key=season_avg.get)
    })


if __name__ == '__main__':
    app.run(debug=True, port=5001)
