# VeritAI Frontend (React + Vite)

This is the React frontend for VeritAI.

## Run Locally
1. Install dependencies:
	```bash
	npm install
	```
2. Start development server:
	```bash
	npm run dev
	```
3. Open `http://localhost:5173`.

## Backend Connection
- Frontend calls API using `/api/...`.
- Vite proxy forwards requests to backend at `http://localhost:8000`.

## Common Scripts
- `npm run dev` - start Vite dev server
- `npm run build` - production build
- `npm run preview` - preview production build
- `npm run lint` - run ESLint

## Quick Functional Checks
- Register: `POST /api/auth/register`
- Login: `POST /api/auth/login`
- Verify claim: `POST /api/verify/`
- AI detect: `POST /api/detect-ai/text`
- Deepfake detect: `POST /api/detect-deepfake/analyze`
- Compare texts: `POST /api/compare`
