# SecureAI Document Analyzer

SecureAI is a full-stack web application designed to securely manage, upload, and analyze documents using advanced AI capabilities. The system features a robust, stateless JWT-based authentication layer, an automated document parsing and management pipeline, and an intelligent analysis engine powered by Google's Gemini API with an autonomous offline fallback mechanism to maintain system stability.

## Features

* **Secure Authentication:** Stateless user authentication using JWT tokens (HS256) with password hashing via `bcrypt`.
* **Document Upload Pipeline:** Protected API endpoints allowing authorized users to upload and store documents safely.
* **Dual-Layer AI Analysis:** * **Online Mode:** Real-time document intelligence powered by the Google Gemini API (`gemini-2.5-flash`).
* **Offline Fallback:** Automated heuristic/rule-based detection layer that seamlessly activates if the external AI service is unreachable or rate-limited.


* **Async Performance:** Highly scalable asynchronous backend built with FastAPI and `asyncpg` for non-blocking PostgreSQL database interactions.

---

## Tech Stack

### Backend

* **Framework:** FastAPI (Python 3.10+)
* **Database Client:** `asyncpg` (Asynchronous PostgreSQL utility)
* **Security:** `python-jose` (JWT signing and verification), `passlib[bcrypt]` (Secure password storage)
* **AI Integration:** `google-generativeai`
* **Server:** Uvicorn (ASGI server with live-reloading)

### Frontend

* **Framework:** React / Next.js
* **HTTP Client:** Axios (configured with automated request/response token interceptors)
* **State Management:** Context API for global authentication states

---

## Project Structure

```text
SecureAI/
├── backend/
│   ├── app/
│   │   ├── models/        # Pydantic schemas and database models
│   │   ├── routers/       # API endpoints (auth, documents, analysis)
│   │   ├── services/      # Business logic (ai_detector.py)
│   │   └── database.py    # Async pool connections
│   ├── .env               # Backend environment secrets
│   └── main.py            # FastAPI application entry point
└── frontend/
    ├── package.json
    ├── tailwind.config.js
    └── src/
        ├── App.jsx
        ├── api/
        │   └── client.js
        ├── components/
        │   ├── PlagiarismList.jsx
        │   ├── ReportDownload.jsx
        │   └── ScoreCard.jsx
        └── pages/
            ├── Admin.jsx
            ├── Dashboard.jsx
            ├── Login.jsx
            ├── Register.jsx
            ├── Results.jsx
            └── Upload.jsx
            
```

---

## Getting Started

### Prerequisites

* Python 3.10 or higher installed.
* Node.js (v18 or higher) and npm/yarn.
* A running PostgreSQL instance.
* A valid Google AI Studio (Gemini) API Key.

### Backend Installation & Setup

1. **Navigate to the backend directory:**
```bash
cd backend

```


2. **Create and activate a virtual environment:**
```bash
# On Windows
python -m venv venv
.\venv\Scripts\activate

# On Linux/macOS
python3 -m venv venv
source venv/bin/activate

```


3. **Install the required dependencies:**
```bash
pip install fastapi uvicorn asyncpg python-jose passlib passlib[bcrypt] google-generativeai pydantic

```


4. **Configure Environment Variables:**
Create a `.env` file inside the `backend/` directory:
```env
# Database Configuration
DATABASE_URL=postgresql://username:password@localhost:5432/secureai_db

# JWT Configuration
JWT_SECRET_KEY=your_super_secure_random_hex_secret_key
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# External Integrations
GEMINI_API_KEY=your_actual_gemini_api_key_here

```


5. **Start the Backend Server:**
Run the Uvicorn server explicitly passing the environment file:
```bash
uvicorn main:app --reload --port 8000 --env-file .env

```


The backend interactive documentation will be available at `http://127.0.0.1:8000/docs`.

### Frontend Installation & Setup

1. **Navigate to the frontend directory:**
```bash
cd ../frontend

```


2. **Install node modules:**
```bash
npm install

```


3. **Configure the Environment:**
Create a `.env.local` file in the frontend root directory:
```env
NEXT_PUBLIC_API_URL=http://127.0.0.1:8000/api

```


4. **Run the Development Server:**
```bash
npm run dev

```


Open `http://localhost:3000` in your browser to view the application.

---

## Key API Architecture Notes

### Authentication Header Flow

All protected routes require a stateless Bearer token authorization header:

```http
Authorization: Bearer <your_jwt_access_token>

```

When retrieving secured static files or downloading analytical reports via the frontend, fetch the file via an authenticated Axios instance as a binary `blob` to ensure headers are correctly passed, rather than navigating directly via standard browser links.

### Route Prefixes

* **Authentication Engine:** `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me`
* **Document Management:** `POST /api/documents/upload`
* **Analysis Processor:** `POST /api/analysis/analyse/{id}`, `GET /api/analysis/reports/{id}`

---
