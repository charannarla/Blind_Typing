# System Architecture

## Overview
BLIND TYPE uses a separate frontend and backend.

## Frontend
The React application is located in frontend/.
- React provides the user interface.
- Vite provides the development server and build process.
- React Router handles page navigation.
- frontend/src/services/api.js contains API communication helpers.

## Backend
The Django application is located in backend/.
- config/ contains project settings and root URL configuration.
- accounts/ handles participant account functionality.
- competitions/ handles competition rooms, participants and results.
- Django migrations maintain database schema changes.

## Request flow
1. A participant interacts with the React frontend.
2. The frontend sends an HTTP request to the Django API.
3. Django processes the request and applies authentication and validation.
4. The backend reads or updates database records.
5. The API returns a response to the frontend.

## Authentication
The frontend API helper currently reads the blindTypeToken value from localStorage and sends it using Token authentication when available.

## Current development configuration
The frontend API helper currently uses a localhost backend address. This must be configured for the deployed backend before public hosting.
