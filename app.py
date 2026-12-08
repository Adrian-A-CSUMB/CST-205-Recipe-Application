from flask import Flask, jsonify, render_template, request
from urllib.request import urlopen
from urllib.parse import urlencode
import json

app = Flask(__name__)

THEMEALDB_URL = "https://www.themealdb.com/api/json/v1/1"


@app.route("/")
def home():
    return render_template("home.html")

@app.route('/login')
def login():
    return render_template("login.html")

@app.route('/search')
def search():
    return render_template('index.html')


@app.route("/api/meals")
def get_meals():
    search_term = request.args.get("search", "").strip()

    if not search_term:
        return jsonify({"error": "Please provide a search term"}), 400

    query = urlencode({"s": search_term})
    api_url = f"{THEMEALDB_URL}/search.php?{query}"

    try:
        with urlopen(api_url, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))

        return jsonify(data)

    except Exception as error:
        return jsonify({"error": str(error)}), 500


@app.route("/api/random-meal")
def get_random_meal():
    try:
        with urlopen(f"{THEMEALDB_URL}/random.php", timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))

        return jsonify(data)

    except Exception as error:
        return jsonify({"error": str(error)}), 500


if __name__ == "__main__":
    app.run(debug=True)