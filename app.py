from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
import pandas as pd
import pickle
import os
import numpy as np
import google.generativeai as genai
from dotenv import load_dotenv
from chatbot import init_chatbot
from functools import wraps

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Change this to a random secret key

# Initialize the chatbot
init_chatbot(app)

# Load the trained model
model_path = 'models/student_performance_model.pkl'
if os.path.exists(model_path):
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
else:
    print(f"Warning: Model file {model_path} not found. App will not make predictions until model is available.")
    model = None

# Define feature encoding mappings
feature_encodings = {
    'Gender': {'Male': 0, 'Female': 1, 'Other': 2},
    'Preferred_Learning_Style': {'Visual': 0, 'Auditory': 1, 'Reading/Writing': 2, 'Kinesthetic': 3},
    'Participation_in_Discussions': {'No': 0, 'Yes': 1},
    'Use_of_Educational_Tech': {'No': 0, 'Yes': 1},
    'Self_Reported_Stress_Level': {'Low': 0, 'Medium': 1, 'High': 2},
    'Final_Grade': {'A': 0, 'B': 1, 'C': 2, 'D': 3}
}

# Sample users (In a real application, you would use a database)
users = {
    'admin': {
        'password': 'admin123',
        'role': 'admin',
        'email': 'admin@example.com'
    },
    'teacher': {
        'password': 'teacher123',
        'role': 'teacher',
        'email': 'teacher@example.com'
    },
    'student': {
        'password': 'student123',
        'role': 'student',
        'email': 'student@example.com'
    }
}

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
@login_required
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if username in users and users[username]['password'] == password:
            session['user'] = username
            session['role'] = users[username]['role']
            
            return jsonify({
                'success': True,
                'redirect': url_for('index')
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Invalid username or password'
            })
    
    # If user is already logged in, redirect to dashboard
    if 'user' in session:
        return redirect(url_for('index'))
        
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    session.pop('role', None)
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        email = request.form.get('email')
        
        if username in users:
            return jsonify({
                'success': False,
                'message': 'Username already exists'
            })
        
        # In a real application, you would hash the password and store in a database
        users[username] = {
            'password': password,
            'role': 'student',  # Default role for new users
            'email': email
        }
        
        session['user'] = username
        session['role'] = 'student'
        
        return jsonify({
            'success': True,
            'redirect': url_for('index')
        })
        
    return render_template('register.html')

@app.route('/predict', methods=['POST'])
@login_required
def predict():
    if model is None:
        return jsonify({
            'error': 'Model not loaded. Please ensure student_performance_model.pkl is available.'
        }), 500
    
    try:
        # Get form data
        data = {
            'Age': float(request.form.get('age')),
            'Gender': request.form.get('gender'),
            'Study_Hours_per_Week': float(request.form.get('study_hours')),
            'Preferred_Learning_Style': request.form.get('learning_style'),
            'Online_Courses_Completed': int(request.form.get('online_courses')),
            'Participation_in_Discussions': request.form.get('participation'),
            'Assignment_Completion_Rate': float(request.form.get('assignment_rate')),
            'Exam_Score': float(request.form.get('exam_score')),
            'Attendance_Rate': float(request.form.get('attendance_rate')),
            'Use_of_Educational_Tech': request.form.get('educational_tech'),
            'Self_Reported_Stress_Level': request.form.get('stress_level'),
            'Time_Spent_on_Social_Media': float(request.form.get('social_media_hours')),
            'Sleep_Hours_per_Night': float(request.form.get('sleep_hours'))
        }
        
        # Create a DataFrame from the input data
        input_df = pd.DataFrame([data])
        
        # Encode categorical features
        for feature, encoding in feature_encodings.items():
            if feature in input_df.columns and feature != 'Final_Grade':
                input_df[feature] = input_df[feature].map(encoding)
        
        # Make prediction
        prediction = model.predict(input_df)[0]
        
        # Handle different prediction types
        if isinstance(prediction, (int, np.integer)):
            # If prediction is an integer, convert it to letter grade
            grade_mapping = {v: k for k, v in feature_encodings['Final_Grade'].items()}
            prediction = grade_mapping.get(prediction, str(prediction))
        elif hasattr(prediction, 'dtype'):
            # For numpy types with dtype attribute
            if np.issubdtype(prediction.dtype, np.integer):
                grade_mapping = {v: k for k, v in feature_encodings['Final_Grade'].items()}
                prediction = grade_mapping.get(prediction, str(prediction))
        
        # Ensure prediction is a string for the response
        prediction = str(prediction)
        
        # Define recommendation based on prediction
        recommendations = {
            'A': "Excellent performance! The student is doing very well.",
            'B': "Good performance. Consider suggesting some extra study materials for improvement.",
            'C': "Average performance. The student may benefit from additional tutoring or study groups.",
            'D': "Below average performance. The student needs immediate academic support and intervention."
        }
        
        recommendation = recommendations.get(prediction, "Unable to provide specific recommendation for this prediction.")
        
        # Identify factors influencing performance
        factors = []
        
        if float(data['Study_Hours_per_Week']) < 10:
            factors.append("Increase study hours beyond 10 hours per week")
        
        if float(data['Assignment_Completion_Rate']) < 85:
            factors.append("Improve assignment completion rate")
            
        if float(data['Attendance_Rate']) < 90:
            factors.append("Improve attendance")
            
        if data['Self_Reported_Stress_Level'] == 'High':
            factors.append("Consider stress management techniques")
            
        if float(data['Sleep_Hours_per_Night']) < 7:
            factors.append("Improve sleep schedule (aim for 7-8 hours)")
        
        if float(data['Time_Spent_on_Social_Media']) > 14:
            factors.append("Reduce time spent on social media")
            
        result = {
            'prediction': prediction,
            'recommendation': recommendation,
            'factors': factors
        }
        
        return jsonify(result)
        
    except Exception as e:
        import traceback
        traceback.print_exc()  # Print detailed error
        return jsonify({'error': str(e)}), 400

if __name__ == '__main__':
    app.run(debug=True)