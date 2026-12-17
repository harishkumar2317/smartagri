# Deployment guide

Target architecture:

```
Vercel (static React SPA)  ──HTTPS──▶  Render / Hugging Face Space (FastAPI + TF model + SQLite)
        frontend                              backend
```

Vercel hosts the **frontend** well. The **backend cannot run on Vercel's
serverless functions** because TensorFlow and the 19 MB Keras model exceed the
size limits and need a long-running process with a persistent disk for SQLite.

## 1. Push the repository to GitHub

Repository: <https://github.com/harishkumar2317/smartagri>

```bash
gh auth login            # choose GitHub.com -> HTTPS -> login with a web browser
git remote add origin https://github.com/harishkumar2317/smartagri.git
git push -u origin main
```

Without `gh`, use a personal access token (never commit it):

```bash
git push https://<username>:<token>@github.com/harishkumar2317/smartagri.git main
```

## 2. Deploy the frontend on Vercel

1. Sign in at <https://vercel.com> with GitHub.
2. **Add New → Project → Import** `harishkumar2317/smartagri`.
3. Set **Root Directory** to `frontend` (framework: Vite, build `npm run build`,
   output `dist` - already described in `frontend/vercel.json`).
4. Environment variable: `VITE_API_URL` = the public backend URL from step 3
   (for example `https://smartagri-api.onrender.com`). Without it the app
   defaults to `http://localhost:8000`.
5. Deploy. Note the assigned URL (e.g. `https://smart-agri.vercel.app`).

Command line alternative:

```bash
npm i -g vercel
cd frontend
vercel login
vercel --prod
```

## 3. Deploy the backend

### Option A - Render (Docker, recommended if you have an account)

1. Sign in at <https://render.com>.
2. **New → Blueprint** and select the repository (uses `render.yaml`), or
   **New → Web Service → Docker** with:
   - Root directory: repository root
   - Dockerfile path: `backend/Dockerfile`
   - Health check path: `/api/health`
3. Use a plan with **at least 2 GB RAM** - TensorFlow will not start in 512 MB.
4. Environment variables:
   - `CORS_ORIGINS` = your Vercel URL (e.g. `https://smart-agri.vercel.app`)
   - `CONFIDENCE_THRESHOLD` = `0.60`
5. Deploy and copy the public URL into Vercel's `VITE_API_URL`, then redeploy
   the frontend.

### Option B - Hugging Face Spaces (free CPU tier, 16 GB RAM)

1. Create a Docker Space at <https://huggingface.co/new-space>.
2. The Space expects `app_port` 8000 and the Dockerfile at its root. Reuse
   `backend/Dockerfile` by adjusting the build context (it copies `backend/app`
   and `ml/outputs/export`).
3. Set `CORS_ORIGINS` to the Vercel URL in the Space settings.

### Option C - any Docker host

```bash
docker compose up --build -d
```

Then expose port 8000 (backend) and 3000 (frontend) through your host or a
reverse proxy. Remember `CORS_ORIGINS` must include the hosted frontend URL.

## 4. After deployment checklist

- [ ] `https://<backend>/api/health` returns `status: ok`, `model_loaded: true`.
- [ ] `VITE_API_URL` in Vercel points to the backend.
- [ ] `CORS_ORIGINS` in the backend includes the Vercel URL.
- [ ] Upload a leaf on the hosted site and confirm a result is returned.
- [ ] SQLite is on a persistent disk (Render disks or a paid plan), otherwise
      history resets when the service restarts.
