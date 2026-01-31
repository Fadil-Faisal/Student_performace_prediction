# Student Performance Prediction System

A thoughtfully designed, data-driven web application that predicts student academic performance and provides personalized, actionable recommendations and counseling. The system combines an ML training pipeline with an interactive Flask web app and an embedded AI-powered chatbot to offer both automated predictions and empathetic guidance.

Live preview (local): http://127.0.0.1:5000/

---

## Key Features

- Predict student final grade (A / B / C / D) using supervised learning models.
- End-to-end model training and evaluation pipeline (data cleaning, imputation, encoding, model selection, saving).
- Interactive Flask web application with:
  - Secure login & registration pages
  - Student information form for predictions
  - Visualized prediction results, recommended interventions, and improvement factors
- Integrated AI-powered chatbot (Gemini / Google GenAI) that gives personalized, supportive counseling using prediction context.
- Clean and responsive UI with templates and supporting JavaScript for form handling and dynamic results.
- Exportable model artifact (`student_performance_model.pkl`) for deployment.

---

## Repository Structure

- app.py — Flask web application (routes, login system, prediction endpoint, feature encodings).
- models.py — Data preparation, model training, evaluation, at-risk identification, recommendation generator, and model saving.
- chatbot.py — Chatbot integration and context generation for the AI counselor.
- models/ — (expected) directory to store saved model artifact `student_performance_model.pkl`.
- templates/
  - index.html — Main application UI and prediction form
  - login.html, register.html — Authentication pages
- static/
  - js/ — Frontend scripts (form submission, result display, chatbot messaging)
  - css/ — Styling and theming assets
- student_performance_large_dataset.csv — Expected dataset (if included). If not present, models.py generates demo/sample data.
- README.md — This file
- .env — Environment variables (not committed)

---

## Quickstart — Run locally

Prerequisites
- Python 3.8+
- pip
- (Optional) virtualenv or venv

1. Clone repository
```bash
git clone https://github.com/Fadil-Faisal/Student_performace_prediction.git
cd Student_performace_prediction
```

2. Create and activate virtual environment (recommended)
```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

3. Install dependencies
There is no pinned `requirements.txt` in the repository by default; create one from your environment, or install common packages used by the project:
```bash
pip install flask pandas numpy scikit-learn matplotlib seaborn python-dotenv google-generativeai
```
(Adjust versions as needed.)

4. Provide environment variables
Create a `.env` file in the repository root to store secret values used by the app and chatbot. Example:
```
# .env
FLASK_ENV=development
SECRET_KEY=your_random_secret_key_here
# Add your Google Generative AI or other chatbot API key
GENAI_API_KEY=your_genai_api_key_here
```
Note: inspect `app.py` and `chatbot.py` to confirm exact variable names your integration expects.

5. Prepare or provide the dataset
- If you have a real dataset, place it as `student_performance_large_dataset.csv` in the repository root or update `models.py` to point to your file path.
- If dataset is absent, `models.py` will generate a synthetic sample dataset for demonstration.

6. Train a model (optional but recommended)
Run the training script to create the model artifact:
```bash
python models.py
```
The script prints EDA, trains models, generates recommendations for at-risk students and saves the trained model as `student_performance_model.pkl`. The Flask app expects the artifact in `models/student_performance_model.pkl` by default — either:
- Move or save the pickle to `models/student_performance_model.pkl`, or
- Edit `app.py`'s `model_path` variable to point to where your model is saved.

7. Run the Flask app
```bash
python app.py
```
Open your browser to http://127.0.0.1:5000/ — register/login and use the prediction form.

---

## Using the Web App & API

Web UI:
- Use the registration page to create a user.
- Submit the student information form on the homepage to get:
  - Predicted grade
  - Recommendation text
  - Areas for improvement (factors)
- The UI triggers the chatbot with prediction context for extended, conversational counseling.

Prediction endpoint (used by frontend)
- POST /predict — form submission (authenticated)
  - The form fields the app reads include (keys):
    - age, gender, study_hours, learning_style, online_courses, participation, assignment_rate, exam_score, attendance_rate, educational_tech, stress_level, social_media_hours, sleep_hours, student_id
  - The endpoint returns JSON:
    ```json
    {
      "prediction": "B",
      "recommendation": "Good performance...",
      "factors": ["Increase study hours...", ...]
    }
    ```
- For programmatic use, replicate login flow and submit form data as multipart/form-data.

---

## Model & Training Overview

- Preprocessing:
  - Basic EDA, missing value checks and imputation
  - Encoding for categorical features (mapping dictionaries defined in `app.py`)
  - Scaling/column transformers and pipelines available in `models.py`
- Models considered:
  - Random Forest
  - Gradient Boosting
  - SVM (where applicable)
- Model selection:
  - Cross-validation and GridSearchCV used to tune hyperparameters and choose the best performing model by accuracy.
- Output:
  - Final model serialized with pickle as `student_performance_model.pkl`
  - Top at-risk students listed and personalized recommendations generated automatically.

---

## Recommendations Engine (how it works)

- The recommendation rules are rule-based and derived from feature thresholds:
  - Low study hours, low attendance, low assignment completion rates, high social media hours, high stress, and insufficient sleep trigger specific recommendations.
  - Learning-style specific suggestions (visual, auditory, kinesthetic) are generated where available.
- These are implemented in `models.py` (function: `generate_recommendations`) and complemented in `app.py` for single-student predictions.

---

## Chatbot Integration

- `chatbot.py` creates contextual prompts for the AI counselor using:
  - Predicted grade
  - Recommendation text
  - Areas for improvement
- The AI is expected to be powered by Google Generative AI (Gemini) or similar. Ensure API keys and environment variables are provided in `.env`.

---

## Testing & Troubleshooting

- If the app prints "Model file ... not found" at startup: confirm the model pickle exists at `models/student_performance_model.pkl` or update `app.py` `model_path`.
- If predictions return type issues, ensure:
  - All numeric inputs are sent as numbers
  - Encodings in `app.py:feature_encodings` align with how the model was trained
- To debug server errors: check console output and error traces printed by the app (it prints tracebacks on exceptions in `/predict`).

---

## Next Improvements / Roadmap

- Add unit tests and integration tests for:
  - Model training pipeline
  - Flask endpoint behavior (including authentication)
- Add CI pipeline and pinned dependency file (`requirements.txt`).
- Dockerize application for consistent deployments.
- Add persistent user and student data storage (e.g., a database).
- Improve model explainability:
  - Add SHAP or LIME explanations to show feature importance per prediction.
- Add admin dashboard to monitor at-risk students and interventions.

---

## Contributing

Contributions are welcome — please:
1. Fork the repository
2. Create a feature branch (feature/your-feature)
3. Open a Pull Request with a clear description of changes

Please include tests where applicable.

---

## License & Credits

- Add a license file to clarify usage (e.g., MIT).
- Original author: Fadil-Faisal
- Built with Python, Flask, scikit-learn and Google Generative AI integration.

---

## Contact

For questions or help polishing this README, improving deployment, or opening a PR, reach out via the repository Issues or contact the maintainer (GitHub: Fadil-Faisal).

