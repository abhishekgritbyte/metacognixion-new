# MetaCognixion Website

Founder-led execution partner for early-stage and growth-stage founders.

## Deployment Guide

### Frontend (Vercel)

1. **Push to GitHub**
2. **Connect to Vercel:**
   - Go to [vercel.com](https://vercel.com)
   - Import your GitHub repository
   - Set the **Root Directory** to `frontend`
   - Framework Preset: Create React App
   - Build Command: `yarn build` (auto-detected)
   - Output Directory: `build` (auto-detected)

3. **Environment Variables (Vercel Dashboard):**
   ```
   REACT_APP_BACKEND_URL=https://your-backend-url.com
   ```

### Backend (Recommended: Railway, Render, or Fly.io)

The FastAPI backend needs to be deployed separately. Here's how:

#### Option 1: Railway
1. Go to [railway.app](https://railway.app)
2. Create new project → Deploy from GitHub
3. Select the repository and set root directory to `backend`
4. Add environment variables:
   - `MONGO_URL` - Your MongoDB connection string
   - `DB_NAME` - Database name
   - `JWT_SECRET` - Secret key for JWT tokens
5. Railway will auto-detect FastAPI and deploy

#### Option 2: Render
1. Go to [render.com](https://render.com)
2. Create new Web Service
3. Connect GitHub and select repository
4. Set root directory to `backend`
5. Build Command: `pip install -r requirements.txt`
6. Start Command: `uvicorn server:app --host 0.0.0.0 --port $PORT`
7. Add environment variables

### MongoDB

For production, use:
- [MongoDB Atlas](https://www.mongodb.com/atlas) (Free tier available)

## Local Development

```bash
# Frontend
cd frontend
yarn install
yarn start

# Backend
cd backend
pip install -r requirements.txt
uvicorn server:app --reload --port 8001
```

## Tech Stack

- **Frontend:** React, Tailwind CSS, Shadcn/UI, Framer Motion
- **Backend:** FastAPI, MongoDB, JWT Authentication
- **Database:** MongoDB
