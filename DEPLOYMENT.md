# Deployment Guide

This guide covers deploying the Grocery Price Detection AI application to various platforms.

## Prerequisites

- Python 3.8+
- Node.js 16+
- Docker (optional)
- Git

## Local Development Setup

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/grocery-price-detection-ai.git
cd grocery-price-detection-ai
```

### 2. Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env with your configuration

# Run database migrations
alembic upgrade head

# Start the server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Set environment variables
cp .env.example .env.local
# Edit .env.local with your API URL

# Start development server
npm start
```

## Docker Deployment

### 1. Using Docker Compose (Recommended)
```bash
# Build and start all services
docker-compose up --build

# Run in background
docker-compose up -d --build

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### 2. Individual Docker Containers
```bash
# Build backend image
cd backend
docker build -t grocery-ai-backend .

# Build frontend image
cd frontend
docker build -t grocery-ai-frontend .

# Run backend container
docker run -d -p 8000:8000 --name grocery-ai-backend grocery-ai-backend

# Run frontend container
docker run -d -p 3000:3000 --name grocery-ai-frontend grocery-ai-frontend
```

## Cloud Deployment

### Heroku Deployment

#### Backend Deployment
```bash
# Install Heroku CLI
# Create Heroku app
heroku create your-grocery-ai-backend

# Set environment variables
heroku config:set SECRET_KEY=your-secret-key
heroku config:set DATABASE_URL=your-database-url
heroku config:set DEBUG=False

# Deploy
git push heroku main

# Run migrations
heroku run alembic upgrade head
```

#### Frontend Deployment
```bash
# Create Heroku app
heroku create your-grocery-ai-frontend

# Set buildpack
heroku buildpacks:set mars/create-react-app

# Set environment variables
heroku config:set REACT_APP_API_URL=https://your-backend-url.herokuapp.com

# Deploy
git push heroku main
```

### AWS Deployment

#### Using AWS Elastic Beanstalk
```bash
# Install EB CLI
pip install awsebcli

# Initialize EB application
eb init grocery-ai --platform python-3.8

# Create environment
eb create grocery-ai-production

# Deploy
eb deploy
```

#### Using AWS ECS
```bash
# Create ECS cluster
aws ecs create-cluster --cluster-name grocery-ai

# Create task definition
aws ecs register-task-definition --cli-input-json file://task-definition.json

# Create service
aws ecs create-service --cluster grocery-ai --service-name grocery-ai-service --task-definition grocery-ai:1
```

### Google Cloud Platform

#### Using Google App Engine
```bash
# Install Google Cloud SDK
# Initialize project
gcloud init

# Deploy backend
cd backend
gcloud app deploy

# Deploy frontend
cd frontend
gcloud app deploy
```

#### Using Google Cloud Run
```bash
# Build and push container
docker build -t gcr.io/your-project/grocery-ai-backend .
docker push gcr.io/your-project/grocery-ai-backend

# Deploy to Cloud Run
gcloud run deploy grocery-ai-backend \
  --image gcr.io/your-project/grocery-ai-backend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

## Production Configuration

### Environment Variables

#### Backend (.env)
```env
# Application
DEBUG=False
SECRET_KEY=your-super-secret-key-change-in-production
DATABASE_URL=postgresql://user:password@localhost/grocery_ai

# AI Models
MODEL_PATH=/app/ml_models
CONFIDENCE_THRESHOLD=0.5

# File Upload
UPLOAD_DIR=/app/uploads
MAX_FILE_SIZE=10485760

# CORS
ALLOWED_ORIGINS=https://your-frontend-domain.com

# Redis (for caching)
REDIS_URL=redis://localhost:6379
```

#### Frontend (.env.production)
```env
REACT_APP_API_URL=https://api.yourdomain.com
REACT_APP_ENVIRONMENT=production
REACT_APP_ANALYTICS_ID=your-analytics-id
```

### Database Setup

#### PostgreSQL (Recommended for Production)
```bash
# Install PostgreSQL
sudo apt-get install postgresql postgresql-contrib

# Create database
sudo -u postgres createdb grocery_ai

# Create user
sudo -u postgres createuser grocery_ai_user

# Set password
sudo -u postgres psql
ALTER USER grocery_ai_user PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE grocery_ai TO grocery_ai_user;
\q

# Update DATABASE_URL in .env
DATABASE_URL=postgresql://grocery_ai_user:your_password@localhost/grocery_ai
```

#### SQLite (Development)
```bash
# SQLite is used by default for development
# No additional setup required
```

### SSL/HTTPS Setup

#### Using Let's Encrypt
```bash
# Install Certbot
sudo apt-get install certbot

# Get SSL certificate
sudo certbot certonly --standalone -d yourdomain.com

# Configure Nginx
sudo nano /etc/nginx/sites-available/grocery-ai

# Enable site
sudo ln -s /etc/nginx/sites-available/grocery-ai /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

#### Nginx Configuration
```nginx
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

    # Frontend
    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Backend API
    location /api/ {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## Monitoring and Logging

### Application Monitoring
```bash
# Install monitoring tools
pip install prometheus-client
npm install --save-dev @sentry/react

# Configure Prometheus
# Add prometheus.yml configuration

# Start monitoring
docker-compose -f docker-compose.monitoring.yml up -d
```

### Log Management
```bash
# Configure log rotation
sudo nano /etc/logrotate.d/grocery-ai

# Log rotation configuration
/var/log/grocery-ai/*.log {
    daily
    missingok
    rotate 52
    compress
    delaycompress
    notifempty
    create 644 www-data www-data
}
```

## Backup and Recovery

### Database Backup
```bash
# PostgreSQL backup
pg_dump grocery_ai > backup_$(date +%Y%m%d_%H%M%S).sql

# SQLite backup
cp grocery_ai.db backup_$(date +%Y%m%d_%H%M%S).db

# Automated backup script
#!/bin/bash
BACKUP_DIR="/backups"
DATE=$(date +%Y%m%d_%H%M%S)
pg_dump grocery_ai > $BACKUP_DIR/backup_$DATE.sql
find $BACKUP_DIR -name "backup_*.sql" -mtime +7 -delete
```

### File Backup
```bash
# Backup uploads directory
tar -czf uploads_backup_$(date +%Y%m%d_%H%M%S).tar.gz uploads/

# Backup ML models
tar -czf models_backup_$(date +%Y%m%d_%H%M%S).tar.gz ml_models/
```

## Security Considerations

### Environment Security
```bash
# Generate secure secret key
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Set file permissions
chmod 600 .env
chmod 755 uploads/
chmod 755 ml_models/

# Configure firewall
sudo ufw allow 22
sudo ufw allow 80
sudo ufw allow 443
sudo ufw enable
```

### API Security
```bash
# Rate limiting configuration
# Add to FastAPI middleware

# CORS configuration
# Update allowed origins

# Input validation
# Add Pydantic models for all inputs
```

## Performance Optimization

### Backend Optimization
```bash
# Use Gunicorn for production
pip install gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker

# Enable caching
pip install redis
# Configure Redis caching

# Database optimization
# Add database indexes
# Configure connection pooling
```

### Frontend Optimization
```bash
# Build for production
npm run build

# Enable compression
# Configure Nginx gzip

# CDN setup
# Configure static file serving
```

## Troubleshooting

### Common Issues

#### Backend Issues
```bash
# Check logs
docker-compose logs backend

# Database connection issues
python -c "from app.models.database import engine; print(engine.execute('SELECT 1').fetchone())"

# Model loading issues
python -c "from app.services.ai_detector import AIDetector; detector = AIDetector(); print(detector.get_model_status())"
```

#### Frontend Issues
```bash
# Check build errors
npm run build

# API connection issues
curl http://localhost:8000/health

# Environment variables
echo $REACT_APP_API_URL
```

### Performance Issues
```bash
# Monitor resource usage
htop
df -h
free -h

# Check application performance
curl -w "@curl-format.txt" -o /dev/null -s http://localhost:8000/health
```

## Scaling

### Horizontal Scaling
```bash
# Load balancer configuration
# Multiple backend instances
# Database replication
# Redis clustering
```

### Vertical Scaling
```bash
# Increase server resources
# Optimize application code
# Database optimization
# Caching strategies
```

## Maintenance

### Regular Maintenance Tasks
```bash
# Database maintenance
VACUUM ANALYZE;

# Log cleanup
find /var/log -name "*.log" -mtime +30 -delete

# Backup verification
# Test backup restoration

# Security updates
apt update && apt upgrade
npm audit fix
```

### Update Procedures
```bash
# Application updates
git pull origin main
pip install -r requirements.txt
npm install
npm run build

# Database migrations
alembic upgrade head

# Restart services
docker-compose restart
```

## Support and Documentation

### Getting Help
- **GitHub Issues**: Report bugs and feature requests
- **Documentation**: Check the docs/ directory
- **Community**: Join our Discord server
- **Email Support**: support@groceryai.com

### Contributing
```bash
# Fork the repository
# Create feature branch
git checkout -b feature/amazing-feature

# Make changes
# Add tests
# Update documentation

# Submit pull request
```

This deployment guide covers the essential aspects of deploying the Grocery Price Detection AI application. For specific platform requirements or advanced configurations, refer to the platform-specific documentation. 