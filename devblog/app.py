from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_mysqldb import MySQL
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = " "

# MySQL
app.config["MYSQL_HOST"] = "localhost"
app.config["MYSQL_USER"] = "root"
app.config["MYSQL_PASSWORD"] = " "  #your password if you have
app.config["MYSQL_DB"] = "devblog2"
app.config["MYSQL_CURSORCLASS"] = "DictCursor"

mysql = MySQL(app)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        # Simple rules for registerrr
        if len(username) < 4:
            flash("Username must be at least 4 characters long.")
            return redirect(url_for("register"))

        if len(password) < 6:
            flash("Password must be at least 6 characters long.")
            return redirect(url_for("register"))

        hashed_password = generate_password_hash(password)

        cur = mysql.connection.cursor()
        cur.execute(
            "INSERT INTO userssss(name, username, email, password) VALUES(%s,%s,%s,%s)",
            (name, username, email, hashed_password)
        )
        mysql.connection.commit()
        cur.close()

        flash("Registration successful! You can now login.")
        return redirect(url_for("login"))

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        cur = mysql.connection.cursor()
        result = cur.execute("SELECT * FROM userssss WHERE username=%s", (username,))
        user = cur.fetchone()
        cur.close()

        if result > 0 and check_password_hash(user["password"], password):
            session["logged_in"] = True
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid username or password!")

    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "logged_in" not in session:
        return redirect(url_for("login"))

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM posts")
    posts = cur.fetchall()
    cur.close()

    return render_template("dashboard.html", posts=posts)

@app.route("/add_post", methods=["GET", "POST"])
def add_post():
    if "logged_in" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        title = request.form["title"]
        content = request.form["content"]

        cur = mysql.connection.cursor()
        cur.execute(
            "INSERT INTO posts(title, content, user_id) VALUES(%s,%s,%s)",
            (title, content, session["user_id"])
        )
        mysql.connection.commit()
        cur.close()

        flash("Post added successfully!")
        return redirect(url_for("dashboard"))

    return render_template("add_post.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have successfully logged out.")
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)
