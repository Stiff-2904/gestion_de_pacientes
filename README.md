## Authentication Module (Google SSO & JWT)
This module handles user management and system security through Google OAuth2 integration and persistent token generation.

## Features
Google SSO Integration: Identity token validation using the official Google SDK.

User Persistence: Automatic registration of new users in the centralized database (SQLite via SQLAlchemy).

JWT Security: Secure access token generation (HS256) for private route protection.

Auto-Documentation: Full integration with Swagger/OpenAPI via drf-spectacular.

## Module Architecture
Following the project's layered design, the workflow is organized as follows:

Router (auth_router.py): Defines API endpoints and manages the database session lifecycle.

Service (auth_service.py): Contains the business logic (Google validation and JWT signing).

Schema (auth_schema.py): Defines input and output data contracts using Pydantic.

Model (usuario.py): Defines the user table structure for data persistence.

## Technical Requirements
To run this module, the following dependencies must be installed:

pip install -r requirements.txt

## Environment Variables Configuration
The .env file must be configured with the following keys:

GOOGLE_CLIENT_ID: ID provided by the Google Cloud Console.

JWT_SECRET: Secret key for token signing.

JWT_ALGORITHM: Encryption algorithm (Default: HS256).

## Running the Server
python manage.py runserver
API Documentation: http://localhost:8000/api/docs/