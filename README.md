# BLIND TYPE

A blind typing practice and competition platform built with React and Django.

## Project Structure

    Blind_Typing/
    +-- backend/
    +-- frontend/
    +-- docs/
    +-- .gitignore
    +-- README.md

## Technology Stack

Frontend: React, Vite, React Router

Backend: Python, Django, Django REST Framework

## Local Setup

### Backend

    cd backend
    python -m venv venv
    .\venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py runserver

### Frontend

Open another terminal:

    cd frontend
    npm install
    npm run dev

## Documentation

See the docs/ directory for:

- Project overview
- System architecture
- Database documentation
- API documentation
- Deployment guide

## Security

Never commit .env files, passwords, API keys, virtual environments, node_modules or local database files.

## Development Status

This project is under active development. Review the deployment guide before public hosting.
