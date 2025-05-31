# Flask and related module imports
from flask import Flask
from flask import request, render_template, session, redirect, url_for

# SQLAlchemy and ORM imports
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import sessionmaker

# Password hashing utilities
from werkzeug.security import generate_password_hash, check_password_hash

# Database extension import
from extensions import db

# Base metadata for creating doctor and appointment tables
from models.base import Doctor_Base
from models.base import Appointment_Base

# Models for Doctor, Appointment, and Time Slots
from models.doctor_model import Doctor
from models.appointment_model import Appointment
from models.time_slot_model import Time_Slot

# Doctor route Blueprints
from doctor_routes.doctor_registration import doctor_register_bp
from doctor_routes.doctor_login import doctor_login_bp
from doctor_routes.doctor_dashboard import doctor_dashboard_bp

# Support route Blueprint
from support_routes.support_contact import contact_bp

# Miscellaneous routes (database and map generation)
from miscellaneous_routes.generate_database import generate_database_bp
from miscellaneous_routes.generate_map import generate_map_bp

# Prediction route Blueprints
from prediction_routes.dia_prediction import dia_predict_bp
from prediction_routes.heart_prediction import heart_predict_bp

# Appointment-related Blueprints
from appointment_routes.doctor_recommendation import recommend_doctor_bp
from appointment_routes.doctor_appointment import appointment_bp

# Chatbot Blueprint
from chatbot_routes.medical_chatbot import chatbot_bp


# Initialize Flask app and configure secret key
appy3 = Flask(__name__)
appy3.config['SECRET_KEY'] = '6fd8dbd9521a00524526a04da82e981c'

# Configure main doctor database
appy3.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///Registered_Doctors.db'
db.init_app(appy3)


# Register all Blueprints with the Flask app
appy3.register_blueprint(doctor_register_bp)
appy3.register_blueprint(doctor_login_bp)
appy3.register_blueprint(doctor_dashboard_bp)
appy3.register_blueprint(contact_bp)
appy3.register_blueprint(generate_database_bp)
appy3.register_blueprint(generate_map_bp)
appy3.register_blueprint(dia_predict_bp)
appy3.register_blueprint(heart_predict_bp)
appy3.register_blueprint(recommend_doctor_bp)
appy3.register_blueprint(appointment_bp)
appy3.register_blueprint(chatbot_bp)


# Create Doctor table(s) on app context
with appy3.app_context():
    Doctor_Base.metadata.create_all(db.engine)


# Home route with optional user greeting
@appy3.route('/')
def index():
    if 'doctor_id' in session and 'role' in session:
        user_message = f'Dr. {session["username"]}'
    else:
        user_message = ''
    return render_template('index.html', message=user_message)


# Route to clear session and logout user
@appy3.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('doctor_login_bp.doctor_login'))


# Route to check current session data (for debugging)
@appy3.route('/check_session')
def check_session():
    return f"Session data: {session}"


# Protected route only accessible to logged-in users
@appy3.route('/protected')
def protected():
    if 'username' not in session:
        return redirect(url_for('doctor_login_bp.doctor_login'))
    return "This is a protected page."


# Run the app on specified host and port
if __name__ == '__main__':
    appy3.run(debug=True, host='0.0.0.0', port=10000)
