from flask import Blueprint, request, jsonify, render_template
import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configure Gemini API
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Create a blueprint for chatbot routes
chatbot_bp = Blueprint('chatbot', __name__)

# Initialize the Gemini model
def get_gemini_model():
    return genai.GenerativeModel('gemini-1.5-pro')

@chatbot_bp.route('/chat', methods=['POST'])
def chat():
    try:
        # Get JSON data from request
        data = request.json
        user_message = data.get('message', '')
        
        # Get student data if available
        student_data = data.get('student_data', {})
        
        # Prepare context for the AI based on student data
        context = generate_context(student_data)
        
        # Combine context and user message
        prompt = f"{context}\n\nStudent message: {user_message}"
        
        # Get response from Gemini
        model = get_gemini_model()
        response = model.generate_content(prompt)
        
        return jsonify({
            'response': response.text
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400

def generate_context(student_data):
    """Generate context for Gemini based on student data"""
    if not student_data:
        return "You are an educational counselor assistant for students. Help them with academic advice, study tips, and general guidance."
    
    # Extract key info from student data
    grade = student_data.get('prediction', 'Unknown')
    factors = student_data.get('factors', [])
    recommendation = student_data.get('recommendation', '')
    
    # Create detailed context for the AI
    context = f"""
    You are an educational counselor assistant for students. You have access to the following data about the student:
    
    Current Grade: {grade}
    Recommendation: {recommendation}
    Areas for improvement: {', '.join(factors) if factors else 'None identified'}
    
    Based on this information, provide personalized, empathetic, and constructive advice to help the student improve 
    their academic performance. Focus on practical, actionable steps they can take. Be encouraging and supportive.
    If the student asks about specific areas not covered in the data, provide general best practices for that area.
    
    Keep your responses concise (2-3 paragraphs maximum), friendly, and focused on solutions rather than problems.
    """
    
    return context

# Add this route to render the chatbot popup UI
@chatbot_bp.route('/chatbot_popup')
def chatbot_popup():
    return render_template('chatbot.html')

# Function to integrate with main app
def init_chatbot(app):
    app.register_blueprint(chatbot_bp)