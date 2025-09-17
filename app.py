from flask import Flask, render_template, request, redirect, url_for, session, g, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "supersecretkey"

DATABASE = "aarogyam.db"

# ---------------- DB Helper ----------------
def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()

# ---------------- DB Initialization ----------------
def init_db():
    if not os.path.exists(DATABASE):
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()

        # Users table
        c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            weight TEXT,
            height TEXT,
            body_type TEXT,
            goal TEXT,
            age TEXT,
            workout TEXT,
            activity TEXT
        )
        ''')

        # Meals table
        c.execute('''
        CREATE TABLE IF NOT EXISTS meals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            food_item TEXT,
            protein REAL,
            carbs REAL,
            fat REAL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
        ''')

        conn.commit()
        conn.close()
        print("Database initialized.")

# ---------------- Routes ----------------
@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("mealplan"))
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = get_db()
        user = db.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password)).fetchone()

        if user:
            session["user_id"] = user["id"]
            return redirect(url_for("mealplan"))
        else:
            flash("Invalid credentials", "error")

    return render_template("login.html")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        weight = request.form["weight"]
        height = request.form["height"]
        body_type = request.form["body_type"]
        goal = request.form["goal"]
        age = request.form["age"]
        workout = request.form["workout"]
        activity = request.form["activity"]

        db = get_db()
        try:
            db.execute(
                "INSERT INTO users (username, password, weight, height, body_type, goal, age, workout, activity) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (username, password, weight, height, body_type, goal, age, workout, activity),
            )
            db.commit()
            flash("Signup successful! Please login.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("Username already exists!", "error")

    return render_template("signup.html")

@app.route("/mealplan")
def mealplan():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template("mealplan.html")

@app.route("/profile")
def profile():
    if "user_id" not in session:
        return redirect(url_for("login"))

    db = get_db()
    user = db.execute("SELECT * FROM users WHERE id=?", (session["user_id"],)).fetchone()
    return render_template("profile.html", user=user)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ---------------- Run App ----------------
if __name__ == "__main__":
    init_db()
    app.run(debug=True)
