from sqlalchemy import Column, Integer, String
from .base import Appointment_Base

class Time_Slot(Appointment_Base):
    __tablename__ = 'Time_Slot'

    Slot_ID = Column(Integer, primary_key=True, autoincrement=True)
    Slot_Time = Column(String(20), nullable=False)
