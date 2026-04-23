# 🚀 Production Deployment Guide

## Overview

This guide covers deploying the Pharmaceutical Intelligence Platform to production environments.

---

## 🏃 Local Development

### Start Development Server

```bash
# Set environment
set FLASK_ENV=development
set OPENAI_API_KEY=your-api-key

# Run development server
python app.py

# Output:
# WARNING: This is a development server. Do not use it in production.
# Running on http://0.0.0.0:5000
```

**Benefits**: Auto-reload, debug mode, detailed error pages

**Not for production**: Single-threaded, limited concurrency

---

## 🐳 Docker Deployment

### Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Create directories
RUN mkdir -p chroma_db logs data

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:5000/health')"

# Run with Gunicorn
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "--timeout", "120", "app:app"]
```

### Build & Run Docker Image

```bash
# Build
docker build -t pharma-intelligence:latest .

# Run
docker run -d \
  --name pharma-api \
  -p 5000:5000 \
  -e FLASK_ENV=production \
  -e OPENAI_API_KEY=your-key \
  -v /data/chroma_db:/app/chroma_db \
  -v /logs/pharma:/app/logs \
  pharma-intelligence:latest

# Test
curl http://localhost:5000/health
```

---

## 🐙 Kubernetes Deployment

### ConfigMap for Configuration

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: pharma-config
  namespace: production
data:
  FLASK_ENV: "production"
  LOG_LEVEL: "INFO"
  BATCH_SIZE: "64"
  MAX_WORKERS: "8"
  USE_REDIS: "true"
  REDIS_HOST: "redis.production.svc.cluster.local"
```

### Secret for API Keys

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: pharma-secrets
  namespace: production
type: Opaque
stringData:
  OPENAI_API_KEY: "sk-your-key"
  DB_PASSWORD: "your-password"
```

### Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: pharma-api
  namespace: production
spec:
  replicas: 3
  selector:
    matchLabels:
      app: pharma-api
  template:
    metadata:
      labels:
        app: pharma-api
    spec:
      containers:
      - name: pharma-api
        image: pharma-intelligence:1.0.0
        ports:
        - containerPort: 5000
          name: http
        envFrom:
        - configMapRef:
            name: pharma-config
        - secretRef:
            name: pharma-secrets
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 5000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 5000
          initialDelaySeconds: 5
          periodSeconds: 5
        volumeMounts:
        - name: chroma-db
          mountPath: /app/chroma_db
        - name: logs
          mountPath: /app/logs
      volumes:
      - name: chroma-db
        persistentVolumeClaim:
          claimName: pharma-chroma-pvc
      - name: logs
        persistentVolumeClaim:
          claimName: pharma-logs-pvc
---
apiVersion: v1
kind: Service
metadata:
  name: pharma-api-service
  namespace: production
spec:
  selector:
    app: pharma-api
  ports:
  - protocol: TCP
    port: 80
    targetPort: 5000
  type: LoadBalancer
```

---

## 🟢 Gunicorn Production Server

### Production Start

```bash
# Basic (4 workers)
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# With logging
gunicorn -w 4 \
  -b 0.0.0.0:5000 \
  --access-logfile /var/log/pharma/access.log \
  --error-logfile /var/log/pharma/error.log \
  --log-level info \
  app:app

# High performance (8 workers, more timeout)
gunicorn -w 8 \
  -b 0.0.0.0:5000 \
  --timeout 120 \
  --max-requests 1000 \
  --max-requests-jitter 100 \
  --keepalive 5 \
  app:app
```

### Systemd Service File

```ini
[Unit]
Description=Pharmaceutical Intelligence Platform
After=network.target

[Service]
Type=notify
User=pharma
WorkingDirectory=/opt/pharma
Environment="FLASK_ENV=production"
Environment="OPENAI_API_KEY=your-key"
ExecStart=/opt/pharma/venv/bin/gunicorn \
  -w 4 \
  -b 0.0.0.0:5000 \
  --timeout 120 \
  app:app
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### Start Service

```bash
sudo systemctl start pharma-intelligence
sudo systemctl enable pharma-intelligence
sudo systemctl status pharma-intelligence
```

---

## 🔧 Nginx Reverse Proxy

### Nginx Configuration

```nginx
upstream pharma_backend {
    server 127.0.0.1:5000;
    server 127.0.0.1:5001;
    server 127.0.0.1:5002;
}

server {
    listen 80;
    server_name api.pharma.com;
    client_max_body_size 100M;

    location / {
        proxy_pass http://pharma_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeouts for long-running analysis
        proxy_read_timeout 120s;
        proxy_connect_timeout 60s;
        proxy_send_timeout 120s;
    }

    location /static/ {
        alias /opt/pharma/static/;
        expires 30d;
    }
}

# HTTPS Configuration
server {
    listen 443 ssl;
    server_name api.pharma.com;

    ssl_certificate /etc/letsencrypt/live/api.pharma.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.pharma.com/privkey.pem;

    # SSL best practices
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    location / {
        proxy_pass http://pharma_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto https;
        
        proxy_read_timeout 120s;
        proxy_connect_timeout 60s;
    }
}

# Redirect HTTP to HTTPS
server {
    listen 80;
    server_name api.pharma.com;
    return 301 https://$server_name$request_uri;
}
```

---

## 🔐 Environment Configuration

### Production .env

```env
# Flask
FLASK_ENV=production
FLASK_DEBUG=false
FLASK_HOST=0.0.0.0
FLASK_PORT=5000

# LLM
OPENAI_API_KEY=sk-prod-key-here
LLM_MODEL=gpt-3.5-turbo
TEMPERATURE=0.7
MAX_TOKENS=1000

# Database
CHROMA_DB_PATH=/data/chroma_db
COLLECTION_NAME=pharmaceuticals

# Caching
USE_CACHE=true
USE_REDIS=true
REDIS_HOST=redis.internal.local
REDIS_PORT=6379
CACHE_TTL=7200

# Performance
BATCH_SIZE=64
MAX_WORKERS=8
ENABLE_PROFILING=false

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json

# Security
SESSION_COOKIE_SECURE=true
SESSION_COOKIE_HTTPONLY=true
SESSION_COOKIE_SAMESITE=Lax
```

---

## 📊 Monitoring & Logging

### ELK Stack Integration

```python
# In utils/logger.py, add:
from pythonjsonlogger import jsonlogger
import logging.handlers

def setup_elk_logging():
    """Configure ELK stack logging"""
    handler = logging.handlers.SysLogHandler(
        address=('logstash.internal.local', 5000)
    )
    formatter = jsonlogger.JsonFormatter()
    handler.setFormatter(formatter)
    return handler
```

### Datadog Integration

```python
from datadog import initialize, api

options = {
    'api_key': 'your-datadog-api-key',
    'app_key': 'your-datadog-app-key'
}
initialize(**options)

# Track performance metrics
@PerformanceMonitor.profile
def analyze(...):
    # Automatically tracked by Datadog
    pass
```

### Prometheus Metrics

```python
from prometheus_client import Counter, Histogram, start_http_server

analysis_counter = Counter('pharma_analysis_total', 'Total analyses')
analysis_duration = Histogram('pharma_analysis_duration_seconds', 'Analysis duration')

@app.route('/metrics')
def metrics():
    return generate_latest()

# Start metrics server on :8000
start_http_server(8000)
```

---

## 📈 Scaling Strategy

### Vertical Scaling (Single Machine)

```env
# For 16-core machine:
BATCH_SIZE=128
MAX_WORKERS=16
GUNICORN_WORKERS=8
```

### Horizontal Scaling (Multiple Machines)

1. **Use Redis** for distributed caching
2. **Shared storage** for chroma_db (NFS/S3)
3. **Load balancer** (Nginx, HAProxy, AWS ELB)
4. **Database** for persistent data

### Auto-scaling (Kubernetes)

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: pharma-api-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: pharma-api
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

---

## ✅ Production Checklist

### Pre-Deployment
- [ ] Set FLASK_ENV=production
- [ ] Configure OPENAI_API_KEY
- [ ] Set up Redis connection
- [ ] Configure persistent storage
- [ ] Set up SSL/TLS certificates
- [ ] Configure logging endpoints
- [ ] Set up monitoring/alerting

### Infrastructure
- [ ] Nginx/reverse proxy configured
- [ ] Health checks enabled
- [ ] Load balancer ready
- [ ] Firewall rules set
- [ ] Backup strategy in place
- [ ] DR plan documented

### Security
- [ ] API authentication configured
- [ ] Rate limiting enabled
- [ ] CORS properly set
- [ ] Secrets management in place
- [ ] Log monitoring active
- [ ] Intrusion detection enabled

### Operations
- [ ] Monitoring dashboard live
- [ ] Alerting rules configured
- [ ] Log aggregation working
- [ ] Backup tests passing
- [ ] Team trained on runbooks
- [ ] Incident response plan ready

---

## 🚨 Incident Response

### High CPU Usage
```bash
# Check processes
top

# Check Gunicorn workers
ps aux | grep gunicorn

# Increase workers or scale
gunicorn -w 8 ...
```

### Memory Leak
```bash
# Monitor memory
watch -n 1 'free -h'

# Check vector database
du -sh chroma_db/

# Clear old cache
curl -X POST http://localhost:5000/cache/clear
```

### Slow Queries
```bash
# Check performance stats
curl http://localhost:5000/stats

# Identify bottleneck
grep "elapsed_seconds" logs/performance.log | tail -20

# Tune parameters (increase RETRIEVAL_TOP_K reduction)
```

---

## 📚 References

- [Gunicorn Documentation](https://docs.gunicorn.org/)
- [Nginx Documentation](https://nginx.org/en/docs/)
- [Docker Best Practices](https://docs.docker.com/develop/dev-best-practices/)
- [Kubernetes Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)

---

**Deployment Ready!** 🚀
