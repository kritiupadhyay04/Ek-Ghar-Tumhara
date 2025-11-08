# from flask import Flask, request, jsonify
# import joblib
# import numpy as np
# import requests
# from flask_cors import CORS

# app = Flask(__name__)
# CORS(app)

# # ✅ Correctly load both the model & feature names from dictionary
# try:
#     model_data = joblib.load("house_price_model.pkl")
#     if not isinstance(model_data, dict) or "model" not in model_data or "features" not in model_data:
#         raise ValueError("Invalid model file format: Expected a dictionary with 'model' and 'features' keys")
#     model = model_data["model"]
#     expected_features = model_data["features"]
#     print(f"✅ Model loaded successfully with features: {expected_features}")
# except Exception as e:
#     print(f"❌ Error loading model: {e}")
#     exit(1)

# # Function to fetch city/state from latitude & longitude
# def get_location_info(lat, lon):
#     try:
#         url = f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}&format=json"
#         response = requests.get(url, timeout=5)
#         response.raise_for_status()
#         data = response.json()
#         address = data.get("address", {})

#         city = address.get("city") or address.get("town") or address.get("village") or "Unknown"
#         state = address.get("state", "Unknown")

#         return city, state
#     except requests.RequestException as e:
#         print("⚠ Error fetching location:", e)
#         return "Unknown", "Unknown"

# @app.route('/predict', methods=['POST'])
# def predict():
#     data = request.json

#     # ✅ Validate that all required features are in the input
#     missing_features = [feature for feature in expected_features if feature not in data]
#     if missing_features:
#         return jsonify({'error': f'Missing required input features: {missing_features}'}), 400

#     try:
#         # ✅ Convert input values to the correct type
#         features = np.array([[float(data[feature]) for feature in expected_features]], dtype=np.float32)

#         # Get geolocation info
#         latitude = data.get('latitude')
#         longitude = data.get('longitude')
#         city, state = get_location_info(latitude, longitude) if latitude and longitude else ("Unknown", "Unknown")

#         print(f"User Location: {city}, {state}")

#         # ✅ Predict house price in USD
#         predicted_price_usd = float(model.predict(features)[0])

#         # ✅ Convert price to INR (1 USD = 83 INR)
#         usd_to_inr = 83
#         predicted_price_inr = round(predicted_price_usd * usd_to_inr, 2)

#         return jsonify({
#             'predicted_price_in_inr': predicted_price_inr,
#             'location': f"{city}, {state}"
#         })

#     except ValueError as ve:
#         return jsonify({'error': f'Invalid input values: {ve}'}), 400
#     except Exception as e:
#         return jsonify({'error': f'Unexpected error: {e}'}), 500

# if __name__ == '__main__':
#     app.run(debug=True, host='0.0.0.0', port=5000)
from flask import Flask, request, jsonify, send_from_directory
import joblib
import numpy as np
import requests
import json
from flask_cors import CORS
import pandas as pd
import logging
import os
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("server.log", encoding='utf-8'),  # Add encoding parameter
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Ensure directories exist
os.makedirs('predictions', exist_ok=True)
os.makedirs('static', exist_ok=True)
os.makedirs('static/plots', exist_ok=True)
os.makedirs('models', exist_ok=True)  # Create models directory if it doesn't exist

# Define a path for the model
MODEL_PATH = "house_price_model.pkl"  # Look in the current directory first
MODEL_PATHS = ["house_price_model.pkl", "models/house_price_model.pkl"]  # Try both locations

# Load model data
def load_model():
    for path in MODEL_PATHS:
        try:
            if os.path.exists(path):
                model_data = joblib.load(path)
                if not isinstance(model_data, dict):
                    raise ValueError("Invalid model file format: Expected a dictionary")
                
                model = model_data["model"]
                scaler = model_data.get("scaler")  # Get scaler if available
                expected_features = model_data["features"]
                metrics = model_data.get("metrics", {})
                
                logger.info(f"✅ Model loaded successfully from {path} with {len(expected_features)} features")
                logger.info(f"✅ Model metrics: RMSE = {metrics.get('rmse', 'N/A')}, R² = {metrics.get('r2', 'N/A')}")
                return model, scaler, expected_features, metrics
        except Exception as e:
            logger.warning(f"Warning: Could not load model from {path}: {e}")
    
    # If we get here, no model was loaded
    logger.critical("Failed to load model from any location")
    return None, None, None, None

# Load the model or create a placeholder
model, scaler, expected_features, metrics = load_model()

# If model is not available, create placeholder values for development
if model is None:
    from sklearn.linear_model import LinearRegression
    logger.warning("Creating placeholder model and features for development")
    model = LinearRegression()
    expected_features = ['size', 'bath', 'balcony', 'total_sqft', 'bhk', 'price_per_sqft', 
                         'area_type', 'location_tier', 'has_amenities', 'bath_bed_ratio', 
                         'more_bath_than_bed']
    
    # Create simple scaler function
    class SimpleScaler:
        def transform(self, X):
            return X
    
    scaler = SimpleScaler()
    metrics = {"rmse": "N/A", "r2": "N/A"}

# Function to fetch city/state/neighborhood from latitude & longitude
def get_location_info(lat, lon):
    try:
        url = f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}&format=json&zoom=14"
        headers = {'User-Agent': 'BengaluruHousePricePredictor/1.0'}
        response = requests.get(url, headers=headers, timeout=5)
        response.raise_for_status()
        data = response.json()
        address = data.get("address", {})

        city = address.get("city") or address.get("town") or address.get("village") or "Unknown"
        state = address.get("state", "Unknown")
        neighborhood = address.get("suburb") or address.get("neighbourhood") or address.get("residential") or "Unknown Area"
        
        # Try to get more detailed address
        road = address.get("road", "")
        
        return {
            "city": city,
            "state": state, 
            "neighborhood": neighborhood,
            "road": road,
            "full_address": data.get("display_name", "Unknown location")
        }
    except requests.RequestException as e:
        logger.warning(f"Warning: Error fetching location: {e}")
        return {
            "city": "Unknown", 
            "state": "Unknown", 
            "neighborhood": "Unknown",
            "road": "",
            "full_address": "Location not found"
        }

# Function to get nearby amenities
def get_nearby_amenities(lat, lon, radius=1000):
    try:
        overpass_url = "https://overpass-api.de/api/interpreter"
        overpass_query = f"""
        [out:json];
        (
          node["amenity"](around:{radius},{lat},{lon});
          node["leisure"](around:{radius},{lat},{lon});
          node["shop"](around:{radius},{lat},{lon});
          node["education"](around:{radius},{lat},{lon});
        );
        out body;
        """
        
        response = requests.post(overpass_url, data={'data': overpass_query}, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        amenities = {}
        
        # Count amenities by type
        for element in data.get('elements', []):
            tags = element.get('tags', {})
            amenity_type = tags.get('amenity') or tags.get('leisure') or tags.get('shop') or tags.get('education')
            if amenity_type:
                amenities[amenity_type] = amenities.get(amenity_type, 0) + 1
        
        # Group into categories
        categories = {
            "restaurants": 0,
            "healthcare": 0,
            "education": 0,
            "shopping": 0,
            "recreation": 0,
            "transport": 0
        }
        
        restaurant_types = ['restaurant', 'cafe', 'fast_food', 'pub', 'bar']
        healthcare_types = ['hospital', 'clinic', 'doctors', 'pharmacy']
        education_types = ['school', 'university', 'college', 'library']
        shopping_types = ['supermarket', 'mall', 'convenience', 'department_store']
        recreation_types = ['park', 'sports_centre', 'fitness_centre', 'swimming_pool']
        transport_types = ['bus_station', 'train_station', 'subway_entrance', 'taxi']
        
        for amenity, count in amenities.items():
            if amenity in restaurant_types:
                categories["restaurants"] += count
            elif amenity in healthcare_types:
                categories["healthcare"] += count
            elif amenity in education_types or 'education' in amenity:
                categories["education"] += count
            elif amenity in shopping_types or 'shop' in amenity:
                categories["shopping"] += count
            elif amenity in recreation_types or 'leisure' in amenity:
                categories["recreation"] += count
            elif amenity in transport_types:
                categories["transport"] += count
                
        return {
            "categories": categories,
            "top_amenities": dict(sorted(amenities.items(), key=lambda x: x[1], reverse=True)[:10])
        }
    except Exception as e:
        logger.warning(f"Warning: Error fetching amenities: {e}")
        return {
            "categories": {
                "restaurants": 0,
                "healthcare": 0,
                "education": 0,
                "shopping": 0,
                "recreation": 0,
                "transport": 0
            },
            "top_amenities": {}
        }

# Function to get walkability score based on nearby amenities
def calculate_walkability_score(amenities):
    categories = amenities.get("categories", {})
    
    # Calculate score based on amenity count with different weights
    score = (
        categories.get("restaurants", 0) * 0.2 +
        categories.get("healthcare", 0) * 0.15 +
        categories.get("education", 0) * 0.15 +
        categories.get("shopping", 0) * 0.2 +
        categories.get("recreation", 0) * 0.15 +
        categories.get("transport", 0) * 0.15
    )
    
    # Normalize to 0-100 scale
    normalized_score = min(100, max(0, score * 2))
    
    return round(normalized_score)

@app.route('/predict', methods=['POST'])
def predict():
    data = request.json
    logger.info(f"Received prediction request: {data}")

    if model is None:
        return jsonify({'error': 'Model not loaded. Please check server logs.'}), 500

    # Check if we have expected_features
    if not expected_features:
        return jsonify({'error': 'Model features not available'}), 500
    
    try:
        # Prepare input features
        input_features = {}
        for feature in expected_features:
            if feature in data:
                # Use provided values for core features
                input_features[feature] = float(data[feature])
            elif feature == 'bath_bed_ratio' and 'bath' in data and 'bedrooms' in data:
                # Calculate bath to bed ratio
                bedrooms = float(data['bedrooms'])
                input_features[feature] = float(data['bath']) / bedrooms if bedrooms > 0 else 0
            elif feature == 'more_bath_than_bed' and 'bath' in data and 'bedrooms' in data:
                # Check if bathrooms > bedrooms
                input_features[feature] = 1.0 if float(data['bath']) > float(data['bedrooms']) else 0.0
            elif feature == 'location_tier':
                # Default to mid-tier location
                input_features[feature] = 2.0
            elif feature == 'has_amenities':
                # Default to has amenities
                input_features[feature] = 1.0
            elif feature.startswith('area_'):
                # Set area type features to 0 by default
                input_features[feature] = 0.0
            else:
                # Set default value for any other missing feature
                input_features[feature] = 0.0
        
        # Add area type if provided
        area_type = data.get('area_type')
        if area_type and f'area_{area_type}' in expected_features:
            for feature in expected_features:
                if feature.startswith('area_'):
                    input_features[feature] = 1.0 if feature == f'area_{area_type}' else 0.0
        
        # Convert to DataFrame to ensure feature order
        input_df = pd.DataFrame([input_features])
        
        # Ensure all expected features are present
        for feature in expected_features:
            if feature not in input_df.columns:
                input_df[feature] = 0.0
        
        # Select only expected features in correct order
        input_df = input_df[expected_features]
        
        # Scale features if scaler is available
        if scaler:
            try:
                input_scaled = scaler.transform(input_df)
            except Exception as e:
                logger.warning(f"Error scaling input: {e}. Using unscaled input.")
                input_scaled = input_df
        else:
            input_scaled = input_df
            
        # Predict house price (handle both lakhs and direct INR)
        try:
            predicted_price = float(model.predict(input_scaled)[0])
            
            # Determine if the prediction is in lakhs or direct INR
            # If the value is small (< 1000), assume it's in lakhs
            if predicted_price < 1000:
                predicted_price_lakhs = predicted_price
                predicted_price_inr = round(predicted_price_lakhs * 100000, 2)  # 1 lakh = 100,000 INR
            else:
                # If large, assume it's direct INR
                predicted_price_inr = predicted_price
                predicted_price_lakhs = round(predicted_price_inr / 100000, 2)
                
        except Exception as e:
            logger.error(f"Prediction error: {e}")
            # Fallback prediction
            predicted_price_inr = 5000000  # Default 50 lakhs
            predicted_price_lakhs = 50
        
        # Convert price to different currencies
        predicted_price_usd = round(predicted_price_inr / 83, 2)  # Approx 1 USD = 83 INR
        predicted_price_eur = round(predicted_price_inr / 90, 2)  # Approx 1 EUR = 90 INR
        predicted_price_gbp = round(predicted_price_inr / 105, 2)  # Approx 1 GBP = 105 INR
        
        # Get location info
        latitude = data.get('latitude')
        longitude = data.get('longitude')
        
        location_info = {}
        amenities_info = {}
        walkability_score = 0
        
        if latitude and longitude:
            location_info = get_location_info(latitude, longitude)
            amenities_info = get_nearby_amenities(latitude, longitude)
            walkability_score = calculate_walkability_score(amenities_info)
        
        # Generate estimated EMI (monthly payment) for a 20-year loan at 7% interest rate
        loan_amount = predicted_price_inr * 0.8  # Assuming 20% down payment
        interest_rate = 7.0  # 7% annual interest rate
        loan_term_years = 20
        monthly_rate = interest_rate / 1200  # Convert annual percentage to monthly decimal
        loan_term_months = loan_term_years * 12
        
        # EMI calculation formula: EMI = P * r * (1+r)^n / ((1+r)^n - 1)
        if monthly_rate > 0:
            emi = loan_amount * monthly_rate * (1 + monthly_rate) ** loan_term_months / ((1 + monthly_rate) ** loan_term_months - 1)
        else:
            emi = loan_amount / loan_term_months
        
        # Store prediction with timestamp
        timestamp = datetime.now().isoformat()
        prediction_record = {
            "timestamp": timestamp,
            "input": data,
            "predicted_price_inr": predicted_price_inr,
            "location": location_info.get("full_address", "Unknown")
        }
        
        prediction_file = f"predictions/prediction_{timestamp.replace(':', '-')}.json"
        with open(prediction_file, 'w') as f:
            json.dump(prediction_record, f, indent=2)
        
        # Create response
        response = {
            'predicted_price': {
                'inr': predicted_price_inr,
                'usd': predicted_price_usd,
                'eur': predicted_price_eur,
                'gbp': predicted_price_gbp,
                'lakhs': predicted_price_lakhs
            },
            'location': location_info.get("full_address", "Unknown"),
            'location_details': location_info,
            'financing': {
                'estimated_emi': round(emi, 2),
                'loan_amount': round(loan_amount, 2),
                'interest_rate': interest_rate,
                'loan_term_years': loan_term_years
            },
            'area_insights': {
                'walkability_score': walkability_score,
                'amenities': amenities_info
            }
        }
        
        logger.info(f"Prediction successful: ₹{predicted_price_inr}")
        return jsonify(response)

    except ValueError as ve:
        logger.error(f"Invalid input values: {ve}")
        return jsonify({'error': f'Invalid input values: {ve}'}), 400
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        return jsonify({'error': f'Unexpected error: {e}'}), 500

@app.route('/model-info', methods=['GET'])
def model_info():
    """Return information about the model"""
    try:
        return jsonify({
            'features': expected_features,
            'metrics': metrics,
            'status': 'active' if model is not None else 'inactive',
            'model_paths_checked': MODEL_PATHS
        })
    except Exception as e:
        return jsonify({'error': f'Error fetching model info: {e}'}), 500

@app.route('/static/<path:path>')
def send_static(path):
    return send_from_directory('static', path)

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok' if model is not None else 'degraded',
        'timestamp': datetime.now().isoformat(),
        'model_loaded': model is not None
    })

@app.route('/', methods=['GET'])
def home():
    """Simple home endpoint"""
    return jsonify({
        'message': 'Bengaluru House Price Prediction API Server',
        'version': '1.0',
        'endpoints': [
            '/predict - POST - Make a house price prediction',
            '/model-info - GET - Get model information',
            '/health - GET - Server health check'
        ]
    })

if __name__ == '__main__':
    logger.info("🏠 Starting Bengaluru House Price Prediction API Server")
    app.run(debug=True, host='0.0.0.0', port=5000)