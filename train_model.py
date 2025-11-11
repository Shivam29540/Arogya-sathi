# train_model.py
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
import joblib

# Step 1: Load dataset
data = pd.read_csv("Training.csv")
print("Shape (rows, cols):", data.shape)

# Step 2: Split into features and target
X = data.drop(columns=["prognosis"])
y = data["prognosis"]

# Step 3: Train-test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Step 4: Train Random Forest model
rf = RandomForestClassifier(n_estimators=100, random_state=42)
rf.fit(X_train, y_train)

# Step 5: Evaluate
train_acc = rf.score(X_train, y_train)
test_acc = rf.score(X_test, y_test)
cv_scores = cross_val_score(rf, X, y, cv=5)

print(f"\nTrain Accuracy: {train_acc}")
print(f"Test Accuracy: {test_acc}")
print(f"5-fold CV accuracies: {cv_scores}")
print(f"5-fold CV mean accuracy: {cv_scores.mean()}")

# Step 6: Save model and feature columns
joblib.dump(rf, "disease_prediction_model.pkl")
joblib.dump(X.columns.tolist(), "symptom_columns.pkl")

print("\n✅ Model and symptom columns saved successfully!")
print("Files created:")
print(" - disease_prediction_model.pkl")
print(" - symptom_columns.pkl")

