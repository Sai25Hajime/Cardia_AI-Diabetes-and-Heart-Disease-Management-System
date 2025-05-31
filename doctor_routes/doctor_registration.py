# Standard library for file path operations
import os

# Flask modules for request handling and rendering
from flask import Blueprint, request, render_template

# Utility for securely hashing passwords
from werkzeug.security import generate_password_hash

# SQLAlchemy tools for creating and managing sessions
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# PIL for handling and resizing uploaded image files
from PIL import Image

# Modules for working with dates and times
from datetime import datetime, timedelta

# Import models used in this route
from models.doctor_model import Doctor
from models.time_slot_model import Time_Slot
from models.base import Appointment_Base

# Import shared extensions and project root path
from extensions import db
from extensions import root_path

# Create a Blueprint for doctor registration
doctor_register_bp = Blueprint("doctor_register_bp", __name__, template_folder="templates")


# Utility function to generate time slots between opening and closing times
def generate_time_slots(opening_time, closing_time, slot_minutes=45):
    time_format = "%H:%M"
    opening_time = datetime.strptime(opening_time, time_format)
    closing_time = datetime.strptime(closing_time, time_format)

    slots = []
    current_time = opening_time

    # Generate time slots until closing time is reached
    while current_time + timedelta(minutes=slot_minutes) <= closing_time:
        end_time = current_time + timedelta(minutes=slot_minutes)
        slot = f"{current_time.strftime(time_format)}"
        slots.append(slot)
        current_time = end_time

    return slots


# Route for registering a doctor (GET to show form, POST to submit form)
@doctor_register_bp.route('/doctor_register', methods=['GET', 'POST'])
def doctor_register():
    if request.method == "POST":
        try:
            # Collect form data
            regd_id = request.form.get("regd-id")
            first_name = request.form.get("first-name")
            middle_name = request.form.get("middle-name")
            last_name = request.form.get("last-name")
            gender = request.form.get("gender")
            email = request.form.get("email")
            phone = request.form.get("phone")
            location = request.form.get("location")
            city = request.form.get("city")
            district = request.form.get('district')
            state = request.form.get("state")
            latitude = request.form.get("latitude")
            longitude = request.form.get("longitude")
            specialization = request.form.get("specialization")
            open_time = request.form.get("opening-time")
            close_time = request.form.get("closing-time")
            consult_fees = request.form.get("consult-fees")
            consult_days = ", ".join(request.form.getlist("consult-days"))  # Convert list to string

            # Process uploaded photo
            photo = request.files.get("photo")
            image = Image.open(photo)
            image.thumbnail((150, 150))  # Resize image to thumbnail
            photo_path = f'photos/Dr.{first_name}_{last_name}.jpeg'  # Define photo path
            image.save(os.path.join(root_path, 'static', photo_path))  # Save photo to static folder

            # Hash password for secure storage
            password = request.form.get("password")
            hashed_password = generate_password_hash(password, method='pbkdf2:sha256')

            # Create Doctor object with collected data
            new_doctor = Doctor(
                Regd_ID=regd_id,
                First_Name=first_name,
                Middle_Name=middle_name,
                Last_Name=last_name,
                Gender=gender,
                Email_ID=email,
                Phone_No=phone,
                Location=location,
                City=city,
                District=district,
                State=state,
                Latitude=latitude,
                Longitude=longitude,
                Specialization=specialization,
                Open_Hour=open_time,
                Close_Hour=close_time,
                Consult_Fees=consult_fees,
                Consult_Days=consult_days,
                Photo=photo_path,
                Password=hashed_password
            )

            # Save doctor info in the shared database
            db.session.add(new_doctor)
            db.session.commit()

            # Create a dedicated SQLite DB for the doctor using their regd_id
            engine = create_engine(f'sqlite:///instance//{regd_id}.db')
            db_session = sessionmaker(bind=engine)()
            
            # Create appointment-related tables in the doctor's DB
            Appointment_Base.metadata.create_all(engine)

            # Generate and store the doctor's available time slots
            slots = generate_time_slots(open_time, close_time)
            for slot in slots:
                db_session.add(Time_Slot(Slot_Time=slot))

            db_session.commit()
            db_session.close()

            # Show success message on successful registration
            return render_template("success.html", message="Doctor Registration Successful", login_url="/doctor_login")

        except Exception as e:
            # Rollback in case of error and show error message
            db.session.rollback()
            return str(e)

    # For GET request, render the registration form
    return render_template('doctor_registration.html')
