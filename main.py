import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
import joblib

# Load dataset
df = pd.read_csv("Mall_Customers.csv")
print("✅ Dataset loaded successfully!")
print("Columns found:", list(df.columns))

# Drop CustomerID (not useful for clustering)
df = df.drop(columns=["CustomerID"], errors="ignore")

# Define categorical and numerical columns
categorical = ["Genre"]
numerical = ["Age", "Annual Income (k$)", "Spending Score (1-100)"]

# Preprocessor
preprocessor = ColumnTransformer(
    transformers=[
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical),
        ("num", StandardScaler(), numerical),
    ]
)

# Create pipeline
pipeline = Pipeline([
    ("preprocessor", preprocessor),
    ("cluster", KMeans(n_clusters=5, random_state=42, n_init=10))
])

# Fit pipeline
pipeline.fit(df)

# Save both preprocessor and model separately
joblib.dump(pipeline.named_steps["cluster"], "customer_segmentation_model.pkl")
joblib.dump(pipeline.named_steps["preprocessor"], "preprocessor.pkl")

print("✅ Clustering complete. Model saved as customer_segmentation_model.pkl and preprocessor.pkl")
