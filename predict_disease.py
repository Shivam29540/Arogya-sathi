import pandas as pd
import joblib

# Load trained model
rf = joblib.load("disease_prediction_model.pkl")

# Load dataset to get symptom columns
data = pd.read_csv("Training.csv")
symptom_columns = data.columns[:-1]  # all columns except prognosis

# Print available symptoms
print("🤒 Available Symptoms:")
for i, col in enumerate(symptom_columns):
    print(f"{i+1}. {col}")

# User input
user_input = input("\nEnter symptoms separated by commas:\n👉 ").lower().split(',')

# Create a zero vector for all symptoms
input_data = [0] * len(symptom_columns)

# Mark 1 for entered symptoms
for symptom in user_input:
    symptom = symptom.strip().replace(' ', '_')
    if symptom in symptom_columns:
        idx = list(symptom_columns).index(symptom)
        input_data[idx] = 1

# Predict disease
prediction = rf.predict([input_data])[0]
print(f"\n🩺 Predicted Disease: {prediction}")
