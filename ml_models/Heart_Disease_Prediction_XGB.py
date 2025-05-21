# Standard Libraries
import os
import warnings as warn

#Suppress warnings
warn.filterwarnings('ignore')

# Data Handling & Numerical Operations
import pandas as pd
import numpy as np

# Serialization
import pickle

# Model Selection & Splitting
from sklearn.model_selection import train_test_split as tts
from sklearn.model_selection import StratifiedKFold as skfold
from sklearn.model_selection import KFold as kfold

from sklearn.metrics import accuracy_score as acc
from sklearn.metrics import precision_score as pre
from sklearn.metrics import recall_score as rec
from sklearn.metrics import f1_score as f1

from sklearn.metrics import balanced_accuracy_score as bal_acc
from sklearn.metrics import classification_report as report
from sklearn.metrics import roc_auc_score as roc
from sklearn.metrics import precision_recall_curve as pre_rec, auc

from sklearn.metrics import confusion_matrix as con_mat
from sklearn.metrics import ConfusionMatrixDisplay as disp

#Machine Learning Model
from xgboost import XGBClassifier as xgb
from catboost import CatBoostClassifier as cat
from sklearn.ensemble import RandomForestClassifier as rfc
from sklearn.linear_model import LogisticRegression as logr

# Hyperparameter Tuning
from sklearn.model_selection import RandomizedSearchCV as rand_search
from sklearn.model_selection import GridSearchCV as grid_search
import optuna

def create_model():
    data = pd.read_csv('Heart_Revised.csv')

    X = data.drop(['HeartDisease'], axis = 1)
    y = data['HeartDisease']

    X_train, X_test, y_train, y_test = tts(X, y, test_size = 0.3, stratify = y)

    estimator = rfc(n_estimators = 66, max_depth = 6)
    
    model = xgb(estimator = estimator, eval_metric="logloss", verbose = True)
    model.fit(X_train, y_train)

    print('Test Data => ', end = '\n\n')
    predict = model.predict(X_test)
    print('\nClassification Report => \n', report(y_test, predict))

    predict = model.predict_proba(X_test)[:, 1]
    precision, recall, thresholds = pre_rec(y_test, predict)
    auc_score = auc(recall, precision)
    print('PR AUC Score =>', auc_score)
    

    print('\n\nTrain Data => ', end = '\n\n')
    predict = model.predict(X_train)
    print('\nClassification Report => \n', report(y_train, predict))

    predict = model.predict_proba(X_train)[:, 1]
    precision, recall, thresholds = pre_rec(y_train, predict)
    auc_score = auc(recall, precision)
    print('PR AUC Score =>', auc_score)
        

    pickle.dump(model, open('Heart_Disease_Model_XGB.pkl', 'wb'))

def objective(trial):
    data = pd.read_csv('Heart_Revised.csv')

    X = data.drop(['HeartDisease'], axis = 1)
    y = data['HeartDisease']

    X_train, X_test, y_train, y_test = tts(X, y, test_size = 0.3, stratify = y)

    log = logr(C = 22.73119282905602, max_iter = 177)
    ctb = cat(learning_rate = 0.1, iterations = 23, max_depth = 11, logging_level = 'Silent')
    rf = rfc(n_estimators = 66, max_depth = 6)
    
    # Suggest values for hyperparameters
    estimator = trial.suggest_categorical('estimator', ['default', 'log', 'ctb', 'rf'])
    
    # Train the model
    if estimator == 'log':
        model = xgb(estimator = log, eval_metric="logloss", verbose = True)
        model.fit(X_train, y_train)

    elif estimator == 'ctb':
        model = xgb(estimator = ctb, eval_metric="logloss", verbose = True)
        model.fit(X_train, y_train)

    elif estimator == 'rf':
        model = xgb(estimator = rf, eval_metric="logloss", verbose = True)
        model.fit(X_train, y_train)

    else:
        model = xgb(eval_metric="logloss", verbose = True)
        model.fit(X_train, y_train)

    # Evaluate performance
    y_pred = model.predict(X_test)

    recall = rec(y_test, y_pred)
    precision = pre(y_test, y_pred)
    f1_score = f1(y_test, y_pred)
    
    return 0.7*recall + 0.3*f1_score  # Optimize for F1-score

def hyper():    
    study = optuna.create_study(direction="maximize")  # We want to maximize F1-score
    study.optimize(objective, n_trials=50)  # Run 50 trials

    # Step 4: Print best hyperparameters
    print("Best Hyperparameters:", study.best_params)
    print("Best F1 Score:", study.best_value)
