import os

import pickle
from catboost import CatBoostClassifier
from xgboost import XGBClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.ensemble import StackingClassifier

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

root_path = os.getcwd()

ml_models_path = os.path.join(root_path, 'ml_models')
map_path = os.path.join(root_path, 'maps')

dia_model = pickle.load(open(os.path.join(ml_models_path, 'diabetes_model1.sav'), 'rb'))
heart_model = pickle.load(open(os.path.join(ml_models_path, 'heart_disease_model1.sav'), 'rb'))
