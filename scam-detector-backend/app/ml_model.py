import joblib
from pathlib import Path

# Define the path to the model file relative to this file
MODEL_PATH = Path(__file__).parent / "model" / "scam_detector_pt2.pkl"

# Load the model once when this module is imported
model = joblib.load(MODEL_PATH)

def predict_text(text: str) -> str:
    """
    Predict if the given text (URL or message) is scam or not.
    
    Args:
        text (str): The input text to classify.
    
    Returns:
        str: The predicted label (e.g., 'scam' or 'not_scam').
    """
    prediction = model.predict([text])[0]
    return prediction
