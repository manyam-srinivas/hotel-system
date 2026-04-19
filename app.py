from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'

db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.init_app(app)

# ---------------- MODELS ----------------

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True)
    password = db.Column(db.String(100))
    role = db.Column(db.String(20), default="customer")


class Room(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    room_type = db.Column(db.String(50))
    price = db.Column(db.Integer)


class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    room_id = db.Column(db.Integer)
    check_in = db.Column(db.String(20))
    check_out = db.Column(db.String(20))
    total_price = db.Column(db.Integer)


class Service(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer)
    service_type = db.Column(db.String(50))
    cost = db.Column(db.Integer)


class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    message = db.Column(db.String(200))


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ---------------- ROUTES ----------------

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()

        if user and user.password == request.form['password']:
            login_user(user)

            if user.role == "admin":
                return redirect('/admin')
            elif user.role == "staff":
                return redirect('/staff')
            else:
                return redirect('/dashboard')

        flash("Invalid login")

    return render_template('login.html')


# LOGIN WITH ROLES
@app.route('/admin')
@login_required
def admin():
    if current_user.role != "admin":
        return "Access Denied"

    users = User.query.all()
    bookings = Booking.query.all()

    return render_template('admin.html', users=users, bookings=bookings)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        user = User(
            username=request.form['username'],
            password=request.form['password'],
            role="customer"
        )
        db.session.add(user)
        db.session.commit()
        return redirect('/login')

    return render_template('register.html')


@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')




@app.route('/staff')
@login_required
def staff():
    if current_user.role != "staff":
        return "Access Denied"

    bookings = Booking.query.all()

    return render_template('staff.html', bookings=bookings)

@app.route('/logout')
def logout():
    logout_user()
    return redirect('/')


@app.route('/rooms')
@login_required
def rooms():
    rooms = Room.query.all()
    return render_template('rooms.html', rooms=rooms)


@app.route('/book/<int:room_id>', methods=['GET', 'POST'])
@login_required
def book(room_id):
    room = Room.query.get(room_id)

    if request.method == 'POST':
        check_in = request.form['check_in']
        check_out = request.form['check_out']

        d1 = datetime.strptime(check_in, "%Y-%m-%d")
        d2 = datetime.strptime(check_out, "%Y-%m-%d")

        days = (d2 - d1).days
        total = days * room.price

        booking = Booking(
            user_id=current_user.id,
            room_id=room_id,
            check_in=check_in,
            check_out=check_out,
            total_price=total
        )

        db.session.add(booking)
        db.session.commit()

        return redirect('/my_bookings')

    return render_template('book.html', room=room)


@app.route('/my_bookings')
@login_required
def my_bookings():
    bookings = Booking.query.filter_by(user_id=current_user.id).all()
    return render_template('my_bookings.html', bookings=bookings)


# SERVICES
@app.route('/services/<int:booking_id>', methods=['GET', 'POST'])
@login_required
def services(booking_id):
    if request.method == 'POST':
        service = Service(
            booking_id=booking_id,
            service_type=request.form['service'],
            cost=500
        )
        db.session.add(service)
        db.session.commit()
        return "Service Added ✅"

    return render_template('services.html', booking_id=booking_id)


# FEEDBACK
@app.route('/feedback', methods=['GET', 'POST'])
@login_required
def feedback():
    if request.method == 'POST':
        fb = Feedback(user_id=current_user.id, message=request.form['msg'])
        db.session.add(fb)
        db.session.commit()
        return "Feedback submitted ❤️"

    return render_template('feedback.html')


# ---------------- RUN ----------------

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)