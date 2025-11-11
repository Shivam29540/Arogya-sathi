
# app.py
from flask import Flask, render_template, request, jsonify
import joblib, os, pandas as pd
from aarogya_saathi import get_recommendations  # reuse your helper (robust version)

app = Flask(__name__, static_folder="static", template_folder="templates")

# --- Load model and symptom columns (support multiple names) ---
model = None
for fname in ["disease_prediction_model.pkl","model_random_forest.pkl","model_random_fo.pkl","model_random_f.pkl"]:
    if os.path.exists(fname):
        model = joblib.load(fname); print("Loaded model:", fname); break
if model is None:
    raise FileNotFoundError("Trained model .pkl not found. Run training script.")

# load symptom columns
symptom_columns = None
for cf in ["symptom_columns.pkl","symptom_column.pkl","symptom_columns_list.pkl","symptom_column_list.pkl"]:
    if os.path.exists(cf):
        symptom_columns = joblib.load(cf); print("Loaded columns:", cf); break
if symptom_columns is None:
    # try infer from Training.csv header
    if os.path.exists("Training.csv"):
        tmp = pd.read_csv("Training.csv", nrows=1)
        cols = tmp.columns.tolist()
        symptom_columns = cols[:-1]
        print("Inferred symptom columns from Training.csv")
    else:
        raise FileNotFoundError("symptom columns not found and Training.csv missing.")

# normalize symptom names for frontend suggestions
symptom_list = [str(s) for s in symptom_columns]

@app.route("/")
def index():
    # pass symptoms list to template
    return render_template("index.html", symptoms=symptom_list)

@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json()
    symptoms = data.get("symptoms", [])
    # normalize
    symptoms = [s.strip().replace(" ", "_") for s in symptoms if s.strip()]
    # build input vector
    input_vec = [1 if col in symptoms else 0 for col in symptom_columns]
    pred = model.predict([input_vec])[0]
    recs = get_recommendations(pred)  # returns dict with Diet/Workout/Precautions/Medications/Description
    # Ensure JSON-serializable (convert numpy, pandas types)
    def clean(v):
        if isinstance(v, (list,tuple)):
            return [str(x) for x in v]
        return str(v)
    recs_clean = {k: clean(v) for k,v in recs.items()}
    return jsonify({"disease": str(pred), "recommendations": recs_clean})

if __name__ == "__main__":
    app.run(debug=True)
