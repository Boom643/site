from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'admin', 'doctor', 'patient'
    contact = db.Column(db.String(30))
    address = db.Column(db.String(255))

class Hospital(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    address = db.Column(db.String(400))
    contact = db.Column(db.String(100))
    category = db.Column(db.String(100))  # Multi-Speciality, Specialty, Rural/Taluka
    departments = db.Column(db.String(400))
    logo = db.Column(db.String(300))  # path to image

class DoctorProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    hospital_id = db.Column(db.Integer, db.ForeignKey('hospital.id'))
    specialization = db.Column(db.String(200))
    qualification = db.Column(db.String(200))
    experience_years = db.Column(db.Integer)
    fee = db.Column(db.Float)
    available_days = db.Column(db.String(100))
    time_slots = db.Column(db.String(400))
    photo = db.Column(db.String(300))

class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor_profile.id'))
    hospital_id = db.Column(db.Integer, db.ForeignKey('hospital.id'))
    date = db.Column(db.String(30))
    time = db.Column(db.String(30))
    status = db.Column(db.String(30), default='pending')  # pending, accepted, rejected, cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
