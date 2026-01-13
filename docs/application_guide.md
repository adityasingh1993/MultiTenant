# Application Guide

This guide covers how to run the Multi-Tenant Agent in production, test it locally, and integrate new UI components.

## 1. Local Development 🛠️

Run these commands in separate terminals to start the full stack.

### Backend (API & Agent)
```bash
cd backend
# 1. Install Dependencies
pip install -r requirements.txt
# 2. Initialize DB
python db_helper.py
# 3. Start Server
python -m uvicorn app.main:app --reload --port 8000
```

### Chat Widget (The Embeddable Chat)
```bash
cd widget/chat-ui
npm install
npm run dev -- --port 5173
```
*Access at: `http://localhost:5173`*

### Dashboard (Admin Panel)
```bash
cd dashboard
npm install
npm run dev -- --port 5174
```
*Access at: `http://localhost:5174`*

---

## 2. Production Deployment 🚀

For production, we recommend using **Docker** to containerize the services.

### Recommended Docker Structure

Create a `docker-compose.yml` in the root:

```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=sqlite:///./sql_app.db # Use Postgres in real prod
      - JWT_SECRET_KEY=your_secure_secret
    volumes:
      - ./backend/sql_app.db:/app/sql_app.db

  widget:
    build: ./widget/chat-ui
    ports:
      - "80:80" # Nginx serving static files

  dashboard:
    build: ./dashboard
    ports:
      - "8080:80" # Nginx serving dashboard
```

### Production Checklist
1.  **Environment Variables**: Ensure `JWT_SECRET_KEY`, `GOOGLE_CLIENT_ID`, etc., are set securely.
2.  **Database**: Switch from SQLite to PostgreSQL for concurrency.
3.  **HTTPS**: Put a reverse proxy (Nginx/Traefik) in front to handle SSL termination.
4.  **CORS**: Update `backend/app/main.py` allowed origins to match your real domain.

---

## 3. New UI Integration 🎨

To add a new UI component or page (e.g., to the Dashboard):

### Step 1: Create the Component
Create `dashboard/src/components/NewFeature.tsx`:
```tsx
import React from 'react';

export const NewFeature = () => {
  return (
    <div className="p-4 bg-white shadow rounded-lg">
      <h2 className="text-xl font-bold">New Feature</h2>
      <p>This is a new integration.</p>
    </div>
  );
};
```

### Step 2: Add Route
Update `dashboard/src/App.tsx` (or router config):
```tsx
import { NewFeature } from './components/NewFeature';

// Inside <Routes>...
<Route path="/new-feature" element={<NewFeature />} />
```

### Step 3: API Integration
If it needs data, use the `useAuth` hook and `fetch`:
```tsx
const { token } = useAuth();

useEffect(() => {
  fetch('http://localhost:8000/api/endpoint', {
    headers: { Authorization: `Bearer ${token}` }
  })
  .then(res => res.json())
  .then(data => console.log(data));
}, [token]);
```
