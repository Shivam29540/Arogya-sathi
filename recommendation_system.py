import pandas as pd

# Step 1 — Load datasets
diets_df = pd.read_csv("diets.csv")
workout_df = pd.read_csv("workout_df.csv")

# Step 2 — Normalize disease names (lowercase for easy matching)
diets_df['Disease'] = diets_df['Disease'].str.lower().str.strip()
workout_df['disease'] = workout_df['disease'].str.lower().str.strip()

# Step 3 — Get recommendation function
def get_recommendations(disease):
    disease = disease.lower().strip()
    result = {}

    # Diet recommendations
    diet_match = diets_df[diets_df['Disease'] == disease]
    if not diet_match.empty:
        result["Diet"] = eval(diet_match.iloc[0]["Diet"])
    else:
        result["Diet"] = ["No specific diet found."]

    # Workout recommendations
    workout_match = workout_df[workout_df['disease'] == disease]
    if not workout_match.empty:
        result["Workout"] = [x for x in workout_match["workout"].dropna().tolist()]
    else:
        result["Workout"] = ["No specific workouts found."]

    return result

# Step 4 — Test it
if __name__ == "__main__":
    disease_input = input("Enter predicted disease: ")
    recs = get_recommendations(disease_input)

    print("\n🍎 Diet Recommendations:")
    for i in recs["Diet"]:
        print(" -", i)

    print("\n💪 Workout Recommendations:")
    for i in recs["Workout"]:
        print(" -", i)
