
# CivicFix – Civic Complaint Management System

A web-based civic complaint management application built using Python Flask and MySQL.

## Project Overview

CivicFix allows citizens to report common civic problems and track complaint progress. Administrators can manage complaints through a secure dashboard.

## Key Features

- Citizen complaint submission
- Complaint ID-based tracking
- Admin authentication
- Admin dashboard
- Complaint search and filtering
- Complaint status management
- Complaint status history
- CSRF protection
- MySQL database integration

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| MySQL | Database |
| HTML5 | Web structure |
| CSS3 | User interface |
| Flask-WTF | CSRF protection |
| Git | Version control |
| GitHub | Project hosting |

## Application Workflow

1. Citizen submits a complaint.
2. Application stores the complaint in MySQL.
3. Citizen receives a complaint ID.
4. Citizen tracks complaint status.
5. Admin logs into the dashboard.
6. Admin updates complaint status.
7. Application records status changes in history.

## Project Structure

```text
CivicFix/
│
├── app.py
├── database.py
├── setup_admin.py
├── add_secret.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── static/
│   └── style.css
│
└── templete/
    ├── index.html
    ├── track.html
    ├── login.html
    ├── admin.html
    ├── history.html
    └── 404.html
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/meikandan07/CivicFix.git
```

### 2. Open project folder

```bash
cd CivicFix
```

### 3. Create virtual environment

```bash
python -m venv venv
```

### 4. Activate environment (Windows)

```powershell
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure environment variables

Create a private `.env` file with your database configuration, Flask secret key, and admin credentials.

Never upload `.env` to GitHub.

### 7. Run application

```bash
python app.py
```

Open:

http://127.0.0.1:5000/

## Database

MySQL is used to store complaint information and status history.

Required tables:

- complaints
- complaint_status_history

Create and configure these tables before starting the application.

## Security

- Password hash verification
- Session-based admin authentication
- CSRF protection
- Parameterized SQL queries
- Private environment configuration

## Author

Meikandan

## GitHub Repository

https://github.com/meikandan07/CivicFix



## System Architecture

```mermaid
flowchart TD
    A[Citizen] --> B[HTML and CSS Interface]
    B --> C[Flask Application]
    C --> D[MySQL Database]
    D --> C
    C --> E[Admin Dashboard]
    E --> C
    C --> F[Complaint Tracking]
    F --> A
```
