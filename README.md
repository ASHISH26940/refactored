# Scalable REST API

This repository contains the backend implementation for a highly scalable REST API with JWT Authentication and full Role-Based Access Control, built using FastAPI, SQLAlchemy, and Pydantic.

## Features

- **FastAPI Framework**: High performance, easy to build, and fast execution.
- **JWT Authentication**: Secure user login and protected API endpoints using `passlib` and `python-jose`.
- **Role-Based Access Control (RBAC)**: Distinguishes between `admin` and `user` privileges for specific API operations.
- **Relational Database**: Configured to use PostgreSQL (via environment variables).
- **Caching Layer**: Uses Redis and `fastapi-cache2` to cache frequent database queries.
- **Data Validation & Serialization**: Ensures pure type-safety on all incoming and outgoing data using Pydantic schemas.
- **Automated API Documentation**: Interactive Swagger UI is generated automatically.

## Requirements

- Docker & Docker Compose (Recommended)
- OR Python 3.8+ (for local development)

## Setup & Running with Docker (Recommended)

The easiest way to run the truly scalable version of this application is using Docker Compose, which configures the FastAPI backends, PostgreSQL, Redis, and an Nginx reverse proxy.

1. **Start the infrastructure:**

   ```bash
   docker-compose up -d --build
   ```

2. **Access the API:**
   - The Load Balanced API is available at: `http://localhost:80`
   - Full Interactive Swagger UI Documentation: `http://localhost:80/docs`

## Setup & Running Locally (Development)

1. **Install dependencies:**

   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Run the server:**

   ```bash
   cd backend
   uvicorn app.main:app --reload
   ```

## Initial Testing Note

The very first user who registers through the `/api/auth/register` endpoint is automatically assigned the `admin` role to make initial testing and validation easier. All subsequent registrations are standard `user` roles.

## Scalability Architecture

This architecture is deliberately designed to scale seamlessly:

1. **Database**: The ORM layer (SQLAlchemy) fully utilizes PostgreSQL configured via the `DATABASE_URL` environment variable.
2. **Stateless Authentication**: JWT tokens are stateless. Multiple FastAPI container instances are orchestrated behind the Nginx Load Balancer, and any instance can verify any user's token.
3. **Caching Layer**: For high-read endpoints (like a global feed of tasks), a Redis caching layer prevents redundant database loads.
4. **Reverse Proxy Load Balancing**: An Nginx container rests at port 80, cleanly resolving and balancing requests across the internal FastAPI backend replicas.
