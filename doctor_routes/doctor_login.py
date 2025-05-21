from flask import Blueprint, request, render_template, redirect, url_for, session
from werkzeug.security import check_password_hash

from models.doctor_model import Doctor
from doctor_routes.doctor_dashboard import doctor_dashboard_bp

from extensions import db


doctor_login_bp = Blueprint('doctor_login_bp', __name__, template_folder='templates')

@doctor_login_bp.route('/doctor_login', methods=['GET', 'POST'])
def doctor_login():
    if request.method == 'POST':
        regd_id = request.form.get('regd_id')
        password = request.form.get('password')

        doctor = db.session.query(Doctor).filter(Doctor.Regd_ID == regd_id).first()

        if doctor and check_password_hash(doctor.Password, password):
            session['username'] = doctor.First_Name + ' ' + doctor.Middle_Name + ' ' + doctor.Last_Name
            session['doctor_id'] = doctor.Regd_ID
            session['role'] = 'doctor'
            
            return redirect(url_for('doctor_dashboard_bp.doctor_dashboard'))
        
        else:
            return render_template('doctor_login.html', error="Invalid username or password!")

    return render_template('doctor_login.html')
