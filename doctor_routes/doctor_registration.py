import os

from flask import Blueprint, request, render_template

from werkzeug.security import generate_password_hash

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from PIL import Image

from datetime import datetime, timedelta

from models.doctor_model import Doctor
from models.time_slot_model import Time_Slot
from models.base import Appointment_Base

from extensions import db
from extensions import root_path

doctor_register_bp = Blueprint("doctor_register_bp", __name__, template_folder="templates")

def generate_time_slots(opening_time, closing_time, slot_minutes=45):
    time_format = "%H:%M"
    opening_time = datetime.strptime(opening_time, time_format)
    closing_time = datetime.strptime(closing_time, time_format)

    slots = []
    current_time = opening_time

    while current_time + timedelta(minutes=slot_minutes) <= closing_time:
        end_time = current_time + timedelta(minutes=slot_minutes)
        slot = f"{current_time.strftime(time_format)}"
        slots.append(slot)
        current_time = end_time

    return slots


@doctor_register_bp.route('/doctor_register', methods=['GET', 'POST'])
def doctor_register():
    if request.method == "POST":
        try:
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
            consult_days = ", ".join(request.form.getlist("consult-days"))

            # Save photo
            photo = request.files.get("photo")
            image = Image.open(photo)
            image.thumbnail((150, 150))
            photo_path = f'photos/Dr.{first_name}_{last_name}.jpeg'
            image.save(os.path.join(root_path, 'static', photo_path))

            # Encrypt password
            password = request.form.get("password")
            hashed_password = generate_password_hash(password, method='pbkdf2:sha256')

            # Create doctor entry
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
                Photo= photo_path,
                Password=hashed_password)

            db.session.add(new_doctor)
            db.session.commit()

            # Create individual doctor DB for appointments
            engine = create_engine(f'sqlite:///instance//{regd_id}.db')
            db_session = sessionmaker(bind=engine)
            db_session = db_session()
            
            Appointment_Base.metadata.create_all(engine)

            slots = generate_time_slots(open_time, close_time)
            for slot in slots:
                db_session.add(Time_Slot(Slot_Time=slot))

            db_session.commit()
            db_session.close()

            return render_template("success.html", message="Doctor Registration Successful", login_url="/doctor_login")

        except Exception as e:
            db.session.rollback()
            return str(e)

    return render_template('doctor_registration.html')
