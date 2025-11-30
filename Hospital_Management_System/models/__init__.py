from database import db
from datetime import datetime

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(100))
    role = db.Column(db.String(20))  # admin / doctor / patient
    specialization = db.Column(db.String(100))  # only for doctors
    # OLD:
    # availability = db.Column(db.String(50))
    # NEW:
    availability_start = db.Column(db.DateTime)
    availability_end = db.Column(db.DateTime)


class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'))

    # OLD:
    # date = db.Column(db.String(20))
    # time = db.Column(db.String(20))

    # NEW:
    start_time = db.Column(db.DateTime)  # when appointment starts
    end_time = db.Column(db.DateTime)    # when appointment ends

    status = db.Column(db.String(20))

    patient = db.relationship("User", foreign_keys=[patient_id])
    doctor = db.relationship("User", foreign_keys=[doctor_id])


class Treatment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointment.id'))
    diagnosis = db.Column(db.String(200))
    prescription = db.Column(db.String(200))
    notes = db.Column(db.String(300))
