from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import string
import random
import validators

app = Flask(__name__)

# Database connection
def get_db():
    return sqlite3.connect("urls.db")

# Create table
with get_db() as db:
    db.execute("""
        CREATE TABLE IF NOT EXISTS urls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            original_url TEXT,
            short_url TEXT
        )
    """)

# Generate short URL
def generate_short_url():
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(6))

@app.route("/", methods=["GET", "POST"])
def home():
    short_url = None
    error = None

    if request.method == "POST":
        original_url = request.form["url"]

        if not validators.url(original_url):
            error = "Invalid URL! Please enter a valid one."
        else:
            short_code = generate_short_url()
            short_url = request.host_url + short_code

            with get_db() as db:
                db.execute(
                    "INSERT INTO urls (original_url, short_url) VALUES (?, ?)",
                    (original_url, short_url)
                )

    return render_template("index.html", short_url=short_url, error=error)

@app.route("/<short_code>")
def redirect_url(short_code):
    with get_db() as db:
        result = db.execute(
            "SELECT original_url FROM urls WHERE short_url LIKE ?",
            ('%' + short_code,)
        ).fetchone()

    if result:
        return redirect(result[0])
    return "URL not found"

@app.route("/history")
def history():
    with get_db() as db:
        urls = db.execute("SELECT * FROM urls").fetchall()
    return render_template("history.html", urls=urls)

if __name__ == "__main__":
    app.run(debug=True)
