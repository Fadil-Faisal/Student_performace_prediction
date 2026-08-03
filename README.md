<div align="center">

# 🎓 Student Performance Prediction System



A machine-learning web app that predicts a student's academic grade and pairs it with an AI counselor for personalized, actionable guidance.

[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![Gemini API](https://img.shields.io/badge/Gemini_API-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)](https://ai.google.dev/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)

</div>

---

## 📖 About The Project

A predicted grade on its own isn't very useful — students need to know *why* and *what to do about it*. This project pairs a supervised-learning model that predicts a student's final grade (A/B/C/D) with a **rule-based recommendation engine** and a **Gemini-powered chatbot**, so a prediction comes with concrete, empathetic next steps instead of just a letter.

It's built as a full Flask web app: users log in, submit their academic and lifestyle data, and get a prediction, an at-risk flag, ranked improvement factors, and a conversational AI counselor that has the prediction context baked into it.

> ℹ️ **Prototype status:** authentication uses in-memory sample users (no database or password hashing yet) — see [Known Limitations](#-known-limitations).

---

## 🛠️ Built With

| Category | Stack |
|---|---|
| **Language** | ![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white) |
| **Backend** | ![Flask](https://img.shields.io/badge/Flask-000000?style=flat-square&logo=flask&logoColor=white) |
| **ML / Data** | ![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?style=flat-square&logo=scikit-learn&logoColor=white) ![pandas](https://img.shields.io/badge/pandas-150458?style=flat-square&logo=pandas&logoColor=white) ![NumPy](https://img.shields.io/badge/NumPy-013243?style=flat-square&logo=numpy&logoColor=white) |
| **Visualization (training)** | Matplotlib, Seaborn |
| **AI Chatbot** | Google Generative AI (Gemini 1.5 Pro) |
| **Frontend** | ![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=flat-square&logo=html5&logoColor=white) ![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=flat-square&logo=css3&logoColor=white) ![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square&logo=javascript&logoColor=black) |
| **Config** | python-dotenv |

---

## ✨ Key Features

- 🎯 Predicts final grade (A/B/C/D) with a tuned classifier (Random Forest / Gradient Boosting / SVM, selected via `GridSearchCV`)
- 🔐 Login & registration flow with session-based access control
- 📋 Student information form covering study hours, attendance, sleep, stress, social media use, and more
- ⚠️ At-risk student identification with ranked, rule-based improvement factors
- 🤖 Embedded Gemini-powered chatbot that counsels students using their actual prediction as context
- 📊 Full training pipeline with EDA, preprocessing, model selection, and evaluation
- 💾 Exportable model artifact (`student_performance_model.pkl`) ready for deployment

---

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- pip
- A [Gemini API key](https://ai.google.dev/) for the chatbot

### Installation

```bash
# Clone the repo
git clone https://github.com/Fadil-Faisal/Student_performace_prediction.git
cd Student_performace_prediction

# Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate      # macOS/Linux
.venv\Scripts\Activate.ps1     # Windows PowerShell

# Install dependencies
pip install flask pandas numpy scikit-learn matplotlib seaborn python-dotenv google-generativeai
```

> 💡 There's no pinned `requirements.txt` yet — run `pip freeze > requirements.txt` once set up to lock it in.

### Environment variables

Create a `.env` file in the project root:

```env
FLASK_ENV=development
SECRET_KEY=your_random_secret_key_here
GEMINI_API_KEY=your_gemini_api_key_here
```

### Train the model

```bash
python models.py
```

This runs EDA, trains and tunes candidate models, generates at-risk recommendations, and saves the trained model. Make sure the resulting `.pkl` ends up at `models/student_performance_model.pkl` (the default path `app.py` expects).

### Run the app

```bash
python app.py
```

Visit **http://127.0.0.1:5000/** — register an account, log in, and submit the prediction form.

---

## 💻 Usage

**Prediction endpoint** (called by the form, authenticated via session):

```bash
curl -X POST http://127.0.0.1:5000/predict \
  -b "session=<your_session_cookie>" \
  -F "age=20" \
  -F "gender=Female" \
  -F "study_hours=15" \
  -F "attendance_rate=88" \
  -F "sleep_hours=6" \
  -F "stress_level=7" \
  -F "social_media_hours=4"
```

**Response:**

```json
{
  "prediction": "B",
  "recommendation": "Good performance, but consistency could improve...",
  "factors": ["Increase study hours", "Reduce social media usage before exams"]
}
```

**Chatbot** — once a prediction is made, the UI passes that context to `/chat`, so the counselor's advice is grounded in the student's actual results rather than generic tips.

---

## 🗺️ Roadmap

- [ ] Add a pinned `requirements.txt` and CI pipeline
- [ ] Replace in-memory sample users with a real database + hashed passwords
- [ ] Add unit/integration tests for the training pipeline and Flask routes
- [ ] Dockerize for consistent deployment
- [ ] Add model explainability (SHAP/LIME) to show per-prediction feature importance
- [ ] Build an admin dashboard for monitoring at-risk students

See [open issues](https://github.com/Fadil-Faisal/Student_performace_prediction/issues) for the full list.

---

## ⚠️ Known Limitations

- Authentication uses hardcoded sample users in `app.py` — no database or password hashing yet, so this isn't production-ready auth
- Recommendations are rule-based (feature thresholds), not derived from the model itself
- Requires a valid `GEMINI_API_KEY` for the chatbot feature to work

---

## 🤝 Contributing

Contributions are welcome!

1. Fork the repository
2. Create a feature branch (`git checkout -b feat/your-feature`)
3. Add tests where applicable
4. Open a Pull Request with a clear description of your changes

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for details.

---

## 📬 Contact

**Fadil Faisal** — [GitHub](https://github.com/Fadil-Faisal)

Project Link: [https://github.com/Fadil-Faisal/Student_performace_prediction](https://github.com/Fadil-Faisal/Student_performace_prediction)

</div>
