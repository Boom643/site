from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from models import db, User, Hospital, DoctorProfile, Appointment
import config, os
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config.from_object('config')
db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    hospitals = Hospital.query.limit(12).all()
    doctors = DoctorProfile.query.limit(8).all()
    return render_template('index.html', hospitals=hospitals, doctors=doctors)

@app.route('/hospitals')
def hospitals():
    q = request.args.get('q','')
    category = request.args.get('category','')
    query = Hospital.query
    if q:
        query = query.filter(Hospital.name.ilike(f"%{q}%"))
    if category:
        query = query.filter_by(category=category)
    results = query.all()
    return render_template('hospitals.html', hospitals=results, q=q, category=category)

@app.route('/hospital/<int:hospital_id>')
def hospital_detail(hospital_id):
    h = Hospital.query.get_or_404(hospital_id)
    doctors = DoctorProfile.query.filter_by(hospital_id=hospital_id).all()
    return render_template('hospital_detail.html', hospital=h, doctors=doctors)

@app.route('/doctor/<int:doctor_id>')
def doctor_detail(doctor_id):
    d = DoctorProfile.query.get_or_404(doctor_id)
    return render_template('doctor_detail.html', doctor=d)

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method=='POST':
        name = request.form['name']; email = request.form['email']
        password = request.form['password']; role = request.form['role']
        if User.query.filter_by(email=email).first():
            flash('Email already registered','warning'); return redirect(url_for('register'))
        u = User(name=name, email=email, password=generate_password_hash(password), role=role)
        db.session.add(u); db.session.commit()
        flash('Registration successful. Please login.','success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method=='POST':
        email = request.form['email']; password = request.form['password']
        u = User.query.filter_by(email=email).first()
        if not u or not check_password_hash(u.password, password):
            flash('Invalid credentials','danger'); return redirect(url_for('login'))
        login_user(u)
        flash('Logged in successfully','success')
        return redirect(url_for('index'))
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user(); flash('Logged out','info'); return redirect(url_for('index'))

@app.route('/book/<int:doctor_id>', methods=['GET','POST'])
@login_required
def book(doctor_id):
    doc = DoctorProfile.query.get_or_404(doctor_id)
    if request.method=='POST':
        date = request.form['date']; time = request.form['time']
        # prevent double booking simple check
        exists = Appointment.query.filter_by(doctor_id=doctor_id, date=date, time=time, status='accepted').first()
        if exists:
            flash('Selected slot already booked','warning'); return redirect(url_for('doctor_detail', doctor_id=doctor_id))
        ap = Appointment(patient_id=current_user.id, doctor_id=doctor_id, hospital_id=doc.hospital_id, date=date, time=time, status='pending')
        db.session.add(ap); db.session.commit()
        flash('Appointment requested. Doctor will confirm shortly.','success')
        return redirect(url_for('index'))
    return render_template('book.html', doctor=doc)

# Admin convenience: one-click create sample data (only for development)
@app.cli.command('initdb')
def initdb():
    from sqlalchemy.exc import IntegrityError
    db.create_all()
    # create admin user if not exists
    if not User.query.filter_by(email='admin@solapur.local').first():
        admin = User(name='Admin', email='admin@solapur.local', password=generate_password_hash('admin123'), role='admin')
        db.session.add(admin)
    # Create sample hospitals
    sample_hospitals = [
        {"name":"Ambika Hospital","address":"Satara Road, Solapur","contact":"0217-1234567","category":"Multi-Speciality","departments":"General Medicine;Surgery;Pediatrics","logo":"/static/img/hospital1.jpg"},
        {"name":"Shri Chhatrapati Shivaji Maharaj Hospital","address":"Near Central Bus Stand, Solapur","contact":"0217-7654321","category":"Multi-Speciality","departments":"Medicine;Orthopedics;Gynecology","logo":"/static/img/hospital2.jpg"},
        {"name":"Solapur Cancer Centre","address":"Gandhi Chowk, Solapur","contact":"0217-5554444","category":"Specialty","departments":"Oncology","logo":"/static/img/hospital3.jpg"},
        {"name":"Taluka Hospital Barshi","address":"Barshi, Solapur District","contact":"0217-8887777","category":"Rural/Taluka","departments":"General Medicine;Maternity","logo":"/static/img/hospital4.jpg"}
    ]
    for h in sample_hospitals:
        if not Hospital.query.filter_by(name=h['name']).first():
            db.session.add(Hospital(**h))
    db.session.commit()
    # Create a sample doctor user and profile
    if not User.query.filter_by(email='dr.singh@solapur.local').first():
        duser = User(name='Dr. Raj Singh', email='dr.singh@solapur.local', password=generate_password_hash('doctor123'), role='doctor')
        db.session.add(duser); db.session.commit()
        # attach profile
        hospital = Hospital.query.filter_by(name="Ambika Hospital").first()
        prof = DoctorProfile(user_id=duser.id, hospital_id=hospital.id, specialization='General Medicine', qualification='MBBS, MD', experience_years=8, fee=300, available_days='Mon-Fri', time_slots='10:00-13:00;15:00-18:00', photo='/static/img/doctor1.jpg')
        db.session.add(prof); db.session.commit()
    print('Initialized the database with sample data.')

if __name__ == '__main__':
    app.run(debug=True)
