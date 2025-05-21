from flask import Blueprint, render_template, session, jsonify, request

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from geopy.distance import geodesic

from models.doctor_model import Doctor  

from extensions import db

recommend_doctor_bp = Blueprint('recommend_doctor_bp', __name__)

@recommend_doctor_bp.route('/recommend_doctor', methods=['GET'])
def recommend_doctor():

    session['radius'] = 2

    if session['disease'] == 'Diabetes':
        
        doctors = db.session.query(Doctor).filter(\
            Doctor.District == session['district'],\
            Doctor.Specialization == 'Diabetologist').all()

    elif session['disease'] == 'Heart Disease':

        doctors = db.session.query(Doctor).filter(\
            Doctor.District == session['district'],\
            Doctor.Specialization == 'Cardiologist').all()
        
    user_location = (session['latitude'], session['longitude'])
    
    nearby_doctors = [doc for doc in doctors \
                      if geodesic(user_location, \
                                  (doc.Latitude, doc.Longitude)).km < session['radius']]
    
    db.session.close()
    
    return render_template('doctor_recommendation.html', doctors=nearby_doctors)


@recommend_doctor_bp.route('/get_radius', methods=['POST'])
def get_radius():
    req = request.get_json()
    radius = req.get('radius')

    session['radius'] = int(radius)

    if session['disease'] == 'Diabetes':
        
        doctors = db.session.query(Doctor).filter(\
            Doctor.District == session['district'],\
            Doctor.Specialization == 'Diabetologist').all()

    elif session['disease'] == 'Heart Disease':

        doctors = db.session.query(Doctor).filter(\
            Doctor.District == session['district'],\
            Doctor.Specialization == 'Cardiologist').all()
        
    user_location = (session['latitude'], session['longitude'])
    
    nearby_doctors = [doc for doc in doctors \
                      if geodesic(user_location, \
                                  (doc.Latitude, doc.Longitude)).km < session['radius']]

    nearby_doctors = [{'Regd_ID':doc.Regd_ID,
                       'First_Name':doc.First_Name,
                       'Middle_Name':doc.Middle_Name,
                       'Last_Name':doc.Last_Name,
                       'Email_ID':doc.Email_ID,
                       'Phone_No':doc.Phone_No,
                       'Location':doc.Location,
                       'City':doc.City,
                       'District':doc.District,
                       'State':doc.State,
                       'Consult_Fees':doc.Consult_Fees,
                       'Photo':doc.Photo} for doc in nearby_doctors]
    
    return jsonify({'nearby_doctors': nearby_doctors})
