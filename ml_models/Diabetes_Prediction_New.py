# Standard Libraries
import warnings as warn

# Suppress warnings
warn.filterwarnings('ignore')

# Data Handling & Numerical Operations
import pandas as pd

# Models
import Diabetes_Prediction_LOGR as dia_logr
import Diabetes_Prediction_DTC as dia_dtc
import Diabetes_Prediction_XGB as dia_xgb
import Diabetes_Prediction_LGBM as dia_lgbm
import Diabetes_Prediction_CAT as dia_cat
import Diabetes_Prediction_RFC as dia_rfc
import Diabetes_Prediction_GBC as dia_gbc
import Diabetes_Prediction_KNN as dia_knn
import Diabetes_Prediction_ADB as dia_adb
import Diabetes_Prediction_BAG as dia_bag

def revise_dataset():
    data = pd.read_csv('Diabetes.csv')

    data = data.loc[~(data['gender'] == 'Other')]
    data = data.loc[data['smoking_history'].isin(['never', 'former', 'not current', 'current'])]

    data['gender'].replace({'Female' : 0, 'Male' : 1}, inplace = True)
    data['smoking_history'].replace({'never' : 0, 'former' : 1, 'not current' : 2, 'current' : 3}, inplace = True)

    data.rename(columns = {'HbA1c_level' : 'HbA1c'}, inplace = True)
    data = data.drop_duplicates()

    data.to_csv('Diabetes_Revised.csv', index = False)

print('\n================LOGR======================')

dia_logr.create_model()
dia_logr.test()
dia_logr.test_data()

print('\n=================DTC======================')

dia_dtc.create_model()
dia_dtc.test()
dia_dtc.test_data()

print('\n=================XGB======================')

dia_xgb.create_model()
dia_xgb.test()
dia_xgb.test_data()

print('\n================LGBM======================')

dia_lgbm.create_model()
dia_lgbm.test()
dia_lgbm.test_data()

print('\n=================CAT======================')

dia_cat.create_model()
dia_cat.test()
dia_cat.test_data()

print('\n=================RFC======================')

dia_rfc.create_model()
dia_rfc.test()
dia_rfc.test_data()


print('\n=================GBC======================')

dia_gbc.create_model()
dia_gbc.test()
dia_gbc.test_data()

print('\n=================KNN======================')

dia_knn.create_model()
dia_knn.test()
dia_knn.test_data()

print('\n=================ADB======================')

dia_adb.create_model()
dia_adb.test()
dia_adb.test_data()

print('\n=================BAG======================')

dia_bag.create_model()
dia_bag.test()
dia_bag.test_data()
