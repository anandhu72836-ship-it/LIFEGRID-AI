from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from database import init_db, get_db, seed_demo_data
from ai_engine import analyze_emergency
from datetime import datetime

app = Flask(__name__, template_folder=".")
app.secret_key = "change-this-demo-secret-before-deployment"
app.config["DATABASE"] = "database/lifegrid.db"

init_db(app.config["DATABASE"])
seed_demo_data(app.config["DATABASE"])

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped

@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 6:
            flash("Enter your name, a valid email, and a password with at least 6 characters.", "error")
            return render_template("register.html")
        db = get_db(app.config["DATABASE"])
        try:
            cur = db.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (name, email, generate_password_hash(password))
            )
            db.commit()
            session["user_id"] = cur.lastrowid
            session["user_name"] = name
            return redirect(url_for("dashboard"))
        except Exception:
            flash("That email may already be registered. Please sign in.", "error")
        finally:
            db.close()
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        db = get_db(app.config["DATABASE"])
        user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        db.close()
        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            return redirect(url_for("dashboard"))
        flash("Incorrect email or password.", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    db = get_db(app.config["DATABASE"])
    emergencies = db.execute("""
        SELECT * FROM emergencies ORDER BY created_at DESC LIMIT 8
    """).fetchall()
    counts = {
        "total": db.execute("SELECT COUNT(*) FROM emergencies").fetchone()[0],
        "active": db.execute("SELECT COUNT(*) FROM emergencies WHERE status != 'Resolved'").fetchone()[0],
        "high": db.execute("SELECT COUNT(*) FROM emergencies WHERE priority = 'HIGH' AND status != 'Resolved'").fetchone()[0],
        "resolved": db.execute("SELECT COUNT(*) FROM emergencies WHERE status = 'Resolved'").fetchone()[0],
    }
    hospitals = db.execute("SELECT COUNT(*) FROM hospitals").fetchone()[0]
    ambulances = db.execute("SELECT COUNT(*) FROM ambulances WHERE status = 'Available'").fetchone()[0]
    db.close()
    return render_template("dashboard.html", emergencies=emergencies, counts=counts,
                           hospitals=hospitals, ambulances=ambulances)

@app.route("/emergency", methods=["GET", "POST"])
@login_required
def emergency():
    if request.method == "POST":
        name = request.form.get("patient_name", "").strip() or "Not provided"
        phone = request.form.get("phone", "").strip() or "Not provided"
        kind = request.form.get("emergency_type", "Other")
        description = request.form.get("description", "").strip()
        location = request.form.get("location", "").strip()
        try:
            lat = float(request.form.get("latitude") or 0)
            lon = float(request.form.get("longitude") or 0)
        except ValueError:
            lat, lon = 0, 0
        if not description or not location:
            flash("Please enter the emergency description and location.", "error")
            return render_template("emergency.html")
        analysis = analyze_emergency(kind, description)
        db = get_db(app.config["DATABASE"])
        db.execute("""INSERT INTO emergencies
            (patient_name, phone, emergency_type, description, location, latitude, longitude,
             priority, risk_score, warning, recommendation, status, created_at)
             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Reported', ?)""",
             (name, phone, kind, description, location, lat, lon, analysis["priority"],
              analysis["risk_score"], analysis["warning"], analysis["recommendation"],
              datetime.now().strftime("%Y-%m-%d %H:%M")))
        db.commit()
        db.close()
        flash("Demo emergency report created successfully.", "success")
        return redirect(url_for("dashboard"))
    return render_template("emergency.html")

@app.route("/hospitals")
@login_required
def hospitals():
    db = get_db(app.config["DATABASE"])
    rows = db.execute("SELECT * FROM hospitals ORDER BY name").fetchall()
    db.close()
    return render_template("hospitals.html", hospitals=rows)

@app.route("/ambulances")
@login_required
def ambulances():
    db = get_db(app.config["DATABASE"])
    rows = db.execute("SELECT * FROM ambulances ORDER BY unit_code").fetchall()
    db.close()
    return render_template("ambulances.html", ambulances=rows)

@app.route("/incidents")
@login_required
def incidents():
    db = get_db(app.config["DATABASE"])
    rows = db.execute("SELECT * FROM emergencies ORDER BY created_at DESC").fetchall()
    db.close()
    return render_template("incidents.html", emergencies=rows)

@app.post("/incident/<int:incident_id>/status")
@login_required
def update_status(incident_id):
    status = request.form.get("status")
    allowed = {"Reported", "Acknowledged", "En route", "Resolved"}
    if status not in allowed:
        flash("Invalid status.", "error")
    else:
        db = get_db(app.config["DATABASE"])
        db.execute("UPDATE emergencies SET status = ? WHERE id = ?", (status, incident_id))
        db.commit()
        db.close()
        flash("Incident status updated.", "success")
    return redirect(request.referrer or url_for("incidents"))

@app.route("/api/incidents")
@login_required
def api_incidents():
    db = get_db(app.config["DATABASE"])
    rows = db.execute("""SELECT id, location, latitude, longitude, priority, status
                         FROM emergencies WHERE latitude != 0 AND longitude != 0""").fetchall()
    db.close()
    return jsonify([dict(row) for row in rows])

@app.route("/health")
def health():
    return jsonify({"status": "ok", "app": "LIFEGRID AI demo"})

if __name__ == "__main__":
    app.run(debug=True)
