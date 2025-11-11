# check_columns.py
import pandas as pd

files = ["diets.csv","workout_df.csv","precautions_df.csv","medications.csv","description.csv","Training.csv"]
for f in files:
    try:
        df = pd.read_csv(f)
        print("\nFILE:", f)
        print("COLUMNS:", df.columns.tolist())
        print("SAMPLE ROWS:")
        print(df.head(3).to_string(index=False))
    except Exception as e:
        print("\nFILE:", f, " -> ERROR:", e)
