# Import OS module for file path operations
import os

# Import pickle for loading serialized machine learning models
import pickle

# Import ML models from various libraries
from catboost import CatBoostClassifier
from xgboost import XGBClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.ensemble import StackingClassifier

# Import SQLAlchemy for database interactions
from flask_sqlalchemy import SQLAlchemy

# Initialize SQLAlchemy instance
db = SQLAlchemy()

# Get current working directory (project root)
root_path = os.getcwd()

# Define paths for ML models and maps directories
ml_models_path = os.path.join(root_path, 'ml_models')
map_path = os.path.join(root_path, 'maps')

# Load pre-trained diabetes prediction model from file
dia_model = pickle.load(open(os.path.join(ml_models_path, 'diabetes_model1.sav'), 'rb'))

# Load pre-trained heart disease prediction model from file
heart_model = pickle.load(open(os.path.join(ml_models_path, 'heart_disease_model1.sav'), 'rb'))
