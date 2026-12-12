# TaskFlow – Task Management Dashboard

TaskFlow is a full-stack web-based task management application designed to help users organize, manage, track, and assign their daily tasks efficiently.

The application provides secure authentication, task assignment, priority management, status tracking, and a dashboard with real-time task statistics.

## 🚀 Features

### 1. User Authentication
- User Registration and Login.
- Secure password hashing using Flask-Bcrypt.
- JWT-based authentication.
- Protected API endpoints.

### 2. Task Management
- Create new tasks.
- View all accessible tasks.
- Edit existing tasks.
- Delete tasks.
- Set task descriptions and due dates.

### 3. Task Assignment
- Assign tasks to registered users.
- View tasks assigned to you.
- Update the status of assigned tasks.
- Role-based task modification permissions.

### 4. Priority Management
Tasks can have three priority levels:
- Low
- Medium
- High

### 5. Task Status Tracking
Track tasks through three different statuses:
- Pending
- In Progress
- Completed

### 6. Dashboard Analytics
The dashboard displays:
- Total Tasks
- Pending Tasks
- In Progress Tasks
- Completed Tasks
- High Priority Tasks

## 🛠️ Technologies Used

### Frontend
- React.js
- Vite
- JavaScript
- Axios
- React Router
- CSS

### Backend
- Python
- Flask
- Flask-SQLAlchemy
- Flask-Migrate
- Flask-Bcrypt
- PyJWT

### Database
- PostgreSQL

### Testing
- Pytest

### Deployment & Containerization
- Docker
- Docker Compose
- Nginx
- Gunicorn

## 📁 Project Structure

```text
TaskFlow/
│
├── backend/
│   ├── app/
│   │   ├── middleware/
│   │   ├── models/
│   │   ├── routes/
│   │   └── __init__.py
│   │
│   ├── migrations/
│   ├── tests/
│   ├── Dockerfile
│   ├── config.py
│   ├── requirements.txt
│   └── run.py
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── index.css
│   │
│   ├── Dockerfile
│   └── package.json
│
├── docker-compose.yml
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### Prerequisites

Install the following tools:

- Python 3.12 or later
- Node.js 22 or later
- PostgreSQL
- Git
- Docker Desktop (optional)

### 1. Clone the Repository

```bash
git clone https://github.com/Bhargavi-Poola/TaskFlow.git

cd TaskFlow
```

### 2. Backend Setup

Navigate to the backend directory:

```powershell
cd backend
```

Create a virtual environment:

```powershell
python -m venv venv
```

Activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

### 3. Environment Configuration

Create a `.env` file inside the backend directory.

Configure the following environment variables:

```env
SECRET_KEY=your_secret_key

DB_USER=your_database_username
DB_PASSWORD=your_database_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=taskflow
```

Replace the placeholder values with your own database credentials.

### 4. Database Migration

Run the following command from the backend directory:

```powershell
flask --app run db upgrade
```

This creates the required database tables.

### 5. Start the Backend Server

```powershell
python run.py
```

Backend runs at:

```text
http://127.0.0.1:5000
```

Health check:

```text
http://127.0.0.1:5000/health
```

### 6. Frontend Setup

Open another terminal:

```powershell
cd frontend
```

Install dependencies:

```powershell
npm install
```

Start the development server:

```powershell
npm run dev
```

Frontend runs at:

```text
http://localhost:5173
```

## 🐳 Docker Setup

Make sure Docker Desktop is running.

From the project root directory:

```powershell
docker compose build
```

Start all services:

```powershell
docker compose up -d
```

Run database migrations:

```powershell
docker compose run --rm backend flask --app run db upgrade
```

Access the application:

```text
http://localhost:8080
```

Check running containers:

```powershell
docker compose ps
```

Stop all services:

```powershell
docker compose down
```

## 🔐 Security Features

- Password hashing using Flask-Bcrypt.
- JWT-based authentication.
- Protected backend routes.
- User-specific task access.
- Input validation.
- Permission checks for task updates and deletion.
- Environment-based configuration for sensitive credentials.

## 🧪 Testing

The backend application includes automated tests using Pytest.

Run the test suite:

```powershell
cd backend

python -m pytest -v
```

**Current test results: 31 tests passed.**

## 📊 Application Workflow

1. User registers an account.
2. User logs in securely.
3. JWT authentication validates the session.
4. User accesses the dashboard.
5. User creates and manages tasks.
6. Tasks can be assigned to other registered users.
7. Users update task statuses.
8. Dashboard displays task statistics.

## 🎯 Project Objective

The main objective of TaskFlow is to provide a simple, secure, and efficient platform for managing tasks and improving productivity through organized task tracking and collaboration.

## 🔮 Future Enhancements

- Email notifications and reminders.
- Calendar-based task scheduling.
- Advanced task filtering and searching.
- Team collaboration features.
- Task activity history.
- Improved analytics and reporting.

## 👩‍💻 Developer

**Bhargavi Poola**

B.Tech – Computer Science and Engineering

Project: TaskFlow – Task Management Dashboard

---

⭐ If you find this project useful, consider giving the repository a star!