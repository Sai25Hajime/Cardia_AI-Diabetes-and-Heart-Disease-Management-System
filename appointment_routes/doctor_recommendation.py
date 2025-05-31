# Importing necessary libraries and modules
from flask import Blueprint, render_template, session, jsonify, request
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from geopy.distance import geodesic  # Used to calculate distance between user and doctor

# Import Doctor model
from models.doctor_model import Doctor  

# Importing the database instance
from extensions import db

# Creating a blueprint for doctor recommendation features
recommend_doctor_bp = Blueprint('recommend_doctor_bp', __name__)

# ----------------------------- #
# Route to render doctor recommendations based on location and disease
@recommend_doctor_bp.route('/recommend_doctor', methods=['GET'])
def recommend_doctor():

    # Set default search radius to 2 km
    session['radius'] = 2

    # Filter doctors by disease type and user's district
    if session['disease'] == 'Diabetes':
        # Get all diabetologists in the same district
        doctors = db.session.query(Doctor).filter(
            Doctor.District == session['district'],
            Doctor.Specialization == 'Diabetologist'
        ).all()

    elif session['disease'] == 'Heart Disease':
        # Get all cardiologists in the same district
        doctors = db.session.query(Doctor).filter(
            Doctor.District == session['district'],
            Doctor.Specialization == 'Cardiologist'
        ).all()
        
    # Extract user's latitude and longitude from session
    user_location = (session['latitude'], session['longitude'])

    # Filter only those doctors who are within the radius from user's location
    nearby_doctors = [
        doc for doc in doctors 
        if geodesic(user_location, (doc.Latitude, doc.Longitude)).km < session['radius']
    ]
    
    # Close DB session to avoid connection leaks
    db.session.close()
    
    # Render the results on the recommendation template
    return render_template('doctor_recommendation.html', doctors=nearby_doctors)

# ----------------------------- #
# API route to update the search radius dynamically and return doctors as JSON
@recommend_doctor_bp.route('/get_radius', methods=['POST'])
def get_radius():
    # Get radius value from the JSON request
    req = request.get_json()
    radius = req.get('radius')

    # Update the radius in the session
    session['radius'] = int(radius)

    # Filter doctors by disease and district again using updated radius
    if session['disease'] == 'Diabetes':
        doctors = db.session.query(Doctor).filter(
            Doctor.District == session['district'],
            Doctor.Specialization == 'Diabetologist'
        ).all()

    elif session['disease'] == 'Heart Disease':
        doctors = db.session.query(Doctor).filter(
            Doctor.District == session['district'],
            Doctor.Specialization == 'Cardiologist'
        ).all()
        
    # Get user location from session
    user_location = (session['latitude'], session['longitude'])
    
    # Filter doctors within the updated radius
    nearby_doctors = [
        doc for doc in doctors 
        if geodesic(user_location, (doc.Latitude, doc.Longitude)).km < session['radius']
    ]

    # Convert doctor objects into a list of dictionaries (serializable)
    nearby_doctors = [{
        'Regd_ID': doc.Regd_ID,
        'First_Name': doc.First_Name,
        'Middle_Name': doc.Middle_Name,
        'Last_Name': doc.Last_Name,
        'Email_ID': doc.Email_ID,
        'Phone_No': doc.Phone_No,
        'Location': doc.Location,
        'City': doc.City,
        'District': doc.District,
        'State': doc.State,
        'Consult_Fees': doc.Consult_Fees,
        'Photo': doc.Photo
    } for doc in nearby_doctors]
    
    # Return the nearby doctors as a JSON response
    return jsonify({'nearby_doctors': nearby_doctors})
