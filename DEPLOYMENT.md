# 🚀 Production Deployment Guide

Deploy your Indian Crafts Generator for research demonstrations and production use.

## 🎯 Deployment Options

### Option 1: Single Server (Recommended for Research)
- Frontend + Backend on same server
- Easy to manage
- Good for demo/conference

### Option 2: Separate Servers (Production)
- Frontend on CDN/static host
- Backend on compute server
- Better scalability

### Option 3: Cloud Platform
- AWS, GCP, or Azure
- Auto-scaling
- High availability

## 🔧 Option 1: Single Server Deployment

### Prerequisites
- Ubuntu 20.04+ or similar Linux server
- 8GB+ RAM
- 50GB+ storage
- Domain name (optional but recommended)

### Step 1: Server Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python
sudo apt install python3.10 python3.10-venv python3-pip -y

# Install Node.js
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install nodejs -y

# Install Nginx
sudo apt install nginx -y

# Install Certbot (for SSL)
sudo apt install certbot python3-certbot-nginx -y
```

### Step 2: Setup Application

```bash
# Clone or upload your project
cd /var/www/
sudo git clone <your-repo> indian-crafts
cd indian-crafts

# Backend setup
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Add environment variables
sudo nano .env
# Add: HF_API_KEY=your_key

# Initialize databases
python rag_setup.py
python rag_image_setup.py

# Frontend setup
cd ../frontend
npm install
npm run build
```

### Step 3: Configure Systemd Service

Create backend service:
```bash
sudo nano /etc/systemd/system/crafts-backend.service
```

```ini
[Unit]
Description=Indian Crafts Generator Backend
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/var/www/indian-crafts/backend
Environment="PATH=/var/www/indian-crafts/backend/venv/bin"
ExecStart=/var/www/indian-crafts/backend/venv/bin/uvicorn main_new:app --host 0.0.0.0 --port 8000 --workers 4
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable crafts-backend
sudo systemctl start crafts-backend
sudo systemctl status crafts-backend
```

### Step 4: Configure Nginx

```bash
sudo nano /etc/nginx/sites-available/indian-crafts
```

```nginx
server {
    listen 80;
    server_name your-domain.com;  # Replace with your domain

    # Frontend (React build)
    location / {
        root /var/www/indian-crafts/frontend/dist;
        try_files $uri $uri/ /index.html;
    }

    # Backend API
    location /api/ {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Static textile data
    location /textile_data/ {
        alias /var/www/indian-crafts/backend/textile_data/;
        autoindex off;
    }

    # Increase upload size for large images
    client_max_body_size 100M;
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/indian-crafts /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Step 5: Setup SSL (HTTPS)

```bash
sudo certbot --nginx -d your-domain.com
# Follow prompts
# Certbot will auto-configure Nginx for HTTPS
```

### Step 6: Setup Firewall

```bash
sudo ufw allow 22    # SSH
sudo ufw allow 80    # HTTP
sudo ufw allow 443   # HTTPS
sudo ufw enable
```

## 🎓 Conference/Demo Setup

### Quick Demo Server

For research presentations, use a simple setup:

```bash
# Backend (terminal 1)
cd backend
source venv/bin/activate
uvicorn main_new:app --host 0.0.0.0 --port 8000

# Frontend (terminal 2) - use built version
cd frontend
npm run build
npx serve -s dist -l 3000
```

Access at: `http://your-ip:3000`

### Using ngrok for Public Demo

```bash
# Install ngrok
wget https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-linux-amd64.tgz
tar xvzf ngrok-*.tgz
sudo mv ngrok /usr/local/bin/

# Setup account and token at ngrok.com
ngrok authtoken YOUR_TOKEN

# Expose backend
ngrok http 8000
# Note the URL (e.g., https://abc123.ngrok.io)

# Update frontend API_BASE in ChatPage.jsx to ngrok URL
# Rebuild frontend: npm run build
```

## 🔄 Option 2: Separate Deployment

### Frontend on Vercel/Netlify

1. **Build settings**:
   ```
   Build command: npm run build
   Publish directory: dist
   ```

2. **Environment variables**:
   ```
   VITE_API_URL=https://your-backend-url.com
   ```

3. **Update ChatPage.jsx**:
   ```javascript
   const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';
   ```

### Backend on Cloud Compute

**AWS EC2 / GCP Compute / Azure VM**:
- Follow Step 1-3 above
- Use cloud firewall rules instead of ufw
- Set up auto-scaling if needed

**Docker Deployment**:

```dockerfile
# Dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ .
RUN python rag_setup.py && python rag_image_setup.py

EXPOSE 8000
CMD ["uvicorn", "main_new:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

```bash
docker build -t indian-crafts .
docker run -d -p 8000:8000 --env-file .env indian-crafts
```

## 📊 Monitoring & Maintenance

### Check Application Status

```bash
# Backend service
sudo systemctl status crafts-backend

# View logs
sudo journalctl -u crafts-backend -f

# Nginx
sudo systemctl status nginx
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

### Performance Monitoring

Install monitoring tools:
```bash
# System monitoring
sudo apt install htop
htop

# Application monitoring
pip install prometheus-fastapi-instrumentator
# Add to main_new.py for metrics
```

### Backup Strategy

```bash
# Backup script
#!/bin/bash
BACKUP_DIR=/var/backups/indian-crafts
DATE=$(date +%Y%m%d)

# Backup databases
sudo cp /var/www/indian-crafts/backend/chats.db $BACKUP_DIR/chats_$DATE.db
sudo cp -r /var/www/indian-crafts/backend/textile_db $BACKUP_DIR/textile_db_$DATE

# Backup textile data
sudo tar -czf $BACKUP_DIR/textile_data_$DATE.tar.gz /var/www/indian-crafts/backend/textile_data

# Keep only last 7 days
find $BACKUP_DIR -mtime +7 -delete
```

Add to crontab:
```bash
sudo crontab -e
# Add: 0 2 * * * /path/to/backup.sh
```

## 🔐 Security Checklist

- [ ] Use HTTPS (SSL certificate)
- [ ] Hide .env file (never commit to git)
- [ ] Use strong database passwords
- [ ] Keep system packages updated
- [ ] Enable firewall (ufw)
- [ ] Use non-root user for application
- [ ] Set up rate limiting in Nginx
- [ ] Regular security audits
- [ ] Monitor logs for suspicious activity

## 🚨 Troubleshooting

### Backend won't start
```bash
# Check logs
sudo journalctl -u crafts-backend -n 50

# Common issues:
# - Missing .env file
# - Port 8000 already in use
# - Database initialization failed
```

### Frontend shows API errors
```bash
# Check CORS configuration in main_new.py
# Verify backend is accessible
curl http://localhost:8000/health
```

### Slow generation
```bash
# Check system resources
htop

# Upgrade to GPU instance
# Or increase worker count in systemd service
```

## 📈 Scaling Tips

### For Higher Traffic

1. **Increase workers**:
   ```bash
   # Edit systemd service
   ExecStart=... --workers 8
   ```

2. **Add Redis caching**:
   ```python
   # Cache frequent queries
   import redis
   cache = redis.Redis()
   ```

3. **Load balancing**:
   ```nginx
   upstream backend {
       server 127.0.0.1:8000;
       server 127.0.0.1:8001;
       server 127.0.0.1:8002;
   }
   ```

4. **CDN for assets**:
   - Use CloudFlare or AWS CloudFront
   - Serve textile_data/ from CDN

## 🎯 Research Conference Checklist

Before presentation:

- [ ] Test on conference WiFi
- [ ] Prepare offline demo (if network fails)
- [ ] Take screenshots of key features
- [ ] Have backup on USB drive
- [ ] Test on presentation laptop
- [ ] Check projector resolution (1920x1080)
- [ ] Prepare 3-5 demo prompts
- [ ] Clear chat history if needed
- [ ] Test image downloads work

## 📞 Support

For deployment issues:
1. Check logs first
2. Review documentation
3. Test locally before deploying
4. Use staging environment
5. Monitor after deployment

---

**Ready for production!** 🎉
