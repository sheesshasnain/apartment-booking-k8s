# Apartment Booking Application

A full-stack apartment booking application deployed on AWS EC2 using Docker Compose.

The application provides apartment browsing, customer authentication, booking management, and administrative functionality.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, Vite |
| Web Server | Nginx |
| Backend | Python, FastAPI |
| Database | MySQL 8 |
| Authentication | JWT, Argon2 |
| Containerization | Docker, Docker Compose |
| Cloud Hosting | AWS EC2 |
| Image Registry | Docker Hub |
| Version Control | GitHub |

## Features

### Customer Features
- Register and log in using email and password.
- Browse available apartments.
- Filter apartments by city, price, bedrooms, and dates.
- Create apartment bookings.
- View personal booking history.
- Cancel bookings.

### Administrator Features
- Access an administrator dashboard.
- Create, update, and deactivate apartment listings.
- View customer and booking information.

### Backend Functionality
- JWT authentication.
- Argon2 password hashing.
- Role-based authorization.
- Booking date validation.
- Automatic booking price calculation.
- Overlapping booking rejection.
- REST API documentation using FastAPI Swagger UI.

## System Architecture

```text
User's Browser
      |
      | SSH Tunnel
      v
AWS EC2 (Ubuntu)
      |
      v
Docker Compose
      |
      +-- React Frontend
      |     Nginx :80
      |     Host: 127.0.0.1:3000
      |          |
      |          | /api/*
      |          v
      +-- FastAPI Backend
      |     Container :8000
      |     Host: 127.0.0.1:8000
      |          |
      |          v
      +-- MySQL Database
            Container :3306
            Internal Docker network
            Persistent named volume
```

All services communicate using the internal Docker network.

The frontend and backend are accessible on the EC2 host through localhost-only port bindings. MySQL is not published on the host.

## Docker Images

Backend Docker Hub image:

`sheesshasnain/apartment-booking:1.0.0`

Frontend image:

`apartment-frontend:1.0.2`

The frontend image is built from `frontend/Dockerfile` using a multi-stage Node.js and Nginx build.

## Environment Configuration

Copy `.env.example` to `.env` and configure the required environment variables.

Use strong, unique passwords and a secure JWT secret.

Never commit `.env`, SSH private keys, database passwords, or other credentials to GitHub.

## Running with Docker Compose

Ensure Docker Engine and the Docker Compose plugin are installed.

From the project directory:

```bash
docker compose build frontend
docker compose pull db app
docker compose up -d
```

Verify the services:

```bash
docker compose ps
```

Check backend health:

```bash
curl http://127.0.0.1:8000/health
```

Check the frontend:

```bash
curl http://127.0.0.1:3000/
```

Check API routing through Nginx:

```bash
curl http://127.0.0.1:3000/api/apartments
```

## AWS EC2 Deployment

The application was deployed on an Ubuntu EC2 instance.

### Infrastructure Configuration

- AWS EC2 instance running Ubuntu.
- Docker Engine and Docker Compose installed.
- FastAPI backend pulled from Docker Hub.
- React frontend built as a Docker image.
- MySQL running as a separate container.
- Internal Docker networking.
- Persistent MySQL named volume.
- Automatic container restart policies.

### Security Configuration

The EC2 security group permits inbound SSH traffic on port 22 from an authorized public IP address only.

The frontend and backend ports are bound to `127.0.0.1`.

The MySQL database is accessible only through the internal Docker network.

No public HTTP, API, or MySQL ports are required for this SSH-only deployment.

### Access Through SSH Tunnel

From Windows PowerShell:

```powershell
ssh -i "PATH_TO_PRIVATE_KEY.pem" -N -L 3000:127.0.0.1:3000 -L 8080:127.0.0.1:8000 ubuntu@EC2_PUBLIC_IP
```

Keep the terminal open.

Application frontend:

`http://localhost:3000`

FastAPI Swagger documentation:

`http://localhost:8080/docs`

## Database Persistence

MySQL uses a Docker named volume:

`apartment-booking_mysql_data`

The volume is mounted inside the database container at:

`/var/lib/mysql`

This preserves database files independently of the container lifecycle.

Avoid deleting the volume when recreating containers.

## Deployment Verification

The following checks were successfully performed on the deployed application:

- Customer registration and login.
- Administrator login and dashboard access.
- Apartment listing and retrieval.
- Booking creation.
- Viewing customer bookings.
- Booking cancellation.
- Frontend HTTP response: 200.
- API HTTP response: 200.
- Nginx reverse proxy routing.
- Healthy FastAPI and MySQL containers.
- Restricted EC2 security group.
- Persistent MySQL volume configuration.
- Automatic Docker container restart after EC2 reboot.

All three containers successfully recovered following an actual EC2 reboot, and the frontend and API returned HTTP 200 afterward.

## Automated Testing

The repository includes pytest test files.

Install dependencies and run:

```bash
python -m pip install -r requirements.txt
python -m pytest -v
```

The automated test suite uses an isolated SQLite test database as documented in the original project setup.

**Note:** The final pytest results are pending verification. Manual testing of the deployed application has been completed.

## Booking Concurrency Consideration

The application checks for overlapping bookings before creating a reservation.

For production-grade concurrency safety, additional transactional locking or database-level safeguards should be implemented to prevent simultaneous requests from creating conflicting bookings.

## Repository

GitHub:

https://github.com/sheesshasnain/apartment-booking-application

## Deployment Status

The application has been successfully deployed on AWS EC2, with React, Nginx, FastAPI, and MySQL running through Docker Compose.

The deployment has passed application functionality, HTTP connectivity, security configuration, and EC2 reboot recovery checks.