from flask import Flask, render_template, request, redirect, url_for, flash, Response
from werkzeug.utils import secure_filename
from datetime import datetime, date
import os, cv2
from database import init_db, get_db
from face_engine import train_model, predict_face, capture_face_samples

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
app.config["UPLOAD_FOLDER"] = "static/uploads"
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

init_db()

@app.route("/")
def index():
    db = get_db()
    today = date.today().isoformat()
    total = db.execute("SELECT COUNT(*) FROM students").fetchone()[0]
    present = db.execute("SELECT COUNT(DISTINCT student_id) FROM attendance WHERE attendance_date=?", (today,)).fetchone()[0]
    recent = db.execute("""SELECT s.roll_no,s.name,a.marked_at FROM attendance a
        JOIN students s ON s.id=a.student_id WHERE a.attendance_date=?
        ORDER BY a.marked_at DESC LIMIT 8""", (today,)).fetchall()
    db.close()
    return render_template("index.html", total=total, present=present, recent=recent, today=today)

@app.route("/students", methods=["GET", "POST"])
def students():
    if request.method == "POST":
        roll = request.form.get("roll_no", "").strip()
        name = request.form.get("name", "").strip()
        if not roll or not name:
            flash("Enter both roll number and student name.", "error")
        else:
            db = get_db()
            try:
                cur = db.execute("INSERT INTO students(roll_no,name) VALUES(?,?)", (roll, name))
                db.commit()
                student_id = cur.lastrowid
                db.close()
                ok = capture_face_samples(student_id, app.config["UPLOAD_FOLDER"])
                if ok:
                    flash("Student added and face samples captured.", "success")
                else:
                    flash("Student added, but camera samples were not captured. Use a webcam and try again.", "error")
                train_model()
            except Exception as e:
                db.rollback()
                db.close()
                flash(f"Could not add student: {e}", "error")
        return redirect(url_for("students"))
    db = get_db()
    rows = db.execute("SELECT * FROM students ORDER BY name").fetchall()
    db.close()
    return render_template("students.html", students=rows)

@app.route("/train", methods=["POST"])
def train():
    success, message = train_model()
    flash(message, "success" if success else "error")
    return redirect(url_for("students"))

@app.route("/mark", methods=["GET", "POST"])
def mark():
    result = None
    if request.method == "POST":
        image = request.files.get("image")
        if not image or not image.filename:
            flash("Choose a face image first.", "error")
        else:
            filename = secure_filename(image.filename)
            path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            image.save(path)
            student_id, confidence, message = predict_face(path)
            if student_id is not None:
                db = get_db()
                today = date.today().isoformat()
                exists = db.execute("SELECT id FROM attendance WHERE student_id=? AND attendance_date=?",
                                    (student_id, today)).fetchone()
                if not exists:
                    db.execute("INSERT INTO attendance(student_id,attendance_date,marked_at,confidence) VALUES(?,?,?,?)",
                               (student_id, today, datetime.now().strftime("%H:%M:%S"), float(confidence)))
                    db.commit()
                    result = f"Attendance marked. {message}"
                else:
                    result = f"Attendance already marked today. {message}"
                db.close()
            else:
                result = message
            try: os.remove(path)
            except OSError: pass
    return render_template("mark.html", result=result)

@app.route("/attendance")
def attendance():
    selected = request.args.get("date", date.today().isoformat())
    db = get_db()
    rows = db.execute("""SELECT s.roll_no,s.name,a.attendance_date,a.marked_at,a.confidence
        FROM attendance a JOIN students s ON s.id=a.student_id
        WHERE a.attendance_date=? ORDER BY a.marked_at DESC""", (selected,)).fetchall()
    db.close()
    return render_template("attendance.html", rows=rows, selected=selected)

if __name__ == "__main__":
    app.run(debug=True)
