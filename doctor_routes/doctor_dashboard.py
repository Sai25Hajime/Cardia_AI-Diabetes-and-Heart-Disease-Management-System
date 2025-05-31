# Import necessary modules from Flask
from flask import Blueprint, render_template, session, redirect, url_for, flash

# Import SQLAlchemy engine and session maker
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Import the Appointment model to query appointment data
from models.appointment_model import Appointment

# Import date class to get today's date
from datetime import date

# Create a Blueprint for the doctor dashboard
doctor_dashboard_bp = Blueprint('doctor_dashboard_bp', __name__, template_folder='templates')

# Define route for doctor dashboard
@doctor_dashboard_bp.route('/doctor_dashboard')
def doctor_dashboard():
    # Check if the user is logged in and is a doctor
    if 'doctor_id' in session and session.get('role') == 'doctor':

        # Create a connection to the doctor's personal database using their ID
        engine = create_engine(f'sqlite:///instance//{session["doctor_id"]}.db')
        db_session = sessionmaker(bind=engine)()  # Create a DB session

        # Get today's date in 'YYYY-MM-DD' format
        today = date.today()
        today = today.strftime('%Y-%m-%d')

        # Query all appointments scheduled for today
        appointments = db_session.query(Appointment).filter(Appointment.Date == today).all()
        
        # Render the doctor dashboard template with today's appointments
        return render_template('doctor_dashboard.html', appointments=appointments)
    
    else:
        # If not logged in as a doctor, flash a message and redirect to the login page
        flash("You must be logged in as a doctor to access this page.", "danger")
        return redirect(url_for('doctor_login_bp.doctor_login'))
