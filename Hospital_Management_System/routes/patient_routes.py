from flask import Blueprint, render_template, redirect, url_for, request, session
from models import User, Appointment
from datetime import datetime, timedelta
from database import db

patient_bp = Blueprint('patient', __name__, url_prefix='/patient')


# ------------------------ SLOT GENERATION FUNCTION ------------------------ #
def generate_slots(start, end, duration=30):
    slots = []
    current = start
    while current + timedelta(minutes=duration) <= end:
        slots.append({
            "start": current.isoformat(),  # Store as string for HTML
            "end": (current + timedelta(minutes=duration)).isoformat()
        })
        current += timedelta(minutes=duration)
    return slots


# ------------------------ REGISTER ------------------------ #
@patient_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        if User.query.filter_by(email=request.form['email']).first():
            return render_template('register.html', error="Email already exists")

        new_user = User(
            name=request.form['name'],
            email=request.form['email'],
            password=request.form['password'],
            role='patient'
        )
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for('patient.login'))
    return render_template('register.html')


# ------------------------ LOGIN ------------------------ #
@patient_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(
            email=request.form['email'],
            password=request.form['password']
        ).first()

        if user:
            session['user_id'] = user.id
            session['role'] = user.role

            if user.role == 'admin':
                return redirect(url_for('admin.dashboard'))
            elif user.role == 'doctor':
                return redirect(url_for('doctor.dashboard'))
            return redirect(url_for('patient.dashboard'))

        return render_template('login.html', error="Invalid credentials")

    return render_template('login.html')


# ------------------------ DASHBOARD / Appointment History ------------------------ #
@patient_bp.route('/dashboard')
def dashboard():
    if session.get('role') != 'patient':
        return redirect(url_for('patient.login'))
    
    appointments = Appointment.query.filter_by(patient_id=session['user_id']).all()
    return render_template('patient_dashboard.html', appointments=appointments)


# ------------------------ BOOK APPOINTMENT ------------------------ #
@patient_bp.route('/book_appointment', methods=['GET', 'POST'])
def book_appointment():
    if session.get('role') != 'patient':
        return redirect(url_for('patient.login'))

    doctors = User.query.filter_by(role='doctor').all()

    # ---------- POST: Confirm Booking ---------- #
    if request.method == 'POST':
        doctor_id = int(request.form.get('doctor_id'))
        slot_time = request.form.get('slot_time')

        if not slot_time:
            return render_template('book_appointment.html', doctors=doctors, error="Please select a valid slot")

        try:
            start_time = datetime.fromisoformat(slot_time)
            end_time = start_time + timedelta(minutes=30)
        except ValueError:
            return render_template('book_appointment.html', doctors=doctors, error="Invalid time format")

        doctor = User.query.get(doctor_id)
        if not doctor:
            return render_template('book_appointment.html', doctors=doctors, error="Invalid doctor")

        # Check doctor availability
        if doctor.availability_start and doctor.availability_end:
            if not (doctor.availability_start <= start_time <= doctor.availability_end and
                    doctor.availability_start <= end_time <= doctor.availability_end):
                return render_template('book_appointment.html', doctors=doctors, error="Doctor not available in this time")

        # Check overlapping appointments
        overlapping = Appointment.query.filter(
            Appointment.doctor_id == doctor_id,
            Appointment.start_time < end_time,
            Appointment.end_time > start_time
        ).first()

        if overlapping:
            return render_template('book_appointment.html', doctors=doctors, error="Time slot already booked")

        # Save appointment
        new_appointment = Appointment(
            patient_id=session['user_id'],
            doctor_id=doctor_id,
            start_time=start_time,
            end_time=end_time,
            status="Pending"
        )
        db.session.add(new_appointment)
        db.session.commit()
        return redirect(url_for('patient.dashboard'))

    # ---------- GET: Generate Available Slots ---------- #
    doctor_slots = {}
    for doctor in doctors:
        if doctor.availability_start and doctor.availability_end:
            doctor_slots[doctor.id] = generate_slots(doctor.availability_start, doctor.availability_end)

    return render_template('book_appointment.html', doctors=doctors, doctor_slots=doctor_slots)


# ------------------------ SEARCH DOCTOR ------------------------ #
@patient_bp.route('/search_doctor')
def search_doctor():
    if session.get('role') != 'patient':
        return redirect(url_for('patient.login'))

    search = request.args.get("search")
    if search:
        doctors = User.query.filter(
            User.role == 'doctor',
            User.specialization.contains(search)
        ).all()
    else:
        doctors = User.query.filter_by(role='doctor').all()

    return render_template('search_doctor.html', doctors=doctors)


# ------------------------ CANCEL APPOINTMENT ------------------------ #
@patient_bp.route('/cancel/<int:appointment_id>')
def cancel(appointment_id):
    if session.get('role') != 'patient':
        return redirect(url_for('patient.login'))

    appointment = Appointment.query.get(appointment_id)
    if appointment and appointment.patient_id == session['user_id']:
        db.session.delete(appointment)
        db.session.commit()

    return redirect(url_for('patient.dashboard'))


# ------------------------ EDIT PROFILE ------------------------ #
@patient_bp.route('/profile', methods=['GET', 'POST'])
def profile():
    if session.get('role') != 'patient':
        return redirect(url_for('patient.login'))

    user = User.query.get(session['user_id'])

    if request.method == 'POST':
        user.name = request.form['name']
        user.email = request.form['email']
        db.session.commit()
        return redirect(url_for('patient.dashboard'))

    return render_template('profile.html', user=user)
