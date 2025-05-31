from flask import Blueprint, request, session, render_template, redirect, url_for

import numpy as np
import pickle

from extensions import heart_model  # Pre-trained heart disease prediction model

# Create a Blueprint for heart disease prediction routes
heart_predict_bp = Blueprint('heart_predict_bp', __name__, template_folder='templates')


# Step 1 route: Collect basic personal and location information from user
@heart_predict_bp.route('/heart_step1', methods=['GET', 'POST'])
def heart_step1():
    # Store the disease type in session for later reference
    session['disease'] = 'Heart Disease'
    
    if request.method == 'POST':
        # Save personal information from form inputs into session variables
        session['first_name'] = request.form.get('first-name')
        session['middle_name'] = request.form.get('middle-name')
        session['last_name'] = request.form.get('last-name')
        
        # Convert age to integer for consistent data type
        session['age'] = int(request.form.get('age'))
        
        session['gender'] = request.form.get('gender')
        
        session['phone'] = request.form.get('phone')
        session['email'] = request.form.get('email')
        
        # Location details for potential geographic use or records
        session['location'] = request.form.get('location')
        session['city'] = request.form.get('city')
        session['district'] = request.form.get('district')
        session['state'] = request.form.get('state')
        
        # Latitude and longitude converted to floats
        session['latitude'] = float(request.form.get('latitude'))
        session['longitude'] = float(request.form.get('longitude'))

        # Redirect to step 2 form after saving step 1 data
        return redirect(url_for('heart_predict_bp.heart_step2'))

    # Render the first step form for GET requests
    return render_template('heart_step1.html')


# Step 2 route: Collect detailed clinical and test-related information
@heart_predict_bp.route('/heart_step2', methods=['GET', 'POST'])
def heart_step2():
    if request.method == 'POST':
        # Collect chest pain type as string
        session['chest_pain'] = request.form.get('chest_pain')

        # Collect integer numeric inputs from form
        session['resting_bp'] = int(request.form.get('resting_bp'))
        session['total_cholesterol'] = int(request.form.get('total_cholesterol'))
        session['fasting_sugar'] = int(request.form.get('fasting_sugar'))

        # Collect resting ECG result as string
        session['resting_ecg'] = request.form.get('resting_ecg')

        session['max_heart_rate'] = int(request.form.get('max_heart_rate'))

        # Collect exercise-induced angina as string
        session['exer_angina'] = request.form.get('exer_angina')

        session['old_peak'] = float(request.form.get('old_peak'))

        # Collect ST slope category as string
        session['st_slope'] = request.form.get('st_slope')

        session['blood_vessel'] = int(request.form.get('blood_vessel'))

        # Collect thalassemia condition as string
        session['thalasemmia'] = request.form.get('thalasemmia')

        # After saving all step 2 data, redirect to prediction route
        return redirect(url_for('heart_predict_bp.heart_predict'))

    # Render the second step form on GET request
    return render_template('heart_step2.html')


# Prediction route: Prepare data, map categorical variables, run prediction, and display result
@heart_predict_bp.route('/heart_predict', methods=['GET'])
def heart_predict():
    # Retrieve age and gender, map gender string to numeric (1=Male, 0=Female)
    age = session['age']
    gender = 1 if session['gender'] == 'Male' else 0

    # Map categorical string inputs to numeric codes as expected by model
    chest_pain_map = {'Typical Angina': 0, 'Atypical Angina': 1, 'Non-Anginal': 2, 'Asymptomatic': 3}
    chest_pain = chest_pain_map.get(session['chest_pain'])

    resting_bp = session['resting_bp']
    total_cholesterol = session['total_cholesterol']

    # Convert fasting sugar to binary 0 or 1 (threshold at 120 mg/dl)
    fasting_sugar = 1 if session['fasting_sugar'] > 120 else 0

    ecg_map = {'Normal': 0, 'ST': 1, 'LVH': 2}
    resting_ecg = ecg_map.get(session['resting_ecg'])

    max_heart_rate = session['max_heart_rate']

    exer_angina_map = {'No': 0, 'Yes': 1}
    exer_angina = exer_angina_map.get(session['exer_angina'])

    old_peak = session['old_peak']

    st_slope_map = {'Up': 0, 'Flat': 1, 'Down': 2}
    st_slope = st_slope_map.get(session['st_slope'])

    blood_vessel = session['blood_vessel']

    thalasemmia_map = {'None': 0, 'Normal': 1, 'Fixed Defect': 2, 'Reversible Defect': 3}
    thalasemmia = thalasemmia_map.get(session['thalasemmia'])
    
    # Combine all features into a numpy array (2D) for model prediction
    params = np.array([[age, gender, chest_pain, resting_bp, total_cholesterol,
                        fasting_sugar, resting_ecg, max_heart_rate, exer_angina,
                        old_peak, st_slope, blood_vessel, thalasemmia]])

    # Predict heart disease presence: 1 = Heart Disease, 0 = No Heart Disease
    predict = heart_model.predict(params)[0]

    # Save human-readable prediction in session
    session['predict'] = 'Heart Disease' if predict == 1 else 'No Heart Disease'

    # Render the final prediction results page
    return render_template('final_predict.html')
