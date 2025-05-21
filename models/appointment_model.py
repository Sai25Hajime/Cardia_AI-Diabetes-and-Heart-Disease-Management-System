from sqlalchemy import Column, Integer, String, Float
from .base import Appointment_Base

class Appointment(Appointment_Base):
    __tablename__ = 'Appointment'
    
    Appoint_ID = Column(Integer, primary_key=True, autoincrement=True)
    Date = Column(String(20), nullable=False)
    Time = Column(String(20), nullable=False)

    First_Name = Column(String(100), nullable=False)
    Middle_Name = Column(String(100), nullable=True)
    Last_Name = Column(String(100), nullable=False)

    Age = Column(Integer, nullable=False)
    Gender = Column(String(5), nullable=False)

    Email_ID = Column(String(150), nullable=True)
    Phone_No = Column(String(15), unique=True, nullable=False)
    Location = Column(String(200), nullable=False)

    City = Column(String(200), nullable=False)
    District = Column(String(100), nullable=False)
    State = Column(String(200), nullable=False)

    Latitude = Column(Float, nullable=False)
    Longitude = Column(Float, nullable=False)

    Report_Details = Column(String(300), nullable=False)
    Prediction = Column(String(100), nullable=False)
