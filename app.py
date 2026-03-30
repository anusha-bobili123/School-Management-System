from flask import Flask, render_template, request, redirect, jsonify, session
from config import config
from models import db, Users, students_data, Courses
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from functools import wraps
import os
from sqlalchemy import func

app = Flask(__name__)
app.config.from_object(config)
app.secret_key = "mysecret123"

db.init_app(app)

with app.app_context():
    db.create_all()


# ---------- UPLOAD FOLDER ----------
UPLOAD_FOLDER = os.path.join(app.root_path, "static/uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

# ---------- LOGIN REQUIRED ----------
def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect("/")
        return f(*args, **kwargs)
    return wrapper

# ---------- LOGIN PAGE ----------
@app.route("/")
def login_page():
    return render_template("login.html")

# ---------- REGISTER ----------
@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    if Users.query.filter_by(email=data.get("email")).first():
        return jsonify({"status": "error", "message": "Email already registered"})

    user = Users(
        user_name=data.get("username"),
        email=data.get("email"),
        password=generate_password_hash(data.get("password"))
    )

    db.session.add(user)
    db.session.commit()

    return jsonify({"status": "success"})

@app.route("/create-user")
def create_user():
    return render_template("create_account.html")

# ---------- LOGIN ----------
@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email").strip()
    password = data.get("password").strip()

    user = Users.query.filter(func.lower(Users.email) == email.lower()).first()
    if user and check_password_hash(user.password, password):
        session["user_id"] = user.id
        session["user_name"] = user.user_name
        return jsonify({"status": "success"})

    return jsonify({"status": "error", "message": "Invalid Email or Password"})

# ---------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ---------- FORGOT PASSWORD ----------
@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form.get("email")
        user = Users.query.filter_by(email=email).first()
        if user:
            return "Password reset link sent (demo)"
        else:
            return "Email not found"
    return render_template("forgot_password.html")

# ---------- ADD COURSE ----------
@app.route("/add-course", methods=["POST"])
@login_required
def add_course():
    data = request.get_json()
    name = data.get("course")
    if Courses.query.filter_by(course_name=name).first():
        return jsonify({"status": "error", "message": "Course already exists"})

    db.session.add(Courses(course_name=name))
    db.session.commit()
    return jsonify({"status": "success"})

# ---------- DASHBOARD ----------
@app.route("/dashboard")
@login_required
def dashboard():
    total_students = students_data.query.filter_by(user_id=session["user_id"]).count()
    total_courses = Courses.query.count()
    return render_template(
        "dashboard.html",
        name=session["user_name"],
        total_students=total_students,
        total_courses=total_courses
    )

# ---------- ADD STUDENT ----------
@app.route("/addstudent", methods=["GET", "POST"])
@login_required
def addstudent():
    if request.method == "POST":
        id = request.form.get("id")
        fname = request.form.get("fname")
        gender = request.form.get("gender")
        phone = request.form.get("phone")
        mail = request.form.get("mail")
        course = request.form.get("course")
        country = request.form.get("country")
        state = request.form.get("state")
        city = request.form.get("city")
        message = request.form.get("message")
        age = request.form.get("age")

        # ---------- VALIDATION ----------
        if not fname:
            return jsonify({"status": "error", "message": "Please enter name"})
        if not gender:
            return jsonify({"status": "error", "message": "Please select gender"})
        if not phone:
            return jsonify({"status": "error", "message": "Please enter phone"})
        if not mail:
            return jsonify({"status": "error", "message": "Please enter email"})
        if not course:
            return jsonify({"status": "error", "message": "Please select course"})
        if not country:
            return jsonify({"status": "error", "message": "Please select country"})
        if not state:
            return jsonify({"status": "error", "message": "Please select state"})
        if not city:
            return jsonify({"status": "error", "message": "Please select city"})

        photo = request.files.get("photo")
        filename = ""

        if photo and allowed_file(photo.filename):
            filename = secure_filename(photo.filename)
            photo.save(os.path.join(UPLOAD_FOLDER, filename))

        if id:
            student = students_data.query.filter_by(sno=id, user_id=session["user_id"]).first()
            if not student:
                return jsonify({"status": "error", "message": "Student not found"})

            student.name = fname
            student.email = mail
            student.age = age
            student.gender = gender
            student.contact = phone
            student.courses = course
            student.country = country
            student.state = state
            student.city = city
            student.message = message
            if filename:
                student.photo = filename
        else:
            student = students_data(
                name=fname,
                email=mail,
                age=age,
                gender=gender,
                contact=phone,
                courses=course,
                country=country,
                state=state,
                city=city,
                message=message,
                photo=filename,
                user_id=session["user_id"]
            )
            db.session.add(student)

        db.session.commit()
        return jsonify({"status": "success"})

    id = request.args.get("id")
    result = None
    if id:
        result = students_data.query.filter_by(sno=id, user_id=session["user_id"]).first()

    courses = Courses.query.all()
    return render_template("Addstudent.html", result=result, courses=courses)

# ---------- REPORT ----------
@app.route("/report")
@login_required
def report():
    return render_template("report.html")

# ---------- VIEW ----------
@app.route("/view")
@login_required
def view():
    page = request.args.get("page", 1, type=int)
    limit = request.args.get("limit", 2, type=int)
    pagination = students_data.query.filter_by(user_id=session["user_id"]).paginate(
        page=page, per_page=limit, error_out=False
    )
    data = []
    for s in pagination.items:
        data.append({
            "sno": s.sno,
            "name": s.name,
            "gender": s.gender,
            "contact": s.contact,
            "courses": s.courses,
            "email": s.email,
            "state": s.state,
            "city": s.city,
            "country": s.country,
            "message": s.message,
            "photo": s.photo
        })
    return jsonify({"data": data, "total": pagination.total})

# ---------- EDIT ----------
@app.route("/edit/<int:sno>")
@login_required
def edit(sno):
    student = students_data.query.filter_by(sno=sno, user_id=session["user_id"]).first()
    if student:
        return jsonify({
            "name": student.name,
            "email": student.email,
            "age": student.age,
            "gender": student.gender,
            "contact": student.contact,
            "courses": student.courses,
            "state": student.state,
            "city": student.city,
            "country": student.country,
            "message": student.message,
            "photo": student.photo
        })
    return jsonify({"status": "error"})

# ---------- DELETE ----------
@app.route("/delete/<int:sno>")
@login_required
def delete(sno):
    student = students_data.query.filter_by(sno=sno, user_id=session["user_id"]).first()
    if student:
        db.session.delete(student)
        db.session.commit()
        return jsonify({"status": "success"})
    return jsonify({"status": "error"})

# ---------- RUN ----------
if __name__ == "__main__":
    app.run(debug=True)