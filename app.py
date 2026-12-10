from flask import Flask, jsonify, render_template, request, redirect, url_for, session, flash
from urllib.request import urlopen
from urllib.parse import urlencode
import json
import os

import users

app = Flask(__name__)
# Needed so Flask can sign the session cookie that remembers who is logged in.
app.secret_key = os.environ.get("SECRET_KEY", "cst205-dev-secret-change-me")

THEMEALDB_URL = "https://www.themealdb.com/api/json/v1/1"


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if users.check_login(username, password):
            session["username"] = users.normalize(username)
            return redirect(url_for("search"))

        flash("Incorrect username or password.", "error")
        return render_template("login.html", username=username)

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        error = users.create_user(username, password, confirm)
        if error:
            flash(error, "error")
            return render_template("register.html", username=username)

        flash("Account created! You can log in now.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/logout")
def logout():
    session.pop("username", None)
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))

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