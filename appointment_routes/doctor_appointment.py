# Import necessary Flask modules for routing, templating, and session management
from flask import Blueprint, render_template, request, session, jsonify

# Import SQLAlchemy components for database interaction
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Import libraries for geographic routing using OpenStreetMap data
import osmnx as ox
import networkx as nx

# Import OS and pickle modules for file handling and serialization
import os
import pickle

# Import sleep for retry mechanisms
from time import sleep

# Import custom models for doctor, appointment, and time slot data
from models.doctor_model import Doctor
from models.appointment_model import Appointment
from models.time_slot_model import Time_Slot

# Import path for saved maps
from extensions import map_path

# Import custom SMTP module for email functionality
from support_routes import SMTP

# Initialize Flask Blueprint for appointment-related routes
appointment_bp = Blueprint('appointment_bp', __name__, template_folder='templates')


# Function to create or load a routing map for the user's district and generate a route
def create_route_map():
    district_map_path = os.path.join(map_path, f'{session["district"]}.pkl')

    # Load pre-saved map if available, else download and save it
    if os.path.exists(district_map_path):
        district_map = pickle.load(open(f'{district_map_path}', 'rb'))
    else:
        district_map = ox.graph_from_place(session['district'], network_type='drive')
        pickle.dump(district_map, open(f'{district_map_path}', 'wb'))

    # Heuristic function for A* pathfinding using Manhattan distance
    def heuristic(a, b):
        a = district_map._node[a]
        b = district_map._node[b]
        x1, y1 = (a['x'], a['y'])
        x2, y2 = (b['x'], b['y'])
        return abs(x1 - x2) + abs(y1 - y2)

    # Get user's and doctor's coordinates
    coords = (
        (session['longitude'], session['latitude']),
        (session['doctor_longitude'], session['doctor_latitude'])
    )

    # Get the nearest nodes on the graph to the coordinates
    start = ox.nearest_nodes(district_map, float(coords[0][0]), float(coords[0][1]))
    end = ox.nearest_nodes(district_map, float(coords[1][0]), float(coords[1][1]))

    # Generate the optimal route using A* algorithm
    route = nx.astar_path(district_map, start, end, heuristic, 'length')

    # Convert route to HTML for rendering on the page
    route_map = ox.routing.route_to_gdf(district_map, route, weight='length').explore()
    route_map = route_map._repr_html_()

    return route_map


# Route to handle appointment booking form and route generation
@appointment_bp.route('/make_appointment', methods=['GET', 'POST'])
def make_appointment():
    if request.method == 'POST':
        doctor_id = request.form.get('doctor_id')

        # Connect to the doctor database
        engine = create_engine('sqlite:///instance//Registered_Doctors.db')
        db_session = sessionmaker(bind=engine)()

        # Get selected doctor's coordinates
        doctor = db_session.query(Doctor).filter(Doctor.Regd_ID == doctor_id).first()
        session['doctor_longitude'] = doctor.Longitude
        session['doctor_latitude'] = doctor.Latitude

        # Generate route map between user and doctor
        route_map = create_route_map()
        db_session.close()

        return render_template('make_appointment.html', doctor=doctor, route_map=route_map)

    return render_template('doctor_recommendation.html')


# Route to handle submission and saving of appointment to the doctor’s database
@appointment_bp.route('/book_appointment', methods=['POST'])
def book_appointment():
    # Store form data into session
    session['doctor_id'] = request.form.get('doctor_id')
    session['doctor_name'] = request.form.get('doctor_name')
    session['appointment_date'] = request.form.get('appointment_date')
    session['appointment_time'] = request.form.get('appointment_time')

    # Format report details based on prediction type
    if session['disease'] == 'Diabetes':
        session['report_details'] = (
            f"BMI => {session['bmi']}\n"
            f"Urea Level => {session['urea']} mg/dl\n"
            f"Creatinine Level => {session['creatinine']} mg/dl\n"
            f"HbA1c Level => {session['hba1c']} %\n"
            f"Triglycerides Level => {session['triglycerides']} mg/dl\n"
            f"Total Cholesterol => {session['total_cholesterol']} mg/dl\n"
            f"High-Density Cholesterol => {session['hd_cholesterol']} mg/dl\n"
            f"Low-Density Cholesterol => {session['ld_cholesterol']} mg/dl\n"
            f"Very Low-Density Cholesterol => {session['vld_cholesterol']} mg/dl"
        )

    elif session['disease'] == 'Heart Disease':
        session['report_details'] = (
            f"Chest Pain Type => {session['chest_pain']}\n"
            f"Resting BP => {session['resting_bp']}\n"
            f"Total Cholesterol => {session['total_cholesterol']}\n"
            f"Fasting Sugar > 120 mg/dl => {'Yes' if session['fasting_sugar'] > 120 else 'No'}\n"
            f"Resting ECG => {session['resting_ecg']}\n"
            f"Max Heart Rate => {session['max_heart_rate']}\n"
            f"Exercise-Induced Angina => {session['exer_angina']}\n"
            f"Old Peak => {session['old_peak']}\n"
            f"ST Slope => {session['st_slope']}\n"
            f"Major Blood Vessels Colored => {session['blood_vessel']}\n"
            f"Thalasemmia => {session['thalasemmia']}"
        )

    # Create Appointment object using session data
    appointment = Appointment(
        Date=session['appointment_date'],
        Time=session['appointment_time'],
        First_Name=session['first_name'],
        Middle_Name=session['middle_name'],
        Last_Name=session['last_name'],
        Age=session['age'],
        Gender=session['gender'],
        Email_ID=session['email'],
        Phone_No=session['phone'],
        Location=session['location'],
        City=session['city'],
        District=session['district'],
        State=session['state'],
        Latitude=session['latitude'],
        Longitude=session['longitude'],
        Report_Details=session['report_details'],
        Prediction=session['predict']
    )

    # Retry sending email until successful
    while True:
        try:
            SMTP.send_appointment_mail()
            break
        except:
            sleep(1)
            continue

    # Save appointment to doctor's database
    engine = create_engine(f'sqlite:///instance//{session["doctor_id"]}.db')
    db_session = sessionmaker(bind=engine)()
    db_session.add(appointment)
    db_session.commit()
    db_session.close()

    return render_template('book_appointment.html')


# Route to find free time slots for a given doctor and date
@appointment_bp.route('/find_time_slots', methods=['POST'])
def find_time_slots():
    req = request.get_json()
    doctor_id = req.get('id')
    date = req.get('date')

    free = []

    # Connect to the doctor's database
    engine = create_engine(f'sqlite:///instance//{doctor_id}.db')
    db_session = sessionmaker(bind=engine)()

    # Query all time slots and filter out already booked ones
    slots = db_session.query(Time_Slot).all()
    for slot in slots:
        if not db_session.query(Appointment).filter_by(Time=slot.Slot_Time, Date=date).first():
            free.append(slot.Slot_Time)

    db_session.close()
    return jsonify({'free': free})
