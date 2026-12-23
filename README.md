# FormBridge AI

FormBridge AI is a full-stack government-form guidance application built with FastAPI, SQLAlchemy, HTML, CSS, JavaScript, Tesseract OCR, optional Azure Translation, and optional OpenAI explanations.

## Features

- Database-backed registration and login with bcrypt password hashing and JWT authentication
- PDF, JPG, JPEG, and PNG upload with consent, file type, and 10 MB limits
- PDF text extraction and Tesseract OCR fallback
- Agentic field reading, explanation, document checklist, gap finding, and voice workflow
- Regional-language translation through Azure when configured
- Form history, field correction, document availability, voice history, and deletion
- Clearly labelled fallback behavior when external AI or OCR services are unavailable

## Windows setup

Open Command Prompt in the project folder.

```bat
cd "C:\Users\HP\Desktop\FORM BRIDGE AI"
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r backend\requirements.txt
copy .env.example .env
```

Install Tesseract OCR from https://github.com/UB-Mannheim/tesseract/wiki and add its `tesseract.exe` path to `.env`:

```text
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
```

Install Poppler for scanned PDFs: https://github.com/oschwartz10612/poppler-windows/releases and add its `bin` directory to the Windows `PATH`.

## MySQL setup

Open MySQL Command Line or Workbench and run:

```sql
CREATE DATABASE formbridge_ai CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'formbridge'@'localhost' IDENTIFIED BY 'choose-a-strong-password';
GRANT ALL PRIVILEGES ON formbridge_ai.* TO 'formbridge'@'localhost';
FLUSH PRIVILEGES;
```

Update `.env`:

```text
DATABASE_URL=mysql+pymysql://formbridge:choose-a-strong-password@localhost:3306/formbridge_ai
APP_SECRET=use-a-random-long-secret
```

For a dependency-free local demonstration, omit `DATABASE_URL`; the application falls back to `formbridge.db` in SQLite. Do not use SQLite as the production database.

## Run locally

Backend:

```bat
cd "C:\Users\HP\Desktop\FORM BRIDGE AI"
.venv\Scripts\activate
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Open API docs at http://localhost:8000/docs.

Frontend:

```bat
cd "C:\Users\HP\Desktop\FORM BRIDGE AI"
.venv\Scripts\activate
python -m http.server 5500 --directory frontend
```

Open http://localhost:5500.

## Environment variables

- `APP_SECRET`: long random JWT signing secret
- `DATABASE_URL`: hosted or local SQLAlchemy URL
- `OPENAI_API_KEY`: optional OpenAI key
- `OPENAI_MODEL`: optional model name
- `AZURE_TRANSLATOR_KEY`: optional Azure Translator key
- `AZURE_TRANSLATOR_REGION`: optional Azure region
- `TESSERACT_CMD`: optional absolute Tesseract executable path
- `CORS_ORIGINS`: comma-separated frontend origins

Never commit `.env`.

## Testing

```bat
cd "C:\Users\HP\Desktop\FORM BRIDGE AI"
.venv\Scripts\activate
python -m pip install pytest
cd backend
python -m pytest tests -v
```

Test registration and login from the web UI. Upload a searchable PDF or a clear PNG/JPG. The OCR fallback will report a useful error instead of inventing extracted form fields.

## API overview

- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`
- `POST /api/forms/upload`
- `GET /api/forms`
- `GET /api/forms/dashboard/stats`
- `POST /api/forms/{id}/analyze`
- `GET /api/forms/{id}/analysis`
- `PATCH /api/forms/{id}/fields/{field_id}`
- `GET /api/forms/{id}/documents`
- `PATCH /api/forms/{id}/documents/{document_id}`
- `POST /api/voice/ask`
- `GET /api/voice/history`

## Deployment

### Render backend

1. Push this folder to GitHub.
2. Create a Render Web Service using Python.
3. Set build command: `pip install -r backend/requirements.txt`
4. Set start command: `cd backend && uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables from `.env.example`.
6. Configure a hosted MySQL database and set `DATABASE_URL`.
7. Set `CORS_ORIGINS` to the exact frontend URL.

Tesseract is not installed on a basic Render service. Add an OCR-enabled Docker image or set a production OCR service before deploying scanned-image support.

### Vercel frontend

Deploy the `frontend` folder as a static site. Replace `https://YOUR-BACKEND-DOMAIN` in `frontend/js/script.js` with the deployed FastAPI URL. Configure backend CORS for the exact Vercel domain.

### GitHub

```bat
git init
git add .
git commit -m "Build FormBridge AI"
git branch -M main
git remote add origin https://github.com/YOUR_USER/YOUR_REPOSITORY.git
git push -u origin main
```
