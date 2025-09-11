import joblib

# Load the trained model
model = joblib.load("scam_detector.pkl")

# Sample messages to test
test_messages = [
    "Click here to win a free laptop!",
    "Let's meet at 5pm near the cafe.",
    "Urgent: Your bank account is locked. Verify now!",
    "Reminder: project deadline is tomorrow"
]

# Make predictions
for msg in test_messages:
    prediction = model.predict([msg])[0]
    print(f"📝 Message: {msg}")
    print(f"🔍 Prediction: {prediction}")
    print("-" * 50)
