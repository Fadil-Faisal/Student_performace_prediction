# Student Performance Prediction System
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from sklearn.impute import SimpleImputer
import warnings
warnings.filterwarnings('ignore')

# Let's assume the dataset is saved as 'student_data.csv'
# If you have a different filename, please update it
try:
    # Attempt to load data
    df = pd.read_csv('student_performance_large_dataset.csv')
    print("Data loaded successfully!")
except FileNotFoundError:
    # Create sample data if file doesn't exist
    print("Sample data created for demonstration purposes.")
    np.random.seed(42)
    
    # Create a sample dataset based on provided features
    n_samples = 200
    
    # Generate data
    student_id = [f"S{i:03d}" for i in range(1, n_samples+1)]
    age = np.random.randint(18, 26, n_samples)
    gender = np.random.choice(['Male', 'Female', 'Other'], n_samples, p=[0.48, 0.48, 0.04])
    study_hours = np.random.normal(15, 5, n_samples).round(1)
    learning_styles = np.random.choice(['Kinesthetic', 'Reading/Writing', 'Auditory', 'Visual'], n_samples)
    online_courses = np.random.randint(0, 8, n_samples)
    participation = np.random.choice(['Yes', 'No'], n_samples, p=[0.7, 0.3])
    
    # Create some correlation between study habits and outcomes
    base_completion = np.random.normal(80, 15, n_samples)
    # Students who study more have better completion rates
    assignment_completion = (base_completion + study_hours/2).clip(0, 100).round(1)
    
    # Exam scores correlated with study hours and assignment completion
    base_exam = np.random.normal(70, 15, n_samples)
    exam_score = (base_exam + study_hours/3 + assignment_completion/10).clip(0, 100).round(1)
    
    # Attendance correlated with overall engagement
    attendance = (np.random.normal(85, 10, n_samples) + study_hours/4).clip(0, 100).round(1)
    
    # Technology use
    tech_use = np.random.choice(['Yes', 'No'], n_samples, p=[0.8, 0.2])
    
    # Stress levels - higher stress with lower sleep and higher social media
    stress_level = np.random.choice(['High', 'Medium', 'Low'], n_samples, p=[0.3, 0.4, 0.3])
    
    # Social media usage - students with higher social media tend to have lower grades
    social_media = np.random.normal(15, 8, n_samples).round(1).clip(0, 50)
    
    # Sleep hours - correlated with stress
    sleep_base = np.random.normal(7, 1.5, n_samples)
    sleep_hours = sleep_base.clip(4, 10).round(1)
    
    # Final Grades (target) - determined by various factors
    # Convert exam scores to grade thresholds
    grade_conditions = [
        (exam_score >= 90) & (assignment_completion >= 85) & (attendance >= 80),
        (exam_score >= 80) & (assignment_completion >= 75) & (attendance >= 70),
        (exam_score >= 70) & (assignment_completion >= 65) & (attendance >= 60),
        (exam_score >= 60) & (assignment_completion >= 55) & (attendance >= 50)
    ]
    grade_values = ['A', 'B', 'C', 'D']
    final_grade = np.select(grade_conditions, grade_values, default='D')
    
    # Create the dataframe
    df = pd.DataFrame({
        'Student_ID': student_id,
        'Age': age,
        'Gender': gender,
        'Study_Hours_per_Week': study_hours,
        'Preferred_Learning_Style': learning_styles,
        'Online_Courses_Completed': online_courses,
        'Participation_in_Discussions': participation,
        'Assignment_Completion_Rate': assignment_completion,
        'Exam_Score': exam_score,
        'Attendance_Rate': attendance,
        'Use_of_Educational_Tech': tech_use,
        'Self_Reported_Stress_Level': stress_level,
        'Time_Spent_on_Social_Media': social_media,
        'Sleep_Hours_per_Night': sleep_hours,
        'Final_Grade': final_grade
    })

# Step 1: Exploratory Data Analysis
print("\n=== Dataset Overview ===")
print(f"Shape: {df.shape}")
print("\nData Sample:")
print(df.head())

print("\nFeature Information:")
print(df.info())

print("\nDescriptive Statistics:")
print(df.describe())

print("\nTarget Distribution:")
print(df['Final_Grade'].value_counts(normalize=True) * 100)

# Check for missing values
print("\nMissing Values:")
missing_values = df.isnull().sum()
print(missing_values[missing_values > 0] if missing_values.sum() > 0 else "No missing values found")

# Exploratory analysis to understand feature relationships
print("\n=== Exploring Feature Relationships ===")

# Let's analyze the correlation between numerical features
numeric_features = df.select_dtypes(include=['int64', 'float64']).columns.tolist()
if 'Student_ID' in numeric_features:
    numeric_features.remove('Student_ID')

# Create correlation matrix
correlation_matrix = df[numeric_features].corr()

# Visualize feature importances after model is built
print("\nPreparing for model development...")

# Step 2: Data Preprocessing
# Separate features and target
X = df.drop(['Final_Grade', 'Student_ID'], axis=1)
y = df['Final_Grade']

# Split the data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

# Define categorical and numerical features
categorical_features = ['Gender', 'Preferred_Learning_Style', 'Participation_in_Discussions', 
                        'Use_of_Educational_Tech', 'Self_Reported_Stress_Level']
numerical_features = [col for col in X.columns if col not in categorical_features]

# Create preprocessing pipelines
numeric_transformer = Pipeline(steps=[
    ('imputer', SimpleImputer(strategy='median')),
    ('scaler', StandardScaler())
])

categorical_transformer = Pipeline(steps=[
    ('imputer', SimpleImputer(strategy='most_frequent')),
    ('onehot', OneHotEncoder(handle_unknown='ignore'))
])

# Combine preprocessing steps
preprocessor = ColumnTransformer(
    transformers=[
        ('num', numeric_transformer, numerical_features),
        ('cat', categorical_transformer, categorical_features)
    ])

# Step 3: Build and evaluate models
# Function to evaluate models
def evaluate_model(model, X_train, X_test, y_train, y_test, name):
    # Train the model
    model.fit(X_train, y_train)
    
    # Make predictions
    y_pred = model.predict(X_test)
    
    # Evaluate the model
    accuracy = accuracy_score(y_test, y_pred)
    print(f"\n--- {name} Model Evaluation ---")
    print(f"Accuracy: {accuracy:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))
    
    # Confusion Matrix
    cm = confusion_matrix(y_test, y_pred)
    
    return model, accuracy, y_pred

# Create pipelines for different models
rf_pipeline = Pipeline(steps=[
    ('preprocessor', preprocessor),
    ('classifier', RandomForestClassifier(random_state=42))
])

gb_pipeline = Pipeline(steps=[
    ('preprocessor', preprocessor),
    ('classifier', GradientBoostingClassifier(random_state=42))
])

svm_pipeline = Pipeline(steps=[
    ('preprocessor', preprocessor),
    ('classifier', SVC(random_state=42))
])

# Train and evaluate models
models = {
    'Random Forest': rf_pipeline,
    'Gradient Boosting': gb_pipeline,
    'Support Vector Machine': svm_pipeline
}

results = {}
for name, model in models.items():
    trained_model, accuracy, predictions = evaluate_model(model, X_train, X_test, y_train, y_test, name)
    results[name] = {
        'model': trained_model,
        'accuracy': accuracy,
        'predictions': predictions
    }

# Find the best performing model
best_model_name = max(results, key=lambda k: results[k]['accuracy'])
best_model = results[best_model_name]['model']
print(f"\n=== Best Performing Model: {best_model_name} with accuracy {results[best_model_name]['accuracy']:.4f} ===")

# Step 4: Hyperparameter tuning for the best model
print("\n=== Hyperparameter Tuning for Best Model ===")
if best_model_name == 'Random Forest':
    param_grid = {
        'classifier__n_estimators': [50, 100, 200],
        'classifier__max_depth': [None, 10, 20, 30],
        'classifier__min_samples_split': [2, 5, 10]
    }
elif best_model_name == 'Gradient Boosting':
    param_grid = {
        'classifier__n_estimators': [50, 100, 200],
        'classifier__learning_rate': [0.01, 0.1, 0.2],
        'classifier__max_depth': [3, 5, 7]
    }
else:  # SVM
    param_grid = {
        'classifier__C': [0.1, 1, 10, 100],
        'classifier__gamma': ['scale', 'auto', 0.1, 0.01],
        'classifier__kernel': ['rbf', 'poly', 'sigmoid']
    }

# Use GridSearchCV to find the best parameters
grid_search = GridSearchCV(best_model, param_grid, cv=5, scoring='accuracy')
grid_search.fit(X_train, y_train)

print(f"Best parameters: {grid_search.best_params_}")
print(f"Best cross-validation score: {grid_search.best_score_:.4f}")

# Evaluate final model
final_model = grid_search.best_estimator_
y_pred = final_model.predict(X_test)
final_accuracy = accuracy_score(y_test, y_pred)

print("\n=== Final Model Evaluation ===")
print(f"Accuracy: {final_accuracy:.4f}")
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

# Step 5: Feature Importance Analysis
print("\n=== Feature Importance Analysis ===")
if hasattr(final_model.named_steps['classifier'], 'feature_importances_'):
    # Get feature names after preprocessing
    feature_names = []
    
    if hasattr(preprocessor, 'transformers_'):
        # Get numeric feature names (these don't change)
        numeric_indices = preprocessor.transformers_[0][2]
        numeric_names = [numerical_features[i] for i in range(len(numerical_features))]
        
        # Get one-hot encoded feature names
        categorical_indices = preprocessor.transformers_[1][2]
        onehot_encoder = preprocessor.transformers_[1][1].named_steps['onehot']
        
        if hasattr(onehot_encoder, 'get_feature_names_out'):
            # For newer scikit-learn versions
            categorical_names = []
            for i, col in enumerate(categorical_features):
                feature_values = onehot_encoder.categories_[i]
                for value in feature_values:
                    categorical_names.append(f"{col}_{value}")
        else:
            # Fallback for older scikit-learn versions
            categorical_names = [f"{col}_encoded" for col in categorical_features]
            
        feature_names = numeric_names + categorical_names
    else:
        feature_names = X.columns.tolist()
    
    # Get feature importances
    importances = final_model.named_steps['classifier'].feature_importances_
    
    # Ensure the lengths match (truncate if necessary)
    min_length = min(len(importances), len(feature_names))
    importances = importances[:min_length]
    feature_names = feature_names[:min_length]
    
    # Create a dataframe for easier visualization
    feature_importance_df = pd.DataFrame({
        'Feature': feature_names,
        'Importance': importances
    }).sort_values(by='Importance', ascending=False)
    
    print("Top 10 Most Important Features:")
    print(feature_importance_df.head(10))
    
    # Plot top 10 features
    plt.figure(figsize=(10, 6))
    sns.barplot(x='Importance', y='Feature', data=feature_importance_df.head(10))
    plt.title('Top 10 Feature Importances')
    plt.tight_layout()
    # plt.show() # Uncomment to show the plot

# Step 6: Identifying Students Who Need Additional Support
print("\n=== Identifying Students Who Need Additional Support ===")

# Define a function to identify at-risk students
def identify_at_risk_students(model, data, threshold='C'):
    # Make predictions
    features = data.drop(['Final_Grade', 'Student_ID'], axis=1)
    predictions = model.predict(features)
    probabilities = None
    
    if hasattr(model, 'predict_proba'):
        # Get probabilities for each class
        probabilities = model.predict_proba(features)
    
    # Map grades to numerical values for easier comparison
    grade_map = {'A': 4, 'B': 3, 'C': 2, 'D': 1}
    threshold_value = grade_map.get(threshold, 2)  # Default to 'C' if threshold is invalid
    
    # Add predictions to the original dataframe
    results_df = data.copy()
    results_df['Predicted_Grade'] = predictions
    
    # Identify at-risk students (those with predicted grades below the threshold)
    numeric_predicted = results_df['Predicted_Grade'].map(grade_map)
    results_df['At_Risk'] = numeric_predicted < threshold_value
    
    # Calculate risk score
    if probabilities is not None:
        # If we have class probabilities, use them to calculate risk score
        # Higher probability for lower grades means higher risk
        risk_score = 0
        for i, grade in enumerate(['D', 'C', 'B', 'A']):
            if grade in model.classes_:
                grade_idx = np.where(model.classes_ == grade)[0][0]
                weight = 4 - grade_map[grade]  # Inverse weight (D=3, C=2, B=1, A=0)
                risk_score += probabilities[:, grade_idx] * weight
            
        results_df['Risk_Score'] = risk_score / 3  # Normalize to 0-1 scale
    else:
        # Simple risk score based on predicted grade
        results_df['Risk_Score'] = (threshold_value - numeric_predicted) / threshold_value
        results_df.loc[results_df['Risk_Score'] < 0, 'Risk_Score'] = 0
    
    return results_df

# Apply the function to our dataset
at_risk_df = identify_at_risk_students(final_model, df, threshold='C')

# Show the top 10 at-risk students
top_at_risk = at_risk_df[at_risk_df['At_Risk']].sort_values(by='Risk_Score', ascending=False).head(10)
print("\nTop 10 Students Requiring Additional Support:")
print(top_at_risk[['Student_ID', 'Predicted_Grade', 'Final_Grade', 'Risk_Score', 
                  'Study_Hours_per_Week', 'Assignment_Completion_Rate', 'Exam_Score']])

# Step 7: Generate personalized recommendations
print("\n=== Personalized Recommendations for At-Risk Students ===")

def generate_recommendations(student_data):
    recommendations = {}
    
    for _, student in student_data.iterrows():
        student_id = student['Student_ID']
        recommendations[student_id] = []
        
        # Study hours recommendations
        if student['Study_Hours_per_Week'] < 15:
            recommendations[student_id].append("Increase study hours to at least 15-20 hours per week")
        
        # Assignment completion recommendations
        if student['Assignment_Completion_Rate'] < 80:
            recommendations[student_id].append("Focus on completing assignments on time")
        
        # Attendance recommendations
        if student['Attendance_Rate'] < 85:
            recommendations[student_id].append("Improve class attendance")
        
        # Participation recommendations
        if student['Participation_in_Discussions'] == 'No':
            recommendations[student_id].append("Engage more actively in class discussions")
        
        # Learning style-based recommendations
        learning_style = student['Preferred_Learning_Style']
        if learning_style == 'Visual':
            recommendations[student_id].append("Utilize more visual study aids like diagrams and charts")
        elif learning_style == 'Auditory':
            recommendations[student_id].append("Consider recording lectures for review")
        elif learning_style == 'Reading/Writing':
            recommendations[student_id].append("Create detailed notes and summaries")
        elif learning_style == 'Kinesthetic':
            recommendations[student_id].append("Try hands-on learning activities")
        
        # Stress and well-being recommendations
        if student['Self_Reported_Stress_Level'] == 'High':
            recommendations[student_id].append("Seek stress management resources")
        
        if student['Sleep_Hours_per_Night'] < 7:
            recommendations[student_id].append("Aim for 7-8 hours of sleep per night")
        
        if student['Time_Spent_on_Social_Media'] > 20:
            recommendations[student_id].append("Reduce social media usage during study periods")
    
    return recommendations

# Generate recommendations for the top at-risk students
top_recommendations = generate_recommendations(top_at_risk)

# Print recommendations for the top 3 at-risk students
for i, (student_id, recs) in enumerate(list(top_recommendations.items())[:3]):
    student_info = top_at_risk[top_at_risk['Student_ID'] == student_id].iloc[0]
    print(f"\nStudent {student_id} (Predicted Grade: {student_info['Predicted_Grade']}, Risk Score: {student_info['Risk_Score']:.2f})")
    print("Personalized recommendations:")
    for j, rec in enumerate(recs):
        print(f"  {j+1}. {rec}")

# Step 8: Save the model
import pickle

# Save the final model
with open('student_performance_model.pkl', 'wb') as file:
    pickle.dump(final_model, file)

print("\n=== Model Saved ===")
print("The trained model has been saved as 'student_performance_model.pkl'")

# Final summary
print("\n=== SUMMARY ===")
print(f"Best model: {best_model_name} (accuracy: {final_accuracy:.4f})")
print(f"Total students analyzed: {len(df)}")
print(f"Students identified as needing additional support: {at_risk_df['At_Risk'].sum()} ({at_risk_df['At_Risk'].mean()*100:.1f}%)")
print("\nThis AI system can help educational institutions identify students who may need additional")
print("support and provide personalized recommendations based on their individual learning patterns.")