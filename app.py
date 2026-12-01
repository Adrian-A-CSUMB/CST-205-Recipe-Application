from flask import Flask, jsonify, render_template

app = Flask(__name__)
app.config['KEY'] = 'team_01'

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/login")
def login():
    pass

@app.route("/api/items")
def get_items():
    return jsonify([{"id": 1, "name": "Item One"}])

if __name__ == "__main__":
    app.run(debug=True)
