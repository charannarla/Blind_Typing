# Database Documentation

## Overview
The database schema is managed by Django models and migrations.

## Accounts application
The accounts application manages participant accounts and profiles.

The participant profile includes identity and college information such as:
- Full name
- Registration number
- Email
- College name
- Phone
- Branch
- Section

The application also includes OTP verification and account recovery functionality.

## Competitions application
The competitions application manages:
- Competition rooms
- Competition participants
- Competition results
- Participant start times
- Competition start modes
- Result review and final scoring information
- Conductor-related room information

## Migrations
Accounts migrations currently include 0001 through 0005.

Competition migrations currently include 0001 through 0011.

Apply migrations using:

    python manage.py migrate

## Important
The Django model files and migration files are the authoritative definition of the database schema. Update this document whenever models or migrations change.
