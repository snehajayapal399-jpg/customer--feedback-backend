# Customer Feedback System - Backend

This is the backend service for the Customer Feedback System built using FastAPI.

## 🚀 Features
- User authentication (JWT-based login)
- Submit feedback
- View feedback
- Role-based access control (User/Admin)
- RESTful API endpoints

## 🛠️ Tech Stack
- FastAPI (Python)
- SQLAlchemy (ORM)
- SQLite / (mention your DB)
- JWT Authentication

## ⚙️ Setup Instructions

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run server
uvicorn main:app --reload