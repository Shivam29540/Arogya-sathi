# aarogya_saathi.py
# Robust backend helpers for Aarogya Saathi
# - loads model & symptom columns (with fallbacks)
# - reads CSVs while dropping unnamed index columns
# - provides get_recommendations(disease_name) used by app.py or console

import os
import ast
import joblib
import pandas as pd

# ---------------------------
# Utility: safe read & normalize (drops Unnamed columns)
# ---------------------------
def safe_normalize_read(path):
    """
    Read CSV if exists. Drop columns that start with 'unnamed'.
    Normalize column names to lowercase stripped strings.
    Returns DataFrame (empty DataFrame if file missing / read error).
    """
    if not os.path.exists(path):
        # return empty df to avoid None checks downstream
        return pd.DataFrame()
    try:
        df = pd.read_csv(path)
    except Exception as e:
        print(f"Error reading {path}: {e}")
        return pd.DataFrame()
    # drop Unnamed columns often coming from CSV exports
    df = df.loc[:, ~df.columns.str.lower().str.startswith("unnamed")]
    # normalize column names
    df.columns = [str(c).strip().lower() for c in df.columns]
    return df

# ---------------------------
# Load datasets (expected in same folder)
# ---------------------------
diets_df = safe_normalize_read("diets.csv")
workout_df = safe_normalize_read("workout_df.csv")
precautions_df = safe_normalize_read("precautions_df.csv")
medications_df = safe_normalize_read("medications.csv")
description_df = safe_normalize_read("description.csv")

# ---------------------------
# Load model & symptom columns with flexible filenames
# ---------------------------
def load_model_and_columns():
    # try multiple likely model filenames
    model = None
    for mf in ["disease_prediction_model.pkl", "model_random_forest.pkl", "model_random_f.pkl", "model_random_fo.pkl"]:
        if os.path.exists(mf):
            try:
                model = joblib.load(mf)
                print(f"Loaded model from: {mf}")
                break
            except Exception as e:
                print(f"Found {mf} but failed to load: {e}")
    if model is None:
        raise FileNotFoundError("No trained model .pkl found. Please run training script to create model file.")

    # try multiple column files
    columns = None
    for cf in ["symptom_columns.pkl", "symptom_column.pkl", "symptom_columns_list.pkl", "symptom_column_list.pkl"]:
        if os.path.exists(cf):
            try:
                columns = joblib.load(cf)
                print(f"Loaded symptom columns from: {cf}")
                break
            except Exception as e:
                print(f"Found {cf} but failed to load: {e}")

    # if still not found, try to infer from Training.csv
    if columns is None:
        if os.path.exists("Training.csv"):
            try:
                tmp = pd.read_csv("Training.csv", nrows=1)
                cols = tmp.columns.tolist()
                columns = [c for c in cols[:-1]]  # assume last column is prognosis
                print("Inferred symptom columns from Training.csv header.")
            except Exception as e:
                raise FileNotFoundError("Cannot infer symptom columns from Training.csv: " + str(e))
        else:
            raise FileNotFoundError("symptom_columns.pkl not found AND Training.csv missing. Cannot infer columns.")

    # ensure list of strings
    columns = [str(c) for c in columns]
    return model, columns

# load at import time for convenience
try:
    model, symptom_columns = load_model_and_columns()
except Exception as e:
    # don't crash at import-time in environments where training hasn't been run;
    # raise only when user tries to predict.
    model = None
    symptom_columns = None
    print("Warning: model/columns not loaded at import time:", e)

# ---------------------------
# Helpers for robust matching & extraction
# ---------------------------
def find_col(df, keywords):
    """Return first column name that contains any keyword (keywords lowercased)."""
    if df is None or df.empty:
        return None
    for kw in keywords:
        for c in df.columns:
            if kw in c:
                return c
    return None

def extract_cell(cell):
    """Normalize a DataFrame cell to either list of strings or a string."""
    if pd.isna(cell):
        return None
    if isinstance(cell, list):
        return cell
    if isinstance(cell, str):
        s = cell.strip()
        # try parse Python-like list strings: "['a','b']"
        if s.startswith("[") and s.endswith("]"):
            try:
                parsed = ast.literal_eval(s)
                return parsed
            except Exception:
                pass
        # comma-separated values => list
        if "," in s and len(s.split(",")) <= 50:
            return [x.strip() for x in s.split(",") if x.strip()]
        return s
    return cell

# detect disease column names and content columns in each df
d_col_diets = find_col(diets_df, ["disease", "prognosis", "name"]) if not diets_df.empty else None
diet_col = find_col(diets_df, ["diet", "diets", "food", "recommend"]) if not diets_df.empty else None

d_col_workout = find_col(workout_df, ["disease", "prognosis", "name"]) if not workout_df.empty else None
workout_col = find_col(workout_df, ["workout", "exercise", "exercises", "workout_recom"]) if not workout_df.empty else None

d_col_prec = find_col(precautions_df, ["disease", "prognosis", "name"]) if not precautions_df.empty else None
prec_col = find_col(precautions_df, ["precaution", "precautions", "advice"]) if not precautions_df.empty else None

d_col_meds = find_col(medications_df, ["disease", "prognosis", "name"]) if not medications_df.empty else None
med_col = find_col(medications_df, ["medic", "medication", "medications", "drug", "drugs"]) if not medications_df.empty else None

d_col_desc = find_col(description_df, ["disease", "prognosis", "name"]) if not description_df.empty else None
desc_col = find_col(description_df, ["description", "desc", "details", "about", "info"]) if not description_df.empty else None

# print quick detection info (helpful when running console)
print("\nDetected columns (quick view):")
print("diets:", list(diets_df.columns)[:8])
print("workout:", list(workout_df.columns)[:8])
print("precautions:", list(precautions_df.columns)[:12])
print("medications:", list(medications_df.columns)[:8])
print("description:", list(description_df.columns)[:8])

# ---------------------------
# Main function: get_recommendations
# ---------------------------
def get_recommendations(disease_name):
    """
    Returns dict with keys: Diet, Workout, Precautions, Medications, Description.
    Each value is either a list (for multi items) or string for description.
    """
    d = str(disease_name).strip().lower()
    out = {}

    # Diet
    if d_col_diets and diet_col in diets_df.columns:
        try:
            match = diets_df[diets_df[d_col_diets].str.lower().str.strip() == d]
            if not match.empty:
                cell = extract_cell(match.iloc[0][diet_col])
                out["Diet"] = cell if cell else ["No diet entry found."]
            else:
                out["Diet"] = ["No diet found for this disease."]
        except Exception:
            out["Diet"] = ["No diet found (error while matching)."]
    else:
        out["Diet"] = ["Diet dataset/column not found."]

    # Workout
    if d_col_workout and workout_col in workout_df.columns:
        try:
            match = workout_df[workout_df[d_col_workout].str.lower().str.strip() == d]
            if not match.empty:
                cell = extract_cell(match.iloc[0][workout_col])
                out["Workout"] = cell if cell else ["No workout entry found."]
            else:
                out["Workout"] = ["No workout found for this disease."]
        except Exception:
            out["Workout"] = ["No workout found (error while matching)."]
    else:
        out["Workout"] = ["Workout dataset/column not found."]

    # Precautions (may be multiple columns like precaution_1..n)
    if d_col_prec:
        try:
            match = precautions_df[precautions_df[d_col_prec].str.lower().str.strip() == d]
            if not match.empty:
                # collect multiple precaution-like columns if present
                pcols = [c for c in precautions_df.columns if "precaut" in c or "precaution" in c]
                if pcols:
                    vals = [str(match.iloc[0][c]).strip() for c in pcols if pd.notna(match.iloc[0][c])]
                    out["Precautions"] = [v for v in vals if v and v.lower() not in ("nan","none")]
                elif prec_col and prec_col in precautions_df.columns:
                    cell = extract_cell(match.iloc[0][prec_col])
                    out["Precautions"] = cell if cell else ["No precautions entry found."]
                else:
                    out["Precautions"] = ["No precautions found."]
            else:
                out["Precautions"] = ["No precautions found for this disease."]
        except Exception:
            out["Precautions"] = ["No precautions found (error while matching)."]
    else:
        out["Precautions"] = ["Precautions dataset/column not found."]

    # Medications
    if d_col_meds and med_col in medications_df.columns:
        try:
            match = medications_df[medications_df[d_col_meds].str.lower().str.strip() == d]
            if not match.empty:
                cell = extract_cell(match.iloc[0][med_col])
                out["Medications"] = cell if cell else ["No medications entry found."]
            else:
                out["Medications"] = ["No medications found for this disease."]
        except Exception:
            out["Medications"] = ["No medications found (error while matching)."]
    else:
        out["Medications"] = ["Medications dataset/column not found."]

    # Description
    if d_col_desc and desc_col in description_df.columns:
        try:
            match = description_df[description_df[d_col_desc].str.lower().str.strip() == d]
            if not match.empty:
                cell = extract_cell(match.iloc[0][desc_col])
                out["Description"] = cell if cell else "No description entry found."
            else:
                out["Description"] = "No description found for this disease."
        except Exception:
            out["Description"] = "No description found (error while matching)."
    else:
        out["Description"] = "Description dataset/column not found."

    return out

# ---------------------------
# Console test entrypoint (when run directly)
# ---------------------------
if __name__ == "__main__":
    # ensure model & columns loaded
    if model is None or symptom_columns is None:
        try:
            model, symptom_columns = load_model_and_columns()
        except Exception as e:
            raise RuntimeError("Model/columns not available: " + str(e))

    print("\n--- Aarogya Saathi (Console) ---")
    print("Enter symptoms separated by commas OR press Enter to use sample test.")
    s = input("Symptoms: ").strip()
    if not s:
        input_symptoms = ["itching", "skin_rash", "nodal_skin_eruptions"]
    else:
        input_symptoms = [x.strip().replace(" ", "_") for x in s.split(",") if x.strip()]

    # validate symptom columns presence
    if not symptom_columns:
        raise RuntimeError("Symptom columns list is empty - cannot build input vector.")

    input_vector = [1 if col in input_symptoms else 0 for col in symptom_columns]
    predicted = model.predict([input_vector])[0]
    print("\nPredicted Disease:", predicted)

    recs = get_recommendations(predicted)
    for k, v in recs.items():
        print(f"\n{k}:")
        if isinstance(v, list):
            for item in v:
                print(" -", item)
        else:
            print(" ", v)

    print("\n--- End ---")
