from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import sqlite3
import os

app = Flask(__name__)
CORS(app)  # Enable CORS

DB_NAME = "food.db"

def get_db():
    return sqlite3.connect(DB_NAME)

# Create table if not exists
conn = get_db()
conn.execute("""
CREATE TABLE IF NOT EXISTS food (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    food_name TEXT,
    diet TEXT,
    taste TEXT,
    meal TEXT,
    places TEXT,
    image TEXT
)
""")
conn.commit()
conn.close()

# Serve the frontend
@app.route("/")
def home():
    return render_template("index.html")

# Add food via Postman/API
@app.route("/add", methods=["POST"])
def add_food():
    data = request.json
    required = ("food_name", "diet", "taste", "meal", "places", "image")
    if not all(k in data for k in required):
        return {"message": "Missing fields"}, 400
    
    conn = get_db()
    conn.execute(
        "INSERT INTO food (food_name, diet, taste, meal, places, image) VALUES (?, ?, ?, ?, ?, ?)",
        (data["food_name"], data["diet"], data["taste"], data["meal"], data["places"], data["image"])
    )
    conn.commit()
    conn.close()
    return {"message": "Food added successfully"}

# Recommend endpoint
@app.route("/recommend", methods=["POST"])
def recommend():
    user = request.json
    required = ("diet", "taste", "meal")
    if not all(k in user for k in required):
        return {"message": "Missing fields"}, 400

    conn = get_db()
    cursor = conn.execute(
        "SELECT food_name, diet, taste, meal, places, image FROM food WHERE diet=? AND taste=? AND meal=?",
        (user["diet"], user["taste"], user["meal"])
    )
    rows = cursor.fetchall()
    conn.close()

    foods = []
    for row in rows:
        foods.append({
            "food_name": row[0],
            "diet": row[1],
            "taste": row[2],
            "meal": row[3],
            "places": row[4],
            "image": row[5]
        })

    return jsonify(foods)

if __name__ == "__main__":
    app.run(debug=True)
