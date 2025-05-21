from flask import Blueprint, render_template, session, redirect, url_for, flash

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from models.appointment_model import Appointment

from datetime import date


doctor_dashboard_bp = Blueprint('doctor_dashboard_bp', __name__, template_folder='templates')

@doctor_dashboard_bp.route('/doctor_dashboard')
def doctor_dashboard():
    if 'doctor_id' in session and session.get('role') == 'doctor':

        engine = create_engine(f'sqlite:///instance//{session["doctor_id"]}.db')
        db_session = sessionmaker(bind=engine)()

        today = date.today()
        today = today.strftime('%Y-%m-%d')

        appointments = db_session.query(Appointment).filter(Appointment.Date == today).all()
        
        return render_template('doctor_dashboard.html', appointments = appointments)
    
    else:
        flash("You must be logged in as a doctor to access this page.", "danger")
        return redirect(url_for('doctor_login_bp.doctor_login'))
