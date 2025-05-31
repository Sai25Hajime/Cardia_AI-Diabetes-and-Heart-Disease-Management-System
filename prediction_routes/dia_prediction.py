from flask import Blueprint, request, session, render_template, redirect, url_for

import numpy as np
from math import pow

from extensions import dia_model

# Create a Blueprint for diabetes prediction routes
dia_predict_bp = Blueprint('dia_predict_bp', __name__, template_folder='templates')


# Step 1 route: Collect basic personal and location information from user
@dia_predict_bp.route('/dia_step1', methods=['GET', 'POST'])
def dia_step1():
    # Store the disease type in session for future reference
    session['disease'] = 'Diabetes'
    
    if request.method == 'POST':
        # Save user personal info to session variables for multi-step form handling
        session['first_name'] = request.form.get('first-name')
        session['middle_name'] = request.form.get('middle-name')
        session['last_name'] = request.form.get('last-name')
        
        # Convert age input to integer
        session['age'] = int(request.form.get('age'))
        
        session['gender'] = request.form.get('gender')
        
        session['phone'] = request.form.get('phone')
        session['email'] = request.form.get('email')
        
        # Location details
        session['location'] = request.form.get('location')
        session['city'] = request.form.get('city')
        session['district'] = request.form.get('district')
        session['state'] = request.form.get('state')
        
        # Latitude and longitude converted to float for possible geolocation use
        session['latitude'] = float(request.form.get('latitude'))
        session['longitude'] = float(request.form.get('longitude'))

        # After saving step 1 data, redirect user to step 2 form
        return redirect(url_for('dia_predict_bp.dia_step2'))
    
    # Render step 1 form if GET request
    return render_template('dia_step1.html')


# Step 2 route: Collect detailed health-related numeric inputs
@dia_predict_bp.route('/dia_step2', methods=['GET', 'POST'])
def dia_step2():
    if request.method == 'POST':
        # Store lab values and health metrics in session after converting to float
        session['urea'] = float(request.form.get('urea'))
        session['creatinine'] = float(request.form.get('creatinine'))
        session['hba1c'] = float(request.form.get('hba1c'))

        session['triglycerides'] = float(request.form.get('triglycerides'))
        
        session['total_cholesterol'] = float(request.form.get('total_cholesterol'))
        session['hd_cholesterol'] = float(request.form.get('hd_cholesterol'))
        session['ld_cholesterol'] = float(request.form.get('ld_cholesterol'))
        session['vld_cholesterol'] = float(request.form.get('vld_cholesterol'))

        session['bmi'] = float(request.form.get('bmi'))

        # After saving step 2 data, redirect to prediction route
        return redirect(url_for('dia_predict_bp.dia_predict'))
    
    # Render step 2 form if GET request
    return render_template('dia_step2.html')


# Prediction route: Use saved session data to make diabetes prediction and show results
@dia_predict_bp.route('/dia_predict', methods=['GET'])
def dia_predict():
    # Map gender string to numeric value expected by model
    gender = 0 if session['gender'] == 'Male' else 1
    
    # Retrieve other parameters from session
    age = session['age']
    bmi = session['bmi']

    urea = session['urea']
    creatinine = session['creatinine']
    hba1c = session['hba1c']

    triglycerides = session['triglycerides']

    total_cholesterol = session['total_cholesterol']
    hd_cholesterol = session['hd_cholesterol']
    ld_cholesterol = session['ld_cholesterol']
    vld_cholesterol = session['vld_cholesterol']

    # Prepare feature array in correct shape for model prediction
    params = np.array([[gender, age, urea, creatinine, hba1c, triglycerides,
                        total_cholesterol, hd_cholesterol, ld_cholesterol,
                        vld_cholesterol, bmi]])
    
    # Predict diabetes (1 = Diabetic, 0 = Not Diabetic)
    predict = dia_model.predict(params)[0]
    
    # Store prediction result as human-readable string in session
    session['predict'] = 'Diabetic' if predict == 1 else 'Not Diabetic'

    # Render final prediction page
    return render_template('final_predict.html')
