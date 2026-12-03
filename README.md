# SplitGo — Expense Sharing Web Application

SplitGo is a full-stack web application for managing shared
expenses and calculating balances between group members.

## Live Application

https://splitgo-826w.onrender.com/app/

## API Documentation

https://splitgo-826w.onrender.com/docs

## Technologies

- Frontend: HTML, CSS, JavaScript
- Backend: Python, FastAPI
- Database: PostgreSQL (Neon)
- ORM: SQLAlchemy
- Database migrations: Alembic
- Validation: Pydantic
- Authentication: JWT
- Password hashing: Argon2
- Deployment: Render
- Version control: Git and GitHub

## Features

- User registration and login
- JWT authentication
- Ownership-based authorization
- Create and delete groups
- Add, edit and delete expenses
- Automatic balance calculation
- Interactive dashboard
- Input validation and error handling
- Cloud database integration

## Local Installation

Create a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file with the following variables:

```env
DATABASE_URL=your_postgresql_connection_string
SECRET_KEY=your_secret_key
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Apply database migrations:

```bash
alembic upgrade head
```

Run the application:

```bash
uvicorn main:app --reload
```

## Deployment

The application is deployed on Render and uses
Neon PostgreSQL as its cloud database.

## Security

Passwords are hashed using Argon2.
Protected API endpoints require JWT authentication.
Users can only access and manage their own resources.