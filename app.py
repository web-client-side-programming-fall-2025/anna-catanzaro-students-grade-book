from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "dev_secret"

students = []

def find_student(name):
    for s in students:
        if s["name"] == name:
            return s
    return None

def compute_average_for(student):
    grades = student.get("grades", [])
    if not grades:
        return None
    total = sum(g["score"] for g in grades)
    return round(total / len(grades), 2)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/students", methods=["GET","POST"])
def students_page():
    if request.method == "POST":
        action = request.form.get("action")
        if action == "add_student":
            name = request.form.get("student_name", "").strip()
            if not name:
                flash("Student name cannot be empty.", "error")
            elif find_student(name):
                flash(f"Student '{name}' already exists.", "error")
            else:
                students.append({"name": name, "grades": []})
                flash(f"Added student '{name}'.", "success")
            return redirect(url_for("students_page"))

        elif action == "add_grade":
            student_name = request.form.get("student_select")
            subject = request.form.get("subject", "").strip()
            score_raw = request.form.get("score", "").strip()

            if not student_name or not subject or not score_raw:
                flash("All grade fields are required.", "error")
                return redirect(url_for("students_page"))

            try:
                score = float(score_raw)
            except ValueError:
                flash("Score must be a number.", "error")
                return redirect(url_for("students_page"))

            if score < 0 or score > 100:
                flash("Score must be between 0 and 100.", "error")
                return redirect(url_for("students_page"))

            student = find_student(student_name)
            if not student:
                flash("Selected student not found.", "error")
                return redirect(url_for("students_page"))

            student["grades"].append({"subject": subject, "score": score})
            flash(f"Added grade {score} ({subject}) to {student_name}.", "success")
            return redirect(url_for("students_page"))

    return render_template("students.html", students=students)

@app.route("/averages")
def averages_page():
    averages = []
    for s in students:
        avg = compute_average_for(s)
        averages.append({"name": s["name"], "average": avg})
    return render_template("averages.html", averages=averages)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
