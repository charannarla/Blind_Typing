# Deployment Guide

## Current development setup

### Requirements
- Python installed.
- Node.js and npm installed.
- Git installed.

### Backend
Open PowerShell:

    cd backend
    python -m venv venv

Activate the environment on Windows:

    .\venv\Scripts\Activate.ps1

Install dependencies:

    pip install -r requirements.txt

Configure environment variables before running the application.

Apply migrations:

    python manage.py migrate

Start Django:

    python manage.py runserver

### Frontend
Open another terminal:

    cd frontend
    npm install
    npm run dev

## Before public deployment

1. Set DEBUG to False.
2. Use a secure environment-provided Django SECRET_KEY.
3. Configure ALLOWED_HOSTS.
4. Configure CORS for the deployed frontend domain.
5. Configure the frontend API base URL for the deployed backend.
6. Use a production-ready database and secure database credentials.
7. Configure HTTPS.
8. Review authentication, authorization and score-submission validation.
9. Never publish .env files, database files or credentials.

## Current limitation
The frontend API helper currently points to localhost. Public deployment requires changing this to the actual backend URL or an environment-based configuration.

## Database
SQLite is suitable for local development. Evaluate a production database before deployment.

## Deployment status
This guide describes the development setup and preparation requirements. It does not claim that the application is already production-ready.
