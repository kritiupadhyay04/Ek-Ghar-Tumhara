# import pandas as pd
# import numpy as np
# import xgboost as xgb
# import joblib
# from sklearn.model_selection import train_test_split

# # Load dataset
# df = pd.read_csv(r"C:\Users\natan\Dropbox\PC\Downloads\Bengaluru_House_Data.csv")

# # Convert 'size' column to extract the number of bedrooms
# df['bedrooms'] = df['size'].apply(lambda x: int(str(x).split(' ')[0]) if ' ' in str(x) else 1)

# # Function to handle 'total_sqft' values (converting ranges to their average)
# def convert_sqft(sqft):
#     try:
#         if '-' in str(sqft):  
#             vals = list(map(float, str(sqft).split('-')))
#             return np.mean(vals)  
#         return float(sqft)  
#     except:
#         return None  

# # Apply conversion
# df['total_sqft'] = df['total_sqft'].apply(convert_sqft)

# # Drop rows with missing values
# df = df.dropna(subset=['total_sqft', 'bath', 'bedrooms', 'price'])

# # Convert 'total_sqft' column to float
# df['total_sqft'] = df['total_sqft'].astype(float)

# # ✅ Automatically detect numeric features (excluding target 'price')
# numeric_features = df.select_dtypes(include=[np.number]).columns.tolist()
# numeric_features.remove("price")  

# print(f"Selected Features for Training: {numeric_features}")

# # Define features (X) and target variable (y)
# X = df[numeric_features]
# y = df['price']

# # Train-test split
# X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# # Train XGBoost model
# model = xgb.XGBRegressor(objective='reg:squarederror', n_estimators=100)
# model.fit(X_train, y_train)

# # ✅ Correctly save the model & feature names as a dictionary
# model_data = {"model": model, "features": numeric_features}
# joblib.dump(model_data, "house_price_model.pkl")

# print("✅ Model trained and saved successfully!")
import pandas as pd
import numpy as np
import xgboost as xgb
import joblib
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, r2_score
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Create directories for artifacts if they don't exist
os.makedirs('models', exist_ok=True)
os.makedirs('plots', exist_ok=True)

print("🏠 Starting Bengaluru House Price Model Training...")

# Load dataset
df = pd.read_csv(r"C:\Users\natan\Dropbox\PC\Downloads\Bengaluru_House_Data.csv")
print(f"📊 Dataset loaded with {df.shape[0]} rows and {df.shape[1]} columns")

# Data cleaning and preprocessing
print("🧹 Starting data cleaning and preprocessing...")

# Convert 'size' column to extract the number of bedrooms
df['bedrooms'] = df['size'].apply(lambda x: int(str(x).split(' ')[0]) if pd.notnull(x) and ' ' in str(x) else None)

# Function to handle 'total_sqft' values (converting ranges to their average)
def convert_sqft(sqft):
    try:
        if '-' in str(sqft):  
            vals = list(map(float, str(sqft).split('-')))
            return np.mean(vals)  
        return float(sqft)  
    except:
        return None  

# Apply conversion
df['total_sqft'] = df['total_sqft'].apply(convert_sqft)

# Create price per square foot feature
df['price_per_sqft'] = df['price'] * 100000 / df['total_sqft']

# Extract area type as categorical feature
df['area_type'] = df['area_type'].fillna('Other')

# Create new feature: has_amenities (from availability column)
df['has_amenities'] = df['availability'].apply(lambda x: 0 if pd.isnull(x) or x == 'Not Ready' else 1)

# Create location tier feature (premium, mid, budget)
location_stats = df.groupby('location')['price'].mean().sort_values(ascending=False)
location_tier_map = {}

top_locations = location_stats.index[:20].tolist()
mid_locations = location_stats.index[20:80].tolist()

for location in df['location'].unique():
    if location in top_locations:
        location_tier_map[location] = 3  # Premium
    elif location in mid_locations:
        location_tier_map[location] = 2  # Mid-tier
    else:
        location_tier_map[location] = 1  # Budget

df['location_tier'] = df['location'].map(location_tier_map)

# Drop rows with missing values in essential columns
df = df.dropna(subset=['total_sqft', 'bath', 'bedrooms', 'price'])

# Filter out obvious outliers
df = df[(df['bedrooms'] > 0) & (df['bedrooms'] <= 10)]
df = df[(df['bath'] > 0) & (df['bath'] <= 10)]
df = df[(df['total_sqft'] > 300) & (df['total_sqft'] < 10000)]  # Reasonable sqft range
df = df[(df['price'] > 10) & (df['price'] < 500)]  # Price in lakhs (millions)

# Feature Engineering
print("🔧 Engineering new features...")

# Bath to bed ratio (luxury indicator)
df['bath_bed_ratio'] = df['bath'] / df['bedrooms']

# Create binary feature for properties with more bathrooms than bedrooms
df['more_bath_than_bed'] = (df['bath'] > df['bedrooms']).astype(int)

# One-hot encode area_type
area_type_dummies = pd.get_dummies(df['area_type'], prefix='area')
df = pd.concat([df, area_type_dummies], axis=1)

# Prepare features for model training
print("🔄 Preparing features for model training...")

# Core numeric features
numeric_features = ['total_sqft', 'bath', 'bedrooms', 'balcony', 
                   'bath_bed_ratio', 'more_bath_than_bed', 'location_tier', 'has_amenities']

# Add area type dummy columns
area_dummy_cols = [col for col in df.columns if col.startswith('area_')]
all_features = numeric_features + area_dummy_cols

# Clean up any remaining NaNs
for col in all_features:
    if col not in df.columns:
        print(f"Warning: {col} not found in dataframe")
    else:
        if df[col].dtype == 'object':
            df[col] = df[col].fillna('Unknown')
        else:
            df[col] = df[col].fillna(df[col].median())

# Ensure all feature columns exist
final_features = [f for f in all_features if f in df.columns]
print(f"✅ Selected Features for Training: {final_features}")

# Define features (X) and target variable (y)
X = df[final_features]
y = df['price']

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
print(f"📚 Training set size: {X_train.shape[0]}, Test set size: {X_test.shape[0]}")

# Feature scaling
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Model hyperparameter tuning with Grid Search
print("🔍 Performing hyperparameter tuning...")
param_grid = {
    'n_estimators': [100, 200],
    'max_depth': [3, 5, 7],
    'learning_rate': [0.01, 0.1]
}

xgb_model = xgb.XGBRegressor(objective='reg:squarederror')
grid_search = GridSearchCV(
    estimator=xgb_model,
    param_grid=param_grid,
    cv=3,
    n_jobs=-1,
    verbose=1,
    scoring='neg_mean_squared_error'
)

grid_search.fit(X_train_scaled, y_train)
best_model = grid_search.best_estimator_

print(f"✅ Best parameters: {grid_search.best_params_}")

# Evaluate model performance
y_pred = best_model.predict(X_test_scaled)
mse = mean_squared_error(y_test, y_pred)
rmse = np.sqrt(mse)
r2 = r2_score(y_test, y_pred)

print(f"📊 Model Evaluation:")
print(f"  - RMSE: {rmse:.2f} lakhs")
print(f"  - R² Score: {r2:.4f}")

# Generate feature importance plot
plt.figure(figsize=(10, 6))
xgb.plot_importance(best_model, max_num_features=10)
plt.title('Feature Importance for House Price Prediction')
plt.tight_layout()
plt.savefig('plots/feature_importance.png')

# Generate scatter plot of predictions vs actual
plt.figure(figsize=(10, 6))
plt.scatter(y_test, y_pred, alpha=0.5)
plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--')
plt.xlabel('Actual Price (lakhs)')
plt.ylabel('Predicted Price (lakhs)')
plt.title('Predicted vs Actual House Prices')
plt.savefig('plots/prediction_scatter.png')

# Save model, scaler, and feature names
model_data = {
    "model": best_model,
    "scaler": scaler,
    "features": final_features,
    "metrics": {
        "rmse": rmse,
        "r2": r2
    },
    "best_params": grid_search.best_params_
}

joblib.dump(model_data, "models/house_price_model.pkl")

print("✅ Model trained and saved successfully!")
print("📈 Plots saved in 'plots/' directory")