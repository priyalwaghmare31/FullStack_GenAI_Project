from flask import Blueprint, request, jsonify
import joblib
import pandas as pd
import os

segmentation_bp = Blueprint('segmentation', __name__)

# Corrected paths: same folder as segmentation.py
base_path = os.path.dirname(__file__)
model_path = os.path.join(base_path, 'kmeans_model.pkl')
preprocessor_path = os.path.join(base_path, 'preprocessor.pkl')

try:
    kmeans_model = joblib.load(model_path)
    preprocessor = joblib.load(preprocessor_path)
except FileNotFoundError as e:
    print(f"Error loading model/preprocessor: {e}")
    kmeans_model = None
    preprocessor = None

# Personas (same as before)
PERSONA_DESCRIPTIONS = {
    0: {"name": "Budget-Conscious Shoppers", "description": "Moderate income, careful spenders.",
        "characteristics": ["Price-sensitive", "Value-oriented", "Practical purchases", "Budget planners"],
        "marketing_strategy": "Focus on discounts and value"},
    1: {"name": "High-Value Customers", "description": "Affluent, high spenders.",
        "characteristics": ["High income", "Frequent buyers", "Brand loyal", "Quality-focused"],
        "marketing_strategy": "Premium products & exclusive offers"},
    2: {"name": "Young Professionals", "description": "Young adults with selective spending.",
        "characteristics": ["Tech-savvy", "Trend-conscious", "Social media active", "Experience-oriented"],
        "marketing_strategy": "Digital campaigns & trendy products"},
    3: {"name": "Conservative Spenders", "description": "High income but conservative spenders.",
        "characteristics": ["Risk-averse", "Traditional", "Quality > quantity", "Long-term planners"],
        "marketing_strategy": "Emphasize durability & quality"},
    4: {"name": "Impulse Buyers", "description": "Spontaneous spenders.",
        "characteristics": ["Spontaneous", "Emotion-driven", "Variety-seeking", "Quick decision makers"],
        "marketing_strategy": "Limited-time offers & variety"}
}

@segmentation_bp.route('/predict', methods=['POST'])
def predict_segment():
    if not kmeans_model or not preprocessor:
        return jsonify({'error': 'Model not loaded properly'}), 500
    
    try:
        data = request.get_json()
        required_fields = ['age', 'annual_income', 'spending_score', 'gender']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing field: {field}'}), 400

        input_df = pd.DataFrame({
            'Age': [data['age']],
            'Annual Income (k$)': [data['annual_income']],
            'Spending Score (1-100)': [data['spending_score']],
            'Gender': [data['gender']]
        })

        X_processed = preprocessor.transform(input_df)
        cluster = kmeans_model.predict(X_processed)[0]
        persona = PERSONA_DESCRIPTIONS.get(cluster, {"name": f"Cluster {cluster}", "description": "Unknown"})

        return jsonify({'cluster': int(cluster), 'persona': persona, 'input_data': data})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@segmentation_bp.route('/personas', methods=['GET'])
def get_all_personas():
    return jsonify({'personas': PERSONA_DESCRIPTIONS, 'total_segments': len(PERSONA_DESCRIPTIONS)})

@segmentation_bp.route('/health', methods=['GET'])
def health_check():
    model_status = "loaded" if kmeans_model and preprocessor else "not loaded"
    return jsonify({'status': 'healthy', 'model_status': model_status})
