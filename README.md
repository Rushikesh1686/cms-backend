# 🔐 FastAPI Authentication Project
### Register · Login · JWT Token · PostgreSQL
#### Beginner Friendly — Every Line Explained

---

## 📁 Project Structure

```
fastapi_auth_project/
│
├── main.py                  ← Entry point, run this file
├── requirements.txt         ← All packages to install
├── .env                     ← Secret config (DB password, secret key)
│
└── app/
    ├── __init__.py          ← Makes 'app' a Python package (leave empty)
    ├── config.py            ← Reads values from .env file
    ├── database.py          ← PostgreSQL connection setup
    ├── models.py            ← Defines the 'users' table structure
    ├── schemas.py           ← Defines request/response JSON shapes
    ├── security.py          ← Password hashing + JWT token logic
    ├── dependencies.py      ← get_current_user() — protects routes
    │
    └── routes/
        ├── __init__.py      ← Makes 'routes' a Python package
        └── auth.py          ← All API routes: /register /login /me
```

---

## 🚀 Setup — Step by Step

### Step 1: Install Python
Download from https://python.org (version 3.10 or higher)

---

### Step 2: Install PostgreSQL
Download from https://postgresql.org/download
During install, set a password for the 'postgres' user — remember it!

After installing, create a database:
```sql
-- Open pgAdmin or psql and run:
CREATE DATABASE cms;
```

---

### Step 3: Create a Virtual Environment
A virtual environment keeps this project's packages separate from others.

```bash
# Go into the project folder
cd fastapi_auth_project

# Create a virtual environment named 'venv'
py -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# You should see (venv) in your terminal now
```

---

### Step 4: Install Dependencies
```bash
pip install -r requirements.txt

# This installs:
# fastapi          → the web framework
# uvicorn          → the server that runs FastAPI
# sqlalchemy       → connects Python to PostgreSQL
# psycopg2-binary  → PostgreSQL driver
# python-jose      → JWT token creation/decoding
# passlib[bcrypt]  → password hashing
# python-dotenv    → reads .env file
# pydantic[email]  → data validation + email validation
```

---

### Step 5: Configure your .env file
Open the `.env` file and update:
```env
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/auth_db
SECRET_KEY=any-long-random-string-you-make-up
```
Replace `YOUR_PASSWORD` with the password you set for PostgreSQL.

---

### Step 6: Run the Server
```bash
uvicorn main:app --reload
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
```

---

### Step 7: Open the Docs
Go to: **http://localhost:8000/docs**

You'll see a beautiful interactive UI where you can test all endpoints!

---

## 🔌 API Endpoints

| Method | URL             | Description                        | Auth Required |
|--------|-----------------|------------------------------------|---------------|
| GET    | /               | Health check                       | No            |
| POST   | /auth/register  | Create a new account               | No            |
| POST   | /auth/login     | Login and get JWT token            | No            |
| GET    | /auth/me        | Get your profile                   | Yes (Bearer)  |

---

## 🧪 How to Test

### Register a new user:
```json
POST /auth/register
{
    "username": "john",
    "email": "john@example.com",
    "password": "secret123"
}
```

### Login:
```json
POST /auth/login
{
    "username": "john",
    "password": "secret123"
}
```
Response:
```json
{
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer"
}
```

### Get your profile:
```
GET /auth/me
Header: Authorization: Bearer eyJhbGciOiJI...
```

---

## 💡 How JWT Works (Simple Explanation)

```
1. User logs in with username + password
2. Server verifies credentials ✓
3. Server creates a JWT token:
   Token contains: { username: "john", expires: "30 mins from now" }
   Token is SIGNED with our secret key so it can't be faked
4. Token is sent to the user
5. User saves the token (in browser or app)
6. User sends token in every future request:
   Authorization: Bearer <token>
7. Server reads the token, verifies it's genuine, extracts username
8. Server finds the user in DB and processes the request
```

---

## 🔒 Security Notes

- Passwords are hashed with **bcrypt** — they cannot be reversed
- JWT tokens expire after **30 minutes** (configurable in .env)
- The secret key in .env is used to sign tokens — keep it secret!
- Never commit your .env file to Git — add it to .gitignore
