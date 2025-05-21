from flask import Blueprint, request, session, render_template, redirect, url_for

import numpy as np
import pickle

from extensions import heart_model

heart_predict_bp = Blueprint('heart_predict_bp', __name__, template_folder = 'templates')


@heart_predict_bp.route('/heart_step1', methods=['GET', 'POST'])
def heart_step1():
    session['disease'] = 'Heart Disease'
    
    if request.method == 'POST':
        session['first_name'] = request.form.get('first-name')
        session['middle_name'] = request.form.get('middle-name')
        session['last_name'] = request.form.get('last-name')
        
        session['age'] = request.form.get('age')
        session['age'] = int(session['age'])
        
        session['gender'] = request.form.get('gender')
        
        session['phone'] = request.form.get('phone')
        session['email'] = request.form.get('email')
        
        session['location'] = request.form.get('location')
        session['city'] = request.form.get('city')
        session['district'] = request.form.get('district')
        session['state'] = request.form.get('state')
        
        session['latitude'] = request.form.get('latitude')
        session['latitude'] = float(session['latitude'])
        
        session['longitude'] = request.form.get('longitude')
        session['longitude'] = float(session['longitude'])

        return redirect(url_for('heart_predict_bp.heart_step2'))

    return render_template('heart_step1.html')


@heart_predict_bp.route('/heart_step2', methods=['GET', 'POST'])
def heart_step2():
    if request.method == 'POST':
        session['chest_pain'] = request.form.get('chest_pain')

        session['resting_bp'] = int(request.form.get('resting_bp'))
        session['total_cholesterol'] = int(request.form.get('total_cholesterol'))
        session['fasting_sugar'] = int(request.form.get('fasting_sugar'))

        session['resting_ecg'] = request.form.get('resting_ecg')
        session['max_heart_rate'] = int(request.form.get('max_heart_rate'))

        session['exer_angina'] = request.form.get('exer_angina')
        session['old_peak'] = float(request.form.get('old_peak'))

        session['st_slope'] = request.form.get('st_slope')
        session['blood_vessel'] = int(request.form.get('blood_vessel'))

        session['thalasemmia'] = request.form.get('thalasemmia')

        return redirect(url_for('heart_predict_bp.heart_predict'))

    return render_template('heart_step2.html')



@heart_predict_bp.route('/heart_predict', methods=['GET'])
def heart_predict():
    
    age = session['age']
    
    gender = 1 if session['gender'] == 'Male' else 0

    chest_pain_map = {'Typical Angina': 0, 'Atypical Angina' : 1, 'Non-Anginal' : 2, 'Asymptomatic' : 3}
    chest_pain = chest_pain_map.get(session['chest_pain'])

    resting_bp = session['resting_bp']
    total_cholesterol = session['total_cholesterol']

    fasting_sugar = 1 if session['fasting_sugar'] > 120 else 0
    
    ecg_map = {'Normal': 0, 'ST' : 1, 'LVH' : 2}
    resting_ecg = ecg_map.get(session['resting_ecg'])

    max_heart_rate = session['max_heart_rate']

    exer_angina_map = {'No' : 0, 'Yes' : 1}
    exer_angina = exer_angina_map.get(session['exer_angina'])

    old_peak = session['old_peak']

    st_slope_map = {'Up': 0, 'Flat': 1, 'Down' : 2}
    st_slope = st_slope_map.get(session['st_slope'])

    blood_vessel = session['blood_vessel']

    thalasemmia_map = {'None' : 0, 'Normal' : 1, 'Fixed Defect' : 2, 'Reversible Defect' : 3}
    thalasemmia = thalasemmia_map.get(session['thalasemmia'])
    
    params = np.array([[age, gender, chest_pain, resting_bp, total_cholesterol, \
                        fasting_sugar, resting_ecg, max_heart_rate, exer_angina, \
                        old_peak, st_slope, blood_vessel, thalasemmia]])

    predict = heart_model.predict(params)[0]
    session['predict'] = 'Heart Disease' if predict == 1 else 'No Heart Disease'

    return render_template('final_predict.html')
