# Standard Libraries
import warnings as warn

# Suppress warnings
warn.filterwarnings('ignore')

# Data Handling & Numerical Operations
import pandas as pd

# Models
import Heart_Disease_Prediction_LOGR as heart_logr
import Heart_Disease_Prediction_DTC as heart_dtc
import Heart_Disease_Prediction_XGB as heart_xgb
import Heart_Disease_Prediction_LGBM as heart_lgbm
import Heart_Disease_Prediction_CAT as heart_cat
import Heart_Disease_Prediction_RFC as heart_rfc
import Heart_Disease_Prediction_GBC as heart_gbc
import Heart_Disease_Prediction_KNN as heart_knn
import Heart_Disease_Prediction_ADB as heart_adb
import Heart_Disease_Prediction_BAG as heart_bag

def revise_dataset():
    data = pd.read_csv('heart.csv')

    data = data.drop(['ChestPainType', 'MaxHR', 'ExerciseAngina', 'Oldpeak'], axis = 1)

    data['Sex'].replace({'F' : 0, 'M' : 1}, inplace = True)
    data['RestingECG'].replace({'Normal' : 0, 'LVH' : 1, 'ST' : -1}, inplace = True)
    data['ST_Slope'].replace({'Flat' : 0, 'Up' : 1, 'Down' : -1}, inplace = True)

    data = data.drop_duplicates()

    data.to_csv('Heart_Revised.csv', index = False)

print('\n================LOGR======================')

heart_logr.create_model()

print('\n=================DTC======================')

heart_dtc.create_model()

print('\n=================XGB======================')

heart_xgb.create_model()

print('\n================LGBM======================')

heart_lgbm.create_model()

print('\n=================CAT======================')

heart_cat.create_model()

print('\n=================RFC======================')

heart_rfc.create_model()


print('\n=================GBC======================')

heart_gbc.create_model()

print('\n=================KNN======================')

heart_knn.create_model()

print('\n=================ADB======================')

heart_adb.create_model()

print('\n=================BAG======================')

heart_bag.create_model()

