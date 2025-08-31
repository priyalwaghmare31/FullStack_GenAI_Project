from flask import Flask, render_template_string, request
import joblib
import pandas as pd
import random  # Added for random bubble positions

app = Flask(__name__)

# Load saved model and preprocessor
try:
    model = joblib.load("customer_segmentation_model.pkl")
    preprocessor = joblib.load("preprocessor.pkl")
    print("Model and preprocessor loaded successfully!")
except Exception as e:
    model = None
    preprocessor = None
    print(f"Error loading model/preprocessor: {e}")

# HTML Template
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Customer Segmentation Predictor</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: linear-gradient(to bottom, #000000, #001f4d); /* Black to navy blue */
            color: white;
            text-align: center;
            margin: 0;
            padding: 0;
            height: 100vh;
            overflow: hidden;
        }
        h1 { margin-top: 20px; }
        .form-container {
            background: rgba(0, 0, 50, 0.7); /* Transparent navy form background */
            padding: 20px;
            border-radius: 15px;
            width: 400px;
            margin: 40px auto;
            box-shadow: 0px 4px 10px rgba(0,0,0,0.3);
            backdrop-filter: blur(10px);
        }
        input, select {
            width: 90%;
            padding: 10px;
            margin: 10px;
            border-radius: 10px;
            border: none;
        }
        button {
            background: #00c6ff;
            border: none;
            padding: 12px 25px;
            border-radius: 25px;
            cursor: pointer;
            font-size: 16px;
            color: black;
            font-weight: bold;
        }
        button:hover { background: #0072ff; color: white; }

        .bubbles {
            position: absolute;
            width: 100%;
            height: 100%;
            top: 0; left: 0;
            overflow: hidden;
            z-index: -1;
        }
        .bubble {
            position: absolute;
            bottom: -150px;
            background: rgba(255, 255, 255, 0.2);
            border-radius: 50%;
            animation: rise 20s infinite ease-in;
        }
        @keyframes rise {
            0% { transform: translateY(0) scale(1); }
            100% { transform: translateY(-110vh) scale(1.5); }
        }
    </style>
</head>
<body>
    <h1>Customer Segmentation Predictor</h1>
    <div class="form-container">
        <form action="/predict" method="POST">
            <label>Customer ID:</label><br>
            <input type="text" name="CustomerID" placeholder="Enter Customer ID" required><br>

            <label>Gender:</label><br>
            <select name="Genre">
                <option value="Male">Male</option>
                <option value="Female">Female</option>
            </select><br>

            <label>Age:</label><br>
            <input type="number" name="Age" required><br>

            <label>Annual Income (k$):</label><br>
            <input type="number" name="Annual Income (k$)" required><br>

            <label>Spending Score (1-100):</label><br>
            <input type="number" name="Spending Score (1-100)" required><br>

            <button type="submit">Predict Cluster</button>
        </form>

        {% if prediction is not none %}
            <h2>Customer ID: {{ customer_id }}</h2>
            <h2>Predicted Cluster: {{ prediction }}</h2>
        {% endif %}
    </div>

    <div class="bubbles">
        {% for i in range(20) %}
        <div class="bubble" style="
            left: {{ random.randint(0, 95) }}%;
            width: {{ 20 + (i % 10) * 5 }}px;
            height: {{ 20 + (i % 10) * 5 }}px;
            animation-duration: {{ 10 + (i % 10) }}s;
        "></div>
        {% endfor %}
    </div>
</body>
</html>
"""

@app.route("/", methods=["GET"])
def home():
    return render_template_string(HTML_TEMPLATE, prediction=None, customer_id=None, random=random)

@app.route("/predict", methods=["POST"])
def predict():
    prediction = None
    customer_id = request.form["CustomerID"]

    try:
        input_data = pd.DataFrame([{
            "Genre": request.form["Genre"],
            "Age": int(request.form["Age"]),
            "Annual Income (k$)": float(request.form["Annual Income (k$)"]),
            "Spending Score (1-100)": float(request.form["Spending Score (1-100)"])
        }])

        processed = preprocessor.transform(input_data)
        cluster = model.predict(processed)[0]
        prediction = int(cluster)

    except Exception as e:
        prediction = f"Error during prediction: {e}"

    return render_template_string(HTML_TEMPLATE, prediction=prediction, customer_id=customer_id, random=random)

if __name__ == "__main__":
    app.run(debug=True)
