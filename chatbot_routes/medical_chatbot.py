from flask import Blueprint, render_template, session, redirect, url_for, request, jsonify

chatbot_bp = Blueprint('chatbot_bp', __name__)

# -----------------------------------------
# Mapping of diseases to their symptoms
# -----------------------------------------
disease_symptom_map = {
    'Common Cold': ['cough', 'sore throat', 'runny nose', 'sneezing', 'mild fever'],
    'Flu': ['fever', 'chills', 'muscle aches', 'fatigue', 'cough'],
    'Migraine': ['headache', 'nausea', 'sensitivity to light', 'sensitivity to sound'],
    'Allergy': ['sneezing', 'itchy eyes', 'runny nose', 'rash'],
    'Stomach Infection': ['nausea', 'vomiting', 'diarrhea', 'stomach pain', 'fever'],
    'COVID-19': ['fever', 'dry cough', 'tiredness', 'loss of taste', 'loss of smell'],
    'Sinusitis': ['facial pain', 'nasal congestion', 'headache', 'runny nose', 'fever'],
    'Bronchitis': ['cough', 'chest discomfort', 'fatigue', 'shortness of breath', 'slight fever'],
    'Pneumonia': ['cough', 'fever', 'chills', 'shortness of breath', 'chest pain'],
    'Chickenpox': ['fever', 'rash', 'itching', 'fatigue', 'loss of appetite'],
    'Dengue': ['high fever', 'severe headache', 'pain behind eyes', 'joint pain', 'rash', 'nausea'],
    'Malaria': ['fever', 'chills', 'sweating', 'headache', 'nausea', 'vomiting'],
    'Typhoid': ['prolonged fever', 'abdominal pain', 'headache', 'loss of appetite', 'diarrhea'],
    'Appendicitis': ['abdominal pain', 'loss of appetite', 'nausea', 'vomiting', 'fever'],
    'Asthma': ['shortness of breath', 'chest tightness', 'wheezing', 'cough'],
    'Gastritis': ['stomach pain', 'nausea', 'vomiting', 'bloating', 'loss of appetite'],
    'Urinary Tract Infection': ['burning urination', 'frequent urination', 'cloudy urine', 'pelvic pain'],
    'Hypertension': ['headache', 'dizziness', 'nosebleed', 'blurred vision'],
    'Diabetes': ['increased thirst', 'frequent urination', 'fatigue', 'blurred vision', 'slow healing wounds'],
    'Hypothyroidism': ['fatigue', 'weight gain', 'cold intolerance', 'dry skin', 'constipation'],
    'Hyperthyroidism': ['weight loss', 'rapid heartbeat', 'nervousness', 'sweating', 'tremor'],
    'Measles': ['fever', 'cough', 'runny nose', 'rash', 'red eyes'],
    'Mumps': ['swollen glands', 'fever', 'headache', 'muscle aches', 'fatigue'],
    'Tonsillitis': ['sore throat', 'difficulty swallowing', 'fever', 'swollen tonsils', 'ear pain'],
    'Otitis Media': ['ear pain', 'fever', 'trouble hearing', 'irritability'],
    'Conjunctivitis': ['red eyes', 'itchy eyes', 'watery eyes', 'discharge'],
    'Gastroenteritis': ['diarrhea', 'vomiting', 'stomach pain', 'fever', 'nausea'],
    'Anemia': ['fatigue', 'pale skin', 'shortness of breath', 'dizziness', 'cold hands and feet'],
    'Depression': ['persistent sadness', 'loss of interest', 'fatigue', 'changes in appetite', 'sleep disturbances'],
    'Anxiety': ['nervousness', 'restlessness', 'rapid heartbeat', 'sweating', 'trouble concentrating'],
}

# -----------------------------------------
# Mapping of symptoms to home remedies
# -----------------------------------------
remedy_map = {
    'cough': 'Drink warm fluids like honey-lemon tea. Use a humidifier.',
    'sore throat': 'Gargle with warm salt water. Drink warm liquids.',
    'runny nose': 'Use steam inhalation. Stay hydrated.',
    'sneezing': 'Keep your environment dust-free. Use a saline nasal spray.',
    'mild fever': 'Rest and drink plenty of fluids.',
    'fever': 'Stay hydrated, rest, and use a cool compress.',
    'chills': 'Keep warm and drink warm fluids.',
    'muscle aches': 'Apply a warm compress and rest.',
    'fatigue': 'Get plenty of rest and eat nutritious food.',
    'headache': 'Rest in a quiet, dark room. Apply a cold pack to your forehead.',
    'nausea': 'Sip clear fluids and eat light, bland foods.',
    'sensitivity to light': 'Rest in a dark room.',
    'sensitivity to sound': 'Avoid loud noises and rest.',
    'itchy eyes': 'Use a cold compress and avoid rubbing your eyes.',
    'rash': 'Apply calamine lotion and keep the area clean.',
    'vomiting': 'Sip water or oral rehydration solutions.',
    'diarrhea': 'Drink oral rehydration solutions and avoid dairy.',
    'stomach pain': 'Use a warm compress and eat light foods.',
    'dry cough': 'Drink warm fluids and use honey if not allergic.',
    'tiredness': 'Rest and avoid strenuous activity.',
    'loss of taste': 'Try strong-flavored foods and stay hydrated.',
    'loss of smell': 'Practice smell training with familiar scents.',
    'facial pain': 'Apply a warm compress to the face and rest.',
    'nasal congestion': 'Use steam inhalation and saline nasal drops.',
    'chest discomfort': 'Rest and use a warm compress.',
    'shortness of breath': 'Sit upright and breathe slowly. Seek medical help if severe.',
    'slight fever': 'Rest and drink fluids.',
    'chest pain': 'Rest and avoid exertion. Seek medical help if severe.',
    'itching': 'Apply calamine lotion and keep skin cool.',
    'loss of appetite': 'Eat small, frequent meals and stay hydrated.',
    'high fever': 'Use a cool compress and stay hydrated.',
    'severe headache': 'Rest in a quiet, dark room.',
    'pain behind eyes': 'Apply a cold compress and rest.',
    'joint pain': 'Apply a warm compress and rest.',
    'sweating': 'Stay hydrated and wear light clothing.',
    'prolonged fever': 'Rest and monitor temperature regularly.',
    'abdominal pain': 'Use a warm compress and eat light foods.',
    'bloating': 'Avoid carbonated drinks and eat slowly.',
    'burning urination': 'Drink plenty of water and avoid irritants.',
    'frequent urination': 'Limit caffeine and drink water.',
    'cloudy urine': 'Stay hydrated.',
    'pelvic pain': 'Use a warm compress and rest.',
    'dizziness': 'Sit or lie down and drink water.',
    'nosebleed': 'Pinch your nose and lean forward.',
    'blurred vision': 'Rest your eyes and avoid screens.',
    'weight gain': 'Eat a balanced diet and exercise regularly.',
    'cold intolerance': 'Dress warmly and stay active.',
    'dry skin': 'Use moisturizer and avoid hot showers.',
    'constipation': 'Eat fiber-rich foods and drink water.',
    'weight loss': 'Eat frequent, nutritious meals.',
    'rapid heartbeat': 'Practice deep breathing and relaxation.',
    'nervousness': 'Practice relaxation techniques.',
    'tremor': 'Rest and avoid caffeine.',
    'swollen glands': 'Apply a warm compress and rest.',
    'difficulty swallowing': 'Eat soft foods and drink warm liquids.',
    'swollen tonsils': 'Gargle with salt water and rest.',
    'ear pain': 'Apply a warm compress to the ear.',
    'trouble hearing': 'Avoid loud noises and rest.',
    'irritability': 'Practice relaxation and get enough sleep.',
    'red eyes': 'Use lubricating eye drops and avoid irritants.',
    'watery eyes': 'Use a cold compress.',
    'discharge': 'Keep the area clean.',
    'pale skin': 'Eat iron-rich foods.',
    'cold hands and feet': 'Keep warm and massage gently.',
    'persistent sadness': 'Talk to someone you trust and stay active.',
    'loss of interest': 'Engage in enjoyable activities.',
    'changes in appetite': 'Eat small, regular meals.',
    'sleep disturbances': 'Maintain a regular sleep schedule.',
    'restlessness': 'Practice relaxation techniques.',
    'trouble concentrating': 'Take breaks and rest your mind.',
}

# -----------------------------------------
# Utility: Match user symptoms to diseases
# -----------------------------------------
def get_possible_diseases(user_symptoms):
    matches = {
        disease: len(set(user_symptoms) & set(symptoms))
        for disease, symptoms in disease_symptom_map.items()
        if len(set(user_symptoms) & set(symptoms)) > 0
    }
    return [disease for disease, _ in sorted(matches.items(), key=lambda x: x[1], reverse=True)]

# -----------------------------------------
# Utility: Get remedies for entered symptoms
# -----------------------------------------
def get_remedies(user_symptoms):
    return {symptom: remedy_map[symptom] for symptom in user_symptoms if symptom in remedy_map}

# -----------------------------------------
# Route: Process symptoms and respond with possible diseases and remedies
# -----------------------------------------
@chatbot_bp.route('/process_symptoms', methods=['POST'])
def process_symptoms():
    data = request.get_json(force=True)
    symptom_input = data.get('symptoms', '')
    symptoms = [s.strip().lower() for s in symptom_input.split(',') if s.strip()]

    if not symptoms:
        return jsonify({
            'disease_detected': 'No symptoms entered. Please try again.',
            'remedy_provided': ''
        })

    # Get matched diseases
    possible_diseases = get_possible_diseases(symptoms)
    if not possible_diseases:
        return jsonify({
            'disease_detected': 'No match available',
            'remedy_provided': 'Unavailable'
        })

    # Get remedies
    remedies = get_remedies(symptoms)
    if not remedies:
        return jsonify({
            'disease_detected': 'Unavailable',
            'remedy_provided': 'No remedy found'
        })

    # Format outputs
    disease_list = '\n'.join(possible_diseases)
    remedy_list = '\n\n'.join([f"{remedy}" for remedy in remedies.values()])

    return jsonify({
        'disease_detected': disease_list,
        'remedy_provided': remedy_list
    })
