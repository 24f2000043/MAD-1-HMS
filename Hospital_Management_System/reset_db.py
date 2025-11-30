from app import app, db
from models import User

with app.app_context():
    db.drop_all()
    db.create_all()

    admin = User(name="Admin", email="admin@hms.com", password="123", role="admin")
    db.session.add(admin)
    db.session.commit()

    print("Database reset and default admin created!")
