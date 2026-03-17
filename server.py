from flask import Flask, request, jsonify
import pandas as pd
import os
import glob

app = Flask(__name__)

DB_FOLDER = "excel"  # folder inside your project
all_users = []

def load_excel_files():
    global all_users
    all_users.clear()

    files = glob.glob(os.path.join(DB_FOLDER, "*.xlsx"))

    for file_path in files:
        try:
            df = pd.read_excel(file_path, header=None)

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
                user = row.to_dict()
                user["file_source"] = os.path.basename(file_path)
                all_users.append(user)

        except Exception as e:
            print(f"Error: {e}")

load_excel_files()


@app.route("/")
def home():
    return "Server is running!"


@app.route("/login", methods=["POST"])
def login():
    data = request.json
    matricule = str(data.get("matricule")).strip()

    for user in all_users:
        if str(user.get("matricule")).strip() == matricule:
            return jsonify({
                "success": True,
                "user": {
                    "name": user.get("nom & prenom", "Unknown"),
                    "email": user.get("email", ""),
                    "department": user.get("department", ""),
                    "file_source": user.get("file_source")
                }
            })

    return jsonify({
        "success": False,
        "message": "Matricule not found"
    })


# REQUIRED for Render
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)