# SecureScan AI

SecureScan AI is a full-stack security scanning web application (React + FastAPI) that integrates with tools like `nmap`, `nikto`, `sqlmap`, and `OWASP ZAP`. It also provides an AI-powered conversational interface using the Groq API for analyzing vulnerability logs.

## Prerequisites

- Node.js (for frontend)
- Python 3.9+ (for backend)
- MongoDB running locally on port 27017
- Security Scanners installed locally: `nmap`, `nikto`, `sqlmap`, `zap` (optional, can be mocked)

## Setup Instructions (No Docker)

### 1. Database

Start your local MongoDB instance:

```bash
mongod
```

*(Leave this running in a terminal)*

### 2. Backend

The backend is powered by FastAPI and requires certain environment variables.

1. Ensure your MongoDB is running locally.
2. Ensure you have the `.env` file set up in `backend/.env` with:
   - `MONGO_URI`
   - `GROQ_API_KEY`
   - `ZAP_API_KEY`
3. Open a new terminal and run:

```bash
cd backend
pip install -r requirements.txt
bash run.sh
```

*(Runs on `http://localhost:8000`)*

### 3. Frontend

The frontend is a React application built with Vite and Tailwind CSS.

1. Open a new terminal and run:

```bash
cd frontend
npm install
npm run dev
```

*(Runs on `http://localhost:5173`)*

## Features

- **Dashboard**: View previous scans and their status.
- **Reporting**: Drill down into specific scan reports and view categorized vulnerabilities (Critical, High, Medium, Low, Info).
- **AI Chat**: Ask questions about the discovered vulnerabilities in a specific report, powered by Groq and Meta's Llama model.
- **Live Progress**: Watch the scanning progress live through WebSockets.
