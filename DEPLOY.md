# Deployment Guide for AVC Platform

## Quick Deploy Options

### Option 1: Deploy to Render.com (Recommended)

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/YOURUSERNAME/avc-platform)

**Steps:**

1. **Fork this repository** to your GitHub account

2. **Update the button link** above with your GitHub username

3. **Click the Deploy button** - it will:
   - Create a free PostgreSQL database
   - Deploy 4 services (frontend, backend, valuation, monitoring)
   - Set up environment variables automatically

4. **Wait 5-10 minutes** for all services to build and start

5. **Access your app:**
   - Frontend: `https://avc-frontend.onrender.com`
   - API Docs: `https://avc-backend.onrender.com/docs`

**Free Tier Limits:**
- Services sleep after 15 minutes of inactivity (spin up on next request)
- 512 MB RAM per service
- 100 GB bandwidth/month

---

### Option 2: Manual Deploy to Render

```bash
# 1. Install Render CLI
brew install render  # macOS
# or
curl -fsSL https://raw.githubusercontent.com/render-oss/cli/main/install.sh | bash  # Linux

# 2. Login
render login

# 3. Deploy
cd avc-platform
render blueprint apply
```

---

### Option 3: Share Locally (No Deploy)

Use **ngrok** to share your local instance instantly:

```bash
# Install ngrok
npm install -g ngrok

# Expose frontend
ngrok http 3000

# You'll get a public URL like:
# https://abc123.ngrok.io
```

Share that URL with your friend - valid for 2 hours on free plan.

---

## After Deployment

### Verify Services

```bash
render services list
```

You should see 4 services:
- `avc-frontend` - Static site
- `avc-backend` - Web service
- `avc-valuation` - Web service  
- `avc-monitoring` - Web service

### View Logs

```bash
# Backend logs
render logs --service avc-backend

# Frontend logs
render logs --service avc-frontend
```

### Custom Domain (Optional)

1. Go to Render Dashboard → Your Service → Settings
2. Add Custom Domain
3. Follow DNS instructions

---

## Environment Variables

These are set automatically by render.yaml:

| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | PostgreSQL connection string |
| `VALUATION_SERVICE_URL` | Internal URL for valuation service |
| `MONITORING_SERVICE_URL` | Internal URL for monitoring service |
| `BACKEND_SERVICE_URL` | Internal URL for backend service |
| `SECRET_KEY` | Auto-generated JWT secret |

---

## Troubleshooting

### Services Won't Start

Check logs:
```bash
render logs --service avc-backend --tail 100
```

Common issues:
- Database not ready yet (wait 2-3 minutes)
- Missing environment variables
- Build failed (check build command)

### Database Connection Issues

The database is created automatically but may take a few minutes to provision. 

Check database status:
```bash
render databases list
```

### CORS Errors

If frontend can't connect to backend, update CORS origins in `backend/main.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-frontend-url.onrender.com"],
    ...
)
```

---

## Updating Your Deployment

Just push to GitHub - Render will auto-deploy:

```bash
git add .
git commit -m "Update features"
git push origin main
```

Render watches your repo and redeploys automatically.

---

## Cost

**Free Tier:** $0/month
- All services sleep after 15 min inactivity
- Cold start takes ~30 seconds

**Paid Tier:** ~$20-50/month
- Keeps services always-on
- More RAM and faster builds

See [Render Pricing](https://render.com/pricing)
