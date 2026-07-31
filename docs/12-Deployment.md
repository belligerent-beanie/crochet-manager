# 🚀 Deployment

**Last Updated:** August 1, 2026

---

## 📋 Prerequisites

- Python 3.11 or higher
- pip (Python package manager)
- Git (for cloning repository)

---

## 🔧 Local Development Setup

### 1. Clone Repository
```bash
git clone <repository-url>
cd crochet-manager
```

### 2. Create Virtual Environment
```bash
# Using conda (recommended)
conda create -n crochet python=3.11 -y
conda activate crochet

# OR using venv
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Create Database
```bash
# Database will be created automatically on first run
# OR manually create with:
python scripts/create_database.py
```

### 5. Run Application
```bash
python app.py
```

### 6. Access Application
Open browser to: `http://localhost:4321`

---

## 🏭 Production Deployment

### Environment Variables
```bash
export FLASK_ENV=production
export SECRET_KEY='your-secret-key-change-this'
export DATABASE_URL='path/to/unified_database.db'
```

### Using Gunicorn
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:4321 app:app
```

### Using Nginx (Reverse Proxy)
```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:4321;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## 🐳 Docker Deployment (Future)

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 4321
CMD ["python", "app.py"]
```

---

## 📊 Health Checks

**Check if server is running:**
```bash
curl http://localhost:4321/
```

**Check database:**
```bash
sqlite3 unified_database.db "SELECT COUNT(*) FROM user_credentials;"
```

---

## 🔒 Security Checklist

Before production:
- [ ] Change `SECRET_KEY` in app.py
- [ ] Enable HTTPS
- [ ] Set secure session cookies
- [ ] Configure firewall
- [ ] Regular database backups
- [ ] Update dependencies

---

## 💾 Backup Strategy

**Manual Backup:**
```bash
cp unified_database.db unified_database.db.backup
```

**Automated Backup (cron):**
```bash
0 2 * * * cp /path/to/unified_database.db /path/to/backups/db-$(date +\%Y\%m\%d).db
```

---

**Last Updated:** August 1, 2026
