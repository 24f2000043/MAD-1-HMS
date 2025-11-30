from flask import Blueprint, render_template, session, redirect, url_for, request
from models import User, Appointment, Treatment

from database import db

doctor_bp = Blueprint('doctor', __name__, url_prefix='/doctor')


@doctor_bp.route('/dashboard')
def dashboard():
    if session.get('role') != 'doctor':
        return redirect(url_for('patient.login'))

    doctor_id = session['user_id']
    total = Appointment.query.filter_by(doctor_id=doctor_id).count()
    completed = Appointment.query.filter_by(doctor_id=doctor_id, status='Completed').count()

    return render_template(
        'doctor_dashboard.html',
        total_appointments=total,
        completed_appointments=completed
    )

@doctor_bp.route('/appointments', methods=['GET', 'POST'])
def appointments():
    if session.get('role') != 'doctor':
        return redirect(url_for('patient.login'))

    if request.method == 'POST':
        appointment_id = request.form['appointment_id']
        diagnosis = request.form['diagnosis']
        prescription = request.form['prescription']
        notes = request.form['notes']

        appointment = Appointment.query.get(appointment_id)
        appointment.status = 'Completed'

        treatment = Treatment(
            appointment_id=appointment_id,
            diagnosis=diagnosis,
            prescription=prescription,
            notes=notes
        )
        db.session.add(treatment)
        db.session.commit()

@doctor_bp.route('/patient_history/<int:patient_id>')
def patient_history(patient_id):
    if session.get('role') != 'doctor':
        return redirect(url_for('patient.login'))
    treatments = Treatment.query.join(Appointment).filter(Appointment.patient_id == patient_id).all()
    return render_template('patient_history.html', treatments=treatments)


    doctor_id = session['user_id']
    appointments = Appointment.query.filter_by(doctor_id=doctor_id).all()
    return render_template('doctor_appointments.html', appointments=appointments)
