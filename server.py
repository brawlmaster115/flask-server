ffrom flask import Flask, request
import pandas as pd
import os
import glob

app = Flask(__name__)

DB_FOLDER = "excel"  # folder for your Excel files
all_users = []

def load_excel_files():
    """Load all Excel files in the folder"""
    all_users.clear()
    files = glob.glob(os.path.join(DB_FOLDER, "*.xlsx"))

    for file_path in files:
        try:
            df = pd.read_excel(file_path, header=None)

            # Find header row containing "Matricule"
            header_row = None
            for i in range(len(df)):
                if df.iloc[i].astype(str).str.contains("Matricule", case=False, na=False).any():
                    header_row = i
                    break

            if header_row is None:
                continue

            df.columns = df.iloc[header_row]
            df = df[(header_row + 1):]
            df.columns = df.columns.astype(str).str.strip().str.lower()

            df["matricule"] = (
                df["matricule"]
                .astype(str)
                .str.replace(".0", "", regex=False)
                .str.strip()
            )

            for _, row in df.iterrows():
                all_users.append(str(row["matricule"]).strip())

        except Exception as e:
            print(f"Error reading {file_path}: {e}")

load_excel_files()

@app.route("/")
def home():
    return "Server is running!"

@app.route("/login", methods=["POST"])
def login():
    data = request.json
    matricule = str(data.get("matricule")).strip()

    if matricule in all_users:
        return {"success": True}
    else:
        return {"success": False}

if __name__ == "__main__":
    # Replit automatically sets PORT environment variable
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)

# REQUIRED for Render
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
