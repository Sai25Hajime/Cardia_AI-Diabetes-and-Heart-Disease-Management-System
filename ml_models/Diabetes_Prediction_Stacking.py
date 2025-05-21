import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from catboost import CatBoostClassifier
from xgboost import XGBClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, StackingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score , f1_score, confusion_matrix, classification_report # import metrics

import pickle

# loading the diabetes dataset to a pandas DataFrame
diabetes_dataset = pd.read_csv('Dataset of Diabetes  (Autosaved).csv')

X = diabetes_dataset.drop(columns = 'CLASS', axis=1)
Y = diabetes_dataset['CLASS']

X_train, X_test, Y_train, Y_test = train_test_split(X,Y, test_size = 0.2, random_state=2)

rf = RandomForestClassifier()
xgb = XGBClassifier()  # Initialize XGBClassifier
gbc = GradientBoostingClassifier()  # Initialize GradientBoostingClassifier
catboost = CatBoostClassifier()  # Initialize CatBoostClassifier

stacking_clf = StackingClassifier(
    estimators=[
        ('xgb', xgb),
        ('gbc', gbc),
        ('rf', rf),
        ('cat', catboost)
    ],
    final_estimator=LogisticRegression()
)

# Assuming you have y_train, y_test defined
# Train
stacking_clf.fit(X_train, Y_train) # Replace y_train with Y_train

# Predict
y_pred_stack = stacking_clf.predict(X_test)

# Evaluate
stacking_acc = accuracy_score(Y_test, y_pred_stack) # Replace y_test with Y_test

print("=== Stacking Classifier (XGB + GBC + RF + CAT + LogisticRegression) ===")
print(f"Train Accuracy: {accuracy_score(Y_train, stacking_clf.predict(X_train)):.4f}") # Replace y_train with Y_train
print(f"Test Accuracy: {stacking_acc:.4f}")
print(confusion_matrix(Y_test, y_pred_stack)) # Replace y_test with Y_test
print(classification_report(Y_test, y_pred_stack)) # Replace y_test with Y_test

filename = 'diabetes_model1.sav'
pickle.dump(stacking_clf, open(filename, 'wb'))

# loading the saved model
loaded_model = pickle.load(open('diabetes_model1.sav', 'rb'))
