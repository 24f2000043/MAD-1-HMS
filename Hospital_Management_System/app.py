from flask import Flask
from flask import Blueprint, render_template, redirect, url_for, request, session
from config import Config   # <-- should be exactly like this
from database import db
from routes.admin_routes import admin_bp
from routes.doctor_routes import doctor_bp
from routes.patient_routes import patient_bp
from models import User, Appointment, Treatment


app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

with app.app_context():
    db.create_all()
    if not User.query.filter_by(role='admin').first():
        admin = User(name="Admin", email="admin@hms.com", password="admin123", role="admin")
        db.session.add(admin)
        db.session.commit()
        print("✅ Default admin created: admin@hms.com / admin123")

# Register Blueprints
app.register_blueprint(admin_bp)
app.register_blueprint(doctor_bp)
app.register_blueprint(patient_bp)


@app.route('/')
def home():
    return '<h2>Welcome to Hospital Management System</h2><p>Go to <a href="/admin/dashboard">Admin Dashboard</a></p>'

@app.route('/test')
def test():
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('patient.login'))  # better → send to login page

if __name__ == "__main__":
    print("🚀 Starting Flask server...")
    app.run(debug=True)


