from flask import Blueprint, redirect, url_for
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

from extensions import db

from models.doctor_model import Doctor
from models.time_slot_model import Time_Slot
from models.base import Appointment_Base
from datetime import datetime, timedelta


generate_database_bp = Blueprint('generate_database_bp', __name__)


def generate_time_slots(opening_time, closing_time, slot_minutes=45):
    time_format = "%H:%M"
    opening_time = datetime.strptime(opening_time, time_format)
    closing_time = datetime.strptime(closing_time, time_format)

    slots = []
    current_time = opening_time

    while current_time + timedelta(minutes=slot_minutes) <= closing_time:
        slot = f"{current_time.strftime(time_format)}"
        slots.append(slot)
        current_time += timedelta(minutes=slot_minutes)

    return slots


@generate_database_bp.route('/generate_database')
def generate_database():
    db_session = sessionmaker(bind=db.engine)()
    doctors = db_session.query(Doctor).all()

    for doctor in doctors:
        engine = create_engine(f'sqlite:///instance/{doctor.Regd_ID}.db')
        slot_session = sessionmaker(bind=engine)()

        Appointment_Base.metadata.create_all(engine)

        slots = generate_time_slots(doctor.Open_Hour, doctor.Close_Hour)
        for slot_time in slots:
            slot = Time_Slot(Slot_Time=slot_time)
            slot_session.add(slot)

        slot_session.commit()
        slot_session.close()

    db_session.close()
    return redirect(url_for('index'))
