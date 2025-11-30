from flask import Blueprint, render_template, session, redirect, url_for, request
from models import User, Appointment, Treatment
from datetime import datetime

from database import db

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


# ---------------------- ADMIN DASHBOARD ---------------------- #
@admin_bp.route('/dashboard')
def dashboard():
    if session.get('role') != 'admin':
        return redirect(url_for('patient.login'))

    doctors = User.query.filter_by(role='doctor').count()
    patients = User.query.filter_by(role='patient').count()
    appointments = Appointment.query.count()

    return render_template('admin_dashboard.html',
                           doctors=doctors,
                           patients=patients,
                           appointments=appointments)


# ---------------------- ADD ADMIN ---------------------- #
@admin_bp.route('/add_admin', methods=['GET', 'POST'])
def add_admin():
    if session.get('role') != 'admin':
        return redirect(url_for('patient.login'))

    if request.method == 'POST':
        if User.query.filter_by(email=request.form['email']).first():
            return render_template('admin_add_admin.html',
                                   error="Email already exists")

        new_admin = User(
            name=request.form['name'],
            email=request.form['email'],
            password=request.form['password'],
            role='admin'
        )
        db.session.add(new_admin)
        db.session.commit()
        return redirect(url_for('admin.dashboard'))

    return render_template('admin_add_admin.html')


# ---------------------- ADD DOCTOR ---------------------- #
@admin_bp.route('/add_doctor', methods=['GET', 'POST'])
def add_doctor():
    if session.get('role') != 'admin':
        return redirect(url_for('patient.login'))

    if request.method == 'POST':
        if User.query.filter_by(email=request.form['email']).first():
            return render_template('admin_add_doctor.html',
                                   error="Doctor with this email already exists")

        start_str = request.form['availability_start']
        end_str = request.form['availability_end']

        availability_start = datetime.fromisoformat(start_str)
        availability_end = datetime.fromisoformat(end_str)

        new_doctor = User(
            name=request.form['name'],
            email=request.form['email'],
            password=request.form['password'],
            specialization=request.form['specialization'],
            availability_start=availability_start,
            availability_end=availability_end,
            role='doctor'
        )

        db.session.add(new_doctor)
        db.session.commit()
        return redirect(url_for('admin.dashboard'))

    return render_template('admin_add_doctor.html')




# ---------------------- VIEW / MANAGE DOCTORS ---------------------- #
@admin_bp.route('/doctors')
def view_doctors():
    if session.get('role') != 'admin':
        return redirect(url_for('patient.login'))

    search = request.args.get('search')
    query = User.query.filter_by(role='doctor')
    if search:
        query = query.filter(User.name.contains(search))

    doctors = query.all()
    return render_template('admin_view_doctors.html', doctors=doctors)


# ---------------------- UPDATE DOCTOR ---------------------- #
@admin_bp.route('/update_doctor/<int:doctor_id>', methods=['GET', 'POST'])
def update_doctor(doctor_id):
    if session.get('role') != 'admin':
        return redirect(url_for('patient.login'))

    doctor = User.query.get(doctor_id)
    if not doctor or doctor.role != 'doctor':
        return redirect(url_for('admin.view_doctors'))

    if request.method == 'POST':
        doctor.name = request.form['name']
        doctor.specialization = request.form['specialization']
        doctor.availability = request.form['availability']
        db.session.commit()
        return redirect(url_for('admin.view_doctors'))

    return render_template('admin_update_doctor.html', doctor=doctor)


# ---------------------- DELETE DOCTOR ---------------------- #
@admin_bp.route('/delete_doctor/<int:doctor_id>')
def delete_doctor(doctor_id):
    if session.get('role') != 'admin':
        return redirect(url_for('patient.login'))

    doctor = User.query.get(doctor_id)
    if doctor:
        db.session.delete(doctor)
        db.session.commit()

    return redirect(url_for('admin.view_doctors'))


# ---------------------- VIEW ALL APPOINTMENTS ---------------------- #
@admin_bp.route('/appointments')
def all_appointments():
    if session.get('role') != 'admin':
        return redirect(url_for('patient.login'))

    search = request.args.get('search')
    query = Appointment.query
    if search:
        query = query.join(User, Appointment.patient_id == User.id)\
                     .filter(User.name.contains(search))  # search by patient name

    appointments = query.all()
    return render_template('admin_appointments.html', appointments=appointments)
