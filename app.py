import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), "src"))

from flask import Flask, render_template, request, redirect, session, send_file
import torch
from PIL import Image
from torchvision import transforms
import json
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from src.model import SimpleCNN
from treatments import treatments
from report import generate_report


app = Flask(__name__)
app.secret_key = "secret_123"
UPLOAD_FOLDER = "static/uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ================= DB CONNECT =================
def get_db():
    conn = sqlite3.connect("users.db", timeout=10.0)
    conn.row_factory = sqlite3.Row
    return conn


# =============== LOGIN REQUIRED ===============
def login_required(route):
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect("/")  # go to login if not authenticated
        return route(*args, **kwargs)
    wrapper.__name__ = route.__name__
    return wrapper


# =============== LOAD MODEL ==================
with open("models/label_map.json", "r") as f:
    class_to_idx = json.load(f)
idx_to_class = {v: k for k, v in class_to_idx.items()}
num_classes = len(idx_to_class)

model = SimpleCNN(num_classes)
model.load_state_dict(torch.load("models/best.pt", map_location="cpu"))
model.eval()

transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor()
])


# =============== AUTH PAGE ===============
@app.route("/")
def home():
    return render_template("auth.html")  # login/signup page UI


# =============== SIGNUP ===============
@app.route("/signup", methods=["POST"])
def signup():
    first_name = request.form["first_name"]
    last_name = request.form["last_name"]
    email = request.form["email"]
    password = generate_password_hash(request.form["password"])
    date_of_birth = request.form["date_of_birth"]
    gender = request.form["gender"]
    phone_number = request.form["phone_number"]
    
    full_name = f"{first_name} {last_name}"

    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO users(full_name, email, password, first_name, last_name, date_of_birth, gender, phone_number) VALUES (?,?,?,?,?,?,?,?)",
            (full_name, email, password, first_name, last_name, date_of_birth, gender, phone_number)
        )
        conn.commit()
        return render_template("auth.html", success="Profile created successfully! Please login.", page="login")
    except Exception as e:
        print(f"Signup Error: {e}")
        return render_template("auth.html", error="Email already exists or error creating account", page='signup')
    finally:
        conn.close()


# =============== LOGIN ===============
@app.route("/login", methods=["POST"])
def login():
    email = request.form["email"]
    password = request.form["password"]

    conn = get_db()
    try:
        user = conn.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["full_name"] = user["full_name"]
            session["email"] = user["email"]
            return redirect("/dashboard")

        return render_template("auth.html", error="Invalid email or password", page="login")
    finally:
        conn.close()


# =============== DASHBOARD ===============
@app.route("/dashboard")
@login_required
def dashboard():
    conn = get_db()
    try:
        # Get total scans for the user
        total_scans = conn.execute(
            "SELECT COUNT(*) as count FROM reports WHERE user_id = ?",
            (session["user_id"],)
        ).fetchone()["count"]
        
        initials = session["full_name"][:2].upper()
        return render_template("dashboard.html", 
                             username=session["full_name"],
                             email=session.get("email"),
                             initials=initials,
                             total_scans=total_scans)
    finally:
        conn.close()


# =============== PREDICT PAGE (UI) ===============
@app.route("/predict")
@login_required
def predict():
    return render_template("predict.html")


# =============== DIET SUGGESTIONS PAGE ===============
@app.route("/diet")
@login_required
def diet():
    return render_template("diet.html")


# =============== IMAGE SUBMISSION & AI PREDICTION ===============
@app.route("/submit", methods=["POST"])
@login_required
def submit():
    file = request.files["image"]
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(file_path)

    img = Image.open(file_path)
    if img.mode != "RGB":
        img = img.convert("RGB")
    img = transform(img).unsqueeze(0)

    with torch.no_grad():
        output = model(img)
        probs = torch.softmax(output, dim=1)
        _, pred = output.max(1)
        prediction = idx_to_class[pred.item()]
        confidence = round(probs[0][pred.item()].item() * 100, 2)

    # Save report to DB
    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO reports(user_id, image, prediction, confidence) VALUES (?,?,?,?)",
        (session["user_id"], file.filename, prediction, confidence)
    )
    conn.commit()

    report_id = cursor.lastrowid
    return redirect(f"/result/{report_id}")


# =============== RESULT PAGE ===============
@app.route("/result/<int:report_id>")
@login_required
def result(report_id):
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM reports WHERE id=? AND user_id=?",
        (report_id, session["user_id"])
    ).fetchone()
    return render_template("result.html", report=row, username=session["full_name"])


# =============== DOWNLOAD PDF ===============
@app.route("/download_pdf/<int:report_id>")
@login_required
def download_pdf(report_id):
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM reports WHERE id=? AND user_id=?", (report_id, session["user_id"])
    ).fetchone()
    if not row:
        return redirect("/reports")

    img_path = f"static/uploads/{row['image']}"
    pdf_path = generate_report(
        file_path=img_path,
        prediction=row["prediction"],
        confidence=row["confidence"],
        suggestion=treatments.get(row["prediction"], "Consult doctor for diagnosis."),
        username=session["full_name"]
    )
    return send_file(pdf_path, as_attachment=True)


# =============== REPORT HISTORY ===============
@app.route("/reports")
@login_required
def reports():
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM reports WHERE user_id = ? ORDER BY date DESC",
        (session["user_id"],)
    ).fetchall()
    return render_template("reports.html", reports=rows)


# =============== DELETE REPORT ===============
@app.route("/delete_report/<int:report_id>", methods=["POST"])
@login_required
def delete_report(report_id):
    conn = get_db()
    conn.execute("DELETE FROM reports WHERE id = ? AND user_id = ?", (report_id, session["user_id"]))
    conn.commit()
    return redirect("/reports")


# =============== CLEAR ALL REPORTS ===============
@app.route("/clear_reports", methods=["POST"])
@login_required
def clear_reports():
    conn = get_db()
    conn.execute("DELETE FROM reports WHERE user_id = ?", (session["user_id"],))
    conn.commit()
    return redirect("/reports")


# =============== PROFILE PAGE ===============
@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    conn = get_db()
    user = conn.execute(
        "SELECT * FROM users WHERE id = ?", (session["user_id"],)
    ).fetchone()

    if request.method == "POST":
        new_name = request.form["name"]
        new_email = request.form["email"]
        first_name = request.form.get("first_name", "")
        last_name = request.form.get("last_name", "")
        date_of_birth = request.form.get("date_of_birth", "")
        gender = request.form.get("gender", "")
        phone_number = request.form.get("phone_number", "")

        # Handle Profile Photo Upload
        profile_photo = user["profile_photo"]  # Keep existing photo by default
        if "profile_photo" in request.files:
            file = request.files["profile_photo"]
            if file.filename != "":
                filename = secure_filename(f"user_{session['user_id']}_{file.filename}")
                file.save(os.path.join(UPLOAD_FOLDER, filename))
                profile_photo = filename

        conn.execute(
            """UPDATE users 
               SET full_name=?, email=?, first_name=?, last_name=?, date_of_birth=?, gender=?, phone_number=?, profile_photo=? 
               WHERE id=?""",
            (new_name, new_email, first_name, last_name, date_of_birth, gender, phone_number, profile_photo, session["user_id"])
        )
        conn.commit()

        session["full_name"] = new_name
        return redirect("/profile?success=true")

    return render_template("profile.html", user=user)


# =============== HELP PAGE ===============
@app.route("/help")
@login_required
def help():
    return render_template("help.html")


# =============== CHANGE PASSWORD ===============
@app.route("/change_password", methods=["POST"])
@login_required
def change_password():
    current_password = request.form["current_password"]
    new_password = request.form["new_password"]

    conn = get_db()
    user = conn.execute(
        "SELECT * FROM users WHERE id = ?", (session["user_id"],)
    ).fetchone()

    if user and check_password_hash(user["password"], current_password):
        hashed_password = generate_password_hash(new_password)
        conn.execute(
            "UPDATE users SET password = ? WHERE id = ?",
            (hashed_password, session["user_id"])
        )
        conn.commit()
        return redirect("/profile")
    
    # In a real app, we should show an error message. 
    # For now, just redirecting back to profile.
    return redirect("/profile")


# =============== LOGOUT ===============
@app.route("/logout")
@login_required
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
