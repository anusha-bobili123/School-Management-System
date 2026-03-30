from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class Users(db.Model):
    __tablename__ = "main_users"

    id = db.Column(db.Integer, primary_key=True)
    user_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    currentdate = db.Column(db.DateTime, default=datetime.utcnow)

    students = db.relationship('students_data', backref='main_users', lazy=True)


class students_data(db.Model):

    __tablename__ = "Students_main_data"

    sno = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(30), nullable=False)

    email = db.Column(db.String(50), nullable=False)  

    age = db.Column(db.Integer)  

    gender = db.Column(db.String(7), nullable=False)

    contact = db.Column(db.BigInteger, nullable=False)

    courses = db.Column(db.String(100))  

    country = db.Column(db.String(50))  
    state = db.Column(db.String(50), nullable=False)
    city = db.Column(db.String(50))     
    message = db.Column(db.String(700), nullable=False)

    photo = db.Column(db.String(30), nullable=False)

    user_id = db.Column(db.Integer, db.ForeignKey('main_users.id'), nullable=False)


class Courses(db.Model):
    __tablename__ = "courses"

    id = db.Column(db.Integer, primary_key=True)
    course_name = db.Column(db.String(100), unique=True)

    