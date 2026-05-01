# Schlage Lock App — DevOps Setup Guide

**Target:** Hostinger VPS (this machine)  
**App:** Python 3.13 + FastAPI backend, HTML/JS frontend  
**User:** Mike R (single-user personal app)

---

## 1. System State

| Check | Value |
|---|---|
| RAM | 15 GB total, ~12 GB free |
| Disk | 193 GB total, 183 GB free |
| Python | 3.13.5 |
| pip | 25.1.1 |
| Web server (nginx) | Not installed |
| ufw firewall | Not installed |
| Ports 80/443 | Nothing currently listening |
| Existing app dir | None yet |

---

## 2. Directory Structure

```
/data/.openclaw/workspace/projects/schlage-app/
├── backend/                   # FastAPI application source
│   ├── main.py                # FastAPI entry point
│   ├── auth.py                # Schlage auth helpers
│   ├── database.py            # SQLite setup and helpers
│   ├── models.py              # Pydantic request/response models
│   └── routers/               # API route handlers
│       ├── auth.py
│       ├── locks.py
│       ├── groups.py
│       └── codes.py
├── static/                    # Frontend (HTML/CSS/JS)
│   ├── index.html
│   ├── css/
│   └── js/
├── data/                     # SQLite DB
│   └── app.db
├── logs/                     # Application logs
│   └── app.log
├── .env                      # Environment variables (NOT committed)
├── start.sh                  # Manual/startup script
├── schlage-app.service       # systemd unit template
└── DEVOPS.md                 # This file
```

---

## 3. Python Environment Setup

```bash
# Create project directory
mkdir -p /data/.openclaw/workspace/projects/schlage-app
cd /data/.openclaw/workspace/projects/schlage-app

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install fastapi uvicorn[standard] httpx python-dotenv
# Add other deps as needed (sqlite already built into Python 3.13)
```

### requirements.txt (example)

```
fastapi>=0.110
uvicorn[standard]>=0.30
httpx>=0.27
python-dotenv>=1.0
```

---

## 4. SQLite Setup

SQLite is built into Python — no separate install needed.

```bash
mkdir -p /data/.openclaw/workspace/projects/schlage-app/data
# DB will be created by the app at data/app.db
```

Recommended SQLite pragmas for production (can be set in app startup):

```sql
PRAGMA journal_mode=WAL;          -- Better concurrency
PRAGMA synchronous=NORMAL;       -- Balanced safety/speed
PRAGMA busy_timeout=5000;        -- 5s wait on lock
PRAGMA foreign_keys=ON;          -- Enforce FK constraints
```

---

## 5. Running the FastAPI App (Uvicorn)

```bash
cd /data/.openclaw/workspace/projects/schlage-app
source venv/bin/activate

# Run on port 8000 (internal), nginx proxies to this
uvicorn backend.main:app --host 127.0.0.1 --port 8000 --log-level info
```

Or use the included `start.sh` script (see below).

---

## 6. Nginx Reverse Proxy + HTTPS

### Install Nginx + Certbot

```bash
apt update
apt install -y nginx certbot python3-certbot-nginx
```

### Nginx site config — `/etc/nginx/sites-available/schlage-app`

```nginx
server {
    listen 80;
    server_name your-domain-or-IP;   # <-- REPLACE THIS

    access_log /var/log/nginx/schlage_access.log;
    error_log  /var/log/nginx/schlage_error.log;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 86400;
    }

    location /static/ {
        alias /data/.openclaw/workspace/projects/schlage-app/static/;
        expires 30d;
    }
}
```

### Enable site + get SSL cert

```bash
# Link config
ln -s /etc/nginx/sites-available/schlage-app /etc/nginx/sites-enabled/

# Test nginx config
nginx -t

# Reload nginx
systemctl reload nginx

# Get Let's Encrypt certificate
certbot --nginx -d your-domain-or-IP   # <-- REPLACE THIS

# Cert auto-renewal is handled by certbot timer (enabled by default)
systemctl status certbot.timer
```

> **Note:** If you don't have a domain, you can still use HTTPS via Cloudflare tunnel or a self-signed cert, but Let's Encrypt is preferred.

---

## 7. Systemd Service

File: `/data/.openclaw/workspace/projects/schlage-app/schlage-app.service`

```ini
[Unit]
Description=Schlage Lock Management App
After=network.target

[Service]
Type=simple
User=mike                               # <-- adjust if different
Group=mike
WorkingDirectory=/data/.openclaw/workspace/projects/schlage-app
Environment="PATH=/data/.openclaw/workspace/projects/schlage-app/venv/bin"
EnvironmentFile=/data/.openclaw/workspace/projects/schlage-app/.env
ExecStart=/data/.openclaw/workspace/projects/schlage-app/venv/bin/uvicorn backend.main:app --host 127.0.0.1 --port 8000 --log-level info
Restart=on-failure
RestartSec=5s

# Logging
StandardOutput=append:/data/.openclaw/workspace/projects/schlage-app/logs/app.log
StandardError=append:/data/.openclaw/workspace/projects/schlage-app/logs/app.log

[Install]
WantedBy=multi-user.target
```

```bash
# Install the service
cp /data/.openclaw/workspace/projects/schlage-app/schlage-app.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable schlage-app
systemctl start schlage-app

# Check status
systemctl status schlage-app
```

---

## 8. Environment Variables

Create `/data/.openclaw/workspace/projects/schlage-app/.env` (NOT committed to git):

```env
# Schlage API credentials
SCHLAGE_USER=your-email@example.com
SCHLAGE_PASSWORD=your-password

# Session secret (generate with: python3 -c "import secrets; print(secrets.token_hex(32))")
SESSION_SECRET=replace-with-a-long-random-string

# App settings
APP_PORT=8000
APP_HOST=127.0.0.1
LOG_LEVEL=info

# Optional: database path override
# DATABASE_URL=sqlite:///./data/schlage.db
```

> **Security:** Never commit `.env`. Add it to `.gitignore`.

---

## 9. Firewall Setup (UFW)

```bash
apt install -y ufw

# Default policies
ufw default deny incoming
ufw default allow outgoing

# Allow SSH (prevent lockout!)
ufw allow 22/tcp comment 'SSH'

# Allow HTTP + HTTPS
ufw allow 80/tcp comment 'HTTP'
ufw allow 443/tcp comment 'HTTPS'

# Enable firewall
ufw --force enable

# Check status
ufw status numbered
```

> **Warning:** Ensure you have active SSH access before enabling ufw, or you may lose connection to the VPS.

---

## 10. Log Files & Rotation

App logs: `/data/.openclaw/workspace/projects/schlage-app/logs/app.log`  
Nginx access: `/var/log/nginx/schlage_access.log`  
Nginx error: `/var/log/nginx/schlage_error.log`

### Logrotate config — `/etc/logrotate.d/schlage-app`

```
/data/.openclaw/workspace/projects/schlage-app/logs/app.log {
    daily
    rotate 14
    compress
    delaycompress
    missingok
    notifempty
    copytruncate
}

/var/log/nginx/schlage_access.log {
    daily
    rotate 14
    compress
    delaycompress
    missingok
    notifempty
    create 0640 www-data www-data
    sharedscripts
    postrotate
        [ -f /var/run/nginx.pid ] && kill -USR1 `cat /var/run/nginx.pid`
    endscript
}
```

```bash
# Install logrotate config
cp /data/.openclaw/workspace/projects/schlage-app/logrotate.conf /etc/logrotate.d/schlage-app
```

---

## 11. Backup Strategy for SQLite

### Simple backup script — `/data/.openclaw/workspace/projects/schlage-app/backup.sh`

```bash
#!/bin/bash
# Backup SQLite database with retention

APP_DIR="/data/.openclaw/workspace/projects/schlage-app"
BACKUP_DIR="${APP_DIR}/backups"
DATE=$(date +%Y%m%d_%H%M%S)
DB_PATH="${APP_DIR}/data/app.db"

mkdir -p "${BACKUP_DIR}"

# Use SQLite online backup (safe while app is running)
if [ -f "${DB_PATH}" ]; then
    sqlite3 "${DB_PATH}" ".backup '${BACKUP_DIR}/schlage_${DATE}.db'"
    # Remove backups older than 7 days
    find "${BACKUP_DIR}" -name "schlage_*.db" -mtime +7 -delete
    echo "[$(date)] Backup complete: schlage_${DATE}.db"
else
    echo "[$(date)] ERROR: Database not found at ${DB_PATH}"
    exit 1
fi
```

### Cron job (run daily at 3am)

```bash
# Add to crontab
crontab -e

# Entry:
0 3 * * * /data/.openclaw/workspace/projects/schlage-app/backup.sh >> /data/.openclaw/workspace/projects/schlage-app/logs/backup.log 2>&1
```

### Optional: Off-server backup (e.g., rsync to another machine)

```bash
# Example rsync to a remote server
rsync -avz --exclude '*.db-journal' /data/.openclaw/workspace/projects/schlage-app/backups/ user@remote-host:/backups/schlage/
```

---

## 12. Quick-Start Checklist

1. [ ] Create project dir: `/data/.openclaw/workspace/projects/schlage-app`
2. [ ] Set up venv + install deps
3. [ ] Create `.env` with credentials
4. [ ] Create app DB dir: `mkdir -p data logs backups`
5. [ ] Copy `schlage-app.service` to `/etc/systemd/system/`, enable + start
6. [ ] Install + configure nginx (or use Cloudflare tunnel as alternative)
7. [ ] Set up SSL with certbot
8. [ ] Configure UFW firewall
9. [ ] Set up logrotate
10. [ ] Add backup cron job

---

## Troubleshooting

```bash
# Check if service is running
systemctl status schlage-app

# View logs
journalctl -u schlage-app -f
tail -f /data/.openclaw/workspace/projects/schlage-app/logs/app.log

# Check nginx
nginx -t
systemctl status nginx

# Test app directly
curl http://127.0.0.1:8000
```

---

*Last updated: 2026-04-20 — Dennis, DevOps*