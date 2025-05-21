from sqlalchemy import Column, Integer, String, Float
from .base import Doctor_Base

class Doctor(Doctor_Base):
    __tablename__ = 'Doctor'

    Regd_ID = Column(Integer, primary_key=True, autoincrement=True)
    First_Name = Column(String(100), nullable=False)
    Middle_Name = Column(String(100), nullable=True)
    Last_Name = Column(String(100), nullable=False)
    
    Gender = Column(String(6), nullable=False)

    Email_ID = Column(String(150), nullable=True)
    Phone_No = Column(String(15), nullable=False)

    Location = Column(String(200), nullable=False)
    City = Column(String(200), nullable=False)
    District = Column(String(100), nullable=False)
    State = Column(String(200), nullable=False)

    Latitude = Column(Float, nullable=False)
    Longitude = Column(Float, nullable=False)

    Specialization = Column(String(100), nullable=False)

    Consult_Days = Column(String(100), nullable=False)
    Open_Hour = Column(String(20), nullable=False)
    Close_Hour = Column(String(20), nullable=False)
    Consult_Fees = Column(Integer, nullable=False)

    Photo = Column(String(500), nullable=False)

    Password = Column(String(256), nullable=False)
