# Credit Card Fraud Detection System

An AI-powered Credit Card Fraud Detection System built using **FastAPI, Streamlit, Machine Learning, and MySQL**. The system predicts fraudulent transactions in real-time, stores transaction history, provides dashboards, authentication, email alerts, and an admin panel.

---

## Features

- User Registration & Login
- Role-Based Authentication (Admin/User)
- Machine Learning Fraud Detection
- Fraud Probability Prediction
- Automatic Email Alerts for Fraudulent Transactions
- MySQL Database Integration
- Interactive Dashboard
- Transaction History
- Admin Dashboard
- Download Transaction Reports (CSV & Excel)
- Input Validation
- Secure Password Hashing

---

## Tech Stack

### Frontend
- Streamlit

### Backend
- FastAPI
- Pydantic

### Machine Learning
- Scikit-Learn
- XGBoost
- Pandas
- NumPy

### Database
- MySQL

### Visualization
- Plotly
- Matplotlib
- SHAP

### Authentication
- Passlib (bcrypt)

### Email Service
- SMTP (Gmail App Password)

---

## Project Structure

```
project/
│
├── backend/
│   ├── auth.py
│   ├── database.py
│   ├── mail_service.py
│   ├── models.py
│   ├── predict.py
│   ├── transaction.py
│   ├── main.py
│   └── __init__.py
│
├── frontend/
│   ├── app.py
│   ├── config.py
│   ├── auth/
│   ├── views/
│   └── __init__.py
│
├── model/
│   ├── rf.pkl
│
├── requirements.txt
├── .gitignore
├── README.md
└── .env.example
```

---

## Installation

Clone the repository

```bash
git clone https://github.com/yourusername/credit-card-fraud-detection.git
```

Move into the project directory

```bash
cd credit-card-fraud-detection
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

## Environment Variables

Create a `.env` file in the project root.

```env
MYSQL_HOST=
MYSQL_USER=
MYSQL_PASSWORD=
MYSQL_DATABASE=

EMAIL_ADDRESS=
EMAIL_PASSWORD=

API_URL=http://127.0.0.1:8000
FRONTEND_URL=http://localhost:8501
```

---

## Run Backend

```bash
uvicorn backend.main:app --reload
```

Backend runs on

```
http://127.0.0.1:8000
```

---

## Run Frontend

```bash
streamlit run frontend/app.py
```

Frontend runs on

```
http://localhost:8501
```

---

## Machine Learning Model

- Random Forest Classifier
- Probability-based Fraud Detection
- Custom Feature Engineering
- Fraud Risk Levels
- SHAP Explainability

---

## Screenshots

Add screenshots here after deployment.

Examples:

- Login Page
- Registration Page
- Dashboard
- Admin Dashboard
- Transaction History
- Fraud Detection Result

---

## Security Features

- Password Hashing (bcrypt)
- Input Validation
- Email Verification
- SQL Injection Protection
- Exception Handling
- Role-Based Authorization

---

## Future Improvements

- JWT Authentication
- Docker Deployment
- Redis Caching
- Real-time Monitoring
- Payment Gateway Integration
- SMS Alerts
- Multi-language Support

---

## Author

**SK Mijanur Rahaman**

B.Tech in Information Technology

---

## License

This project is developed for educational and academic purposes.