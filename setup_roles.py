from app import app, db, User

with app.app_context():
    if not User.query.filter_by(username="admin").first():
        db.session.add(User(username="admin", password="admin123", role="admin"))

    if not User.query.filter_by(username="staff").first():
        db.session.add(User(username="staff", password="staff123", role="staff"))

    db.session.commit()

print("Roles created!")