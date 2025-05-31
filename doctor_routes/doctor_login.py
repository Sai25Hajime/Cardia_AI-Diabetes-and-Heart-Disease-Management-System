# Import necessary modules from Flask
from flask import Blueprint, request, render_template, redirect, url_for, session

# Import function to verify hashed passwords
from werkzeug.security import check_password_hash

# Import the Doctor model to query login credentials
from models.doctor_model import Doctor

# Import the doctor dashboard Blueprint (used for redirect after login)
from doctor_routes.doctor_dashboard import doctor_dashboard_bp

# Import SQLAlchemy database instance
from extensions import db

# Create a Blueprint for doctor login
doctor_login_bp = Blueprint('doctor_login_bp', __name__, template_folder='templates')

# Define route for doctor login that supports both GET and POST methods
@doctor_login_bp.route('/doctor_login', methods=['GET', 'POST'])
def doctor_login():
    # If the login form is submitted via POST
    if request.method == 'POST':
        # Retrieve registration ID and password from form
        regd_id = request.form.get('regd_id')
        password = request.form.get('password')

        # Look up the doctor in the database using the registration ID
        doctor = db.session.query(Doctor).filter(Doctor.Regd_ID == regd_id).first()

        # If doctor exists and the password matches (hashed comparison)
        if doctor and check_password_hash(doctor.Password, password):
            # Store necessary information in session for authenticated access
            session['username'] = doctor.First_Name + ' ' + doctor.Middle_Name + ' ' + doctor.Last_Name
            session['doctor_id'] = doctor.Regd_ID
            session['role'] = 'doctor'
            
            # Redirect to the doctor's dashboard after successful login
            return redirect(url_for('doctor_dashboard_bp.doctor_dashboard'))
        
        else:
            # If credentials are invalid, reload login page with error message
            return render_template('doctor_login.html', error="Invalid username or password!")

    # If GET request, simply render the login form
    return render_template('doctor_login.html')
