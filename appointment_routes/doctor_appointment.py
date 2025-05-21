from flask import Blueprint, render_template, request, session, jsonify

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import osmnx as ox
import networkx as nx

import os
import pickle

from time import sleep

from models.doctor_model import Doctor
from models.appointment_model import Appointment
from models.time_slot_model import Time_Slot

from extensions import map_path

from support_routes import SMTP

appointment_bp = Blueprint('appointment_bp', __name__, template_folder = 'templates')


def create_route_map():
    district_map_path = os.path.join(map_path, f'{session["district"]}.pkl')

    if (os.path.exists(district_map_path)):
        district_map = pickle.load(open(f'{district_map_path}', 'rb'))

    else:
        district_map = ox.graph_from_place(session['district'], network_type = 'drive')
        pickle.dump(district_map, open(f'{district_map_path}', 'wb'))
 

    def heuristic(a, b):
        a = district_map._node[a]
        b = district_map._node[b]

        x1, y1 = (a['x'], a['y'])
        x2, y2 = (b['x'], b['y'])

        return abs(x1-x2) + abs(y1-y2)

    
    coords = ((session['longitude'], session['latitude']), \
              (session['doctor_longitude'], session['doctor_latitude']))
    

    start = ox.nearest_nodes(district_map, float(coords[0][0]), float(coords[0][1]))
    end = ox.nearest_nodes(district_map, float(coords[1][0]), float(coords[1][1]))

    route = nx.astar_path(district_map, start, end, heuristic, 'length')

    route_map = ox.routing.route_to_gdf(district_map, route, weight = 'length').explore()
    route_map = route_map._repr_html_()

    return route_map


@appointment_bp.route('/make_appointment', methods=['GET', 'POST'])
def make_appointment():
    if request.method == 'POST':
        doctor_id = request.form.get('doctor_id')
        
        engine = create_engine('sqlite:///instance//Registered_Doctors.db')
        db_session = sessionmaker(bind=engine)()
        
        doctor = db_session.query(Doctor).filter(Doctor.Regd_ID == doctor_id).first()

        session['doctor_longitude'] = doctor.Longitude
        session['doctor_latitude'] = doctor.Latitude

        route_map = create_route_map()

        db_session.close()
        
        return render_template('make_appointment.html', doctor=doctor, route_map=route_map)
    
    return render_template('doctor_recommendation.html')


@appointment_bp.route('/book_appointment', methods=['POST'])
def book_appointment():
    session['doctor_id'] = request.form.get('doctor_id')
    session['doctor_name'] = request.form.get('doctor_name')
    
    session['appointment_date'] = request.form.get('appointment_date')
    session['appointment_time'] = request.form.get('appointment_time')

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

        Prediction=session['predict'])

    while True:
        try:
            SMTP.send_appointment_mail()
            break
        
        except:
            sleep(1)
            continue
            
    engine = create_engine(f'sqlite:///instance//{session["doctor_id"]}.db')
    db_session = sessionmaker(bind=engine)()
    db_session.add(appointment)
    db_session.commit()
    db_session.close()

    return render_template('book_appointment.html')


@appointment_bp.route('/find_time_slots', methods=['POST'])
def find_time_slots():
    req = request.get_json()
    doctor_id = req.get('id')
    date = req.get('date')

    free = []
    engine = create_engine(f'sqlite:///instance//{doctor_id}.db')
    db_session = sessionmaker(bind=engine)()

    slots = db_session.query(Time_Slot).all()
    for slot in slots:
        if not db_session.query(Appointment).filter_by(Time=slot.Slot_Time, Date=date).first():
            free.append(slot.Slot_Time)

    db_session.close()
    return jsonify({'free': free})
