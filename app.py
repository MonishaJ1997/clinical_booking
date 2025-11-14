from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_mail import Mail
from models import db, Doctor, Appointment
from utils import send_email, send_sms
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

# ✅ Email Configuration (must come before mail.init_app)
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'jkmonisha97@gmail.com'       # your Gmail
app.config['MAIL_PASSWORD'] = 'uoll vnwt oprv mtrn'         # App Password
app.config['MAIL_DEFAULT_SENDER'] = ('Clinic Admin', 'jkmonisha97@gmail.com')

# ✅ Initialize Extensions
db.init_app(app)
mail = Mail(app)

# ✅ Create default doctor if not exists
with app.app_context():
    db.create_all()
    if not Doctor.query.first():
        doctor = Doctor(username='drsmith', password='1234', name='Dr. Smith', specialization='Cardiology')
        db.session.add(doctor)
        db.session.commit()
        print("✅ Default doctor created (username: drsmith, password: 1234)")


# ---------------- ROUTES ----------------

@app.route('/')
def index():
    doctors = Doctor.query.all()
    return render_template('index.html', doctors=doctors)


@app.route('/book', methods=['GET', 'POST'])
def book():
    doctors = Doctor.query.all()
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        doctor_id = request.form['doctor']
        date = request.form['date']
        time = request.form['time']

        appointment = Appointment(patient_name=name, email=email, phone=phone,
                                  doctor_id=doctor_id, date=date, time=time)
        db.session.add(appointment)
        db.session.commit()

        doctor = Doctor.query.get(doctor_id)
        message = f"Dear {name}, your appointment with {doctor.name} ({doctor.specialization}) is booked for {date} at {time}."
        send_email(app, "Appointment Confirmation", [email], message)
        send_sms(phone, message)

        flash('Appointment booked successfully!', 'success')
        return redirect(url_for('index'))
    return render_template('book.html', doctors=doctors)


@app.route('/doctor_login', methods=['GET', 'POST'])
def doctor_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        doctor = Doctor.query.filter_by(username=username, password=password).first()
        if doctor:
            session['doctor_id'] = doctor.id
            flash(f'Welcome, {doctor.name}!', 'success')
            return redirect(url_for('doctor_dashboard'))
        else:
            flash('Invalid credentials', 'danger')
    return render_template('doctor_login.html')


@app.route('/doctor_dashboard')
def doctor_dashboard():
    if 'doctor_id' not in session:
        return redirect(url_for('doctor_login'))
    doctor = Doctor.query.get(session['doctor_id'])
    appointments = Appointment.query.filter_by(doctor_id=doctor.id).all()
    return render_template('doctor_dashboard.html', doctor=doctor, appointments=appointments)


@app.route('/remind/<int:id>')
def remind(id):
    appointment = Appointment.query.get_or_404(id)
    doctor = Doctor.query.get(appointment.doctor_id)
    message = f"Reminder: Your appointment with {doctor.name} on {appointment.date} at {appointment.time}."
    send_email(app, "Appointment Reminder", [appointment.email], message)
    send_sms(appointment.phone, message)
    flash('Reminder sent successfully!', 'info')
    return redirect(url_for('doctor_dashboard'))


@app.route('/logout')
def logout():
    session.pop('doctor_id', None)
    flash('Logged out successfully.', 'info')
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)
