import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
import joblib

# Step 1: Load your CSV dataset
df = pd.read_csv("data.csv")

# Step 2: Split data into features and labels
X = df["text"]          # input messages
y = df["label"]         # scam or not_scam

# Step 3: Create a pipeline (vectorizer + classifier)
model = Pipeline([
    ("tfidf", TfidfVectorizer()),
    ("clf", LogisticRegression())
])

# Step 4: Train the model
model.fit(X, y)

# Step 5: Save the trained model to a file
joblib.dump(model, "scam_detector.pkl")
print("✅ Model trained and saved as scam_detector.pkl")
