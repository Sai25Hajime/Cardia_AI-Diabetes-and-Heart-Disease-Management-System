from flask import Blueprint, request, session, render_template, redirect, url_for

import numpy as np
from math import pow

from extensions import dia_model

dia_predict_bp = Blueprint('dia_predict_bp', __name__, template_folder = 'templates')

@dia_predict_bp.route('/dia_step1', methods=['GET', 'POST'])
def dia_step1():
    session['disease'] = 'Diabetes'
    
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

        return redirect(url_for('dia_predict_bp.dia_step2'))
    
    return render_template('dia_step1.html')


@dia_predict_bp.route('/dia_step2', methods=['GET', 'POST'])
def dia_step2():
    if request.method == 'POST':

        session['urea'] = float(request.form.get('urea'))
        session['creatinine'] = float(request.form.get('creatinine'))
        session['hba1c'] = float(request.form.get('hba1c'))

        session['triglycerides'] = float(request.form.get('triglycerides'))
        
        session['total_cholesterol'] = float(request.form.get('total_cholesterol'))
        session['hd_cholesterol'] = float(request.form.get('hd_cholesterol'))
        session['ld_cholesterol'] = float(request.form.get('ld_cholesterol'))
        session['vld_cholesterol'] = float(request.form.get('vld_cholesterol'))

        session['bmi'] = float(request.form.get('bmi'))

        return redirect(url_for('dia_predict_bp.dia_predict'))
    
    return render_template('dia_step2.html')


@dia_predict_bp.route('/dia_predict', methods=['GET'])
def dia_predict():
    gender = 0 if session['gender'] == 'Male' else 1
    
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

    params = np.array([[gender, age, urea, creatinine, hba1c, triglycerides, \
                        total_cholesterol, hd_cholesterol, ld_cholesterol, \
                        vld_cholesterol, bmi]])
    
    predict = dia_model.predict(params)[0]
    
    session['predict'] = 'Diabetic' if predict == 1 else 'Not Diabetic'

    return render_template('final_predict.html')
