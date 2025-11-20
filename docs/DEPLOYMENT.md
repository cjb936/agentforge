# AgentForge - Deployment Guide

## Production Deployment

### Prerequisites

- Docker and Docker Compose installed
- Domain name configured
- SSL certificate (Let's Encrypt recommended)
- Environment variables configured
- Database backup strategy

### Deployment Steps

#### 1. Prepare Environment

```bash
# Clone repository
git clone https://github.com/yourorg/agentforge.git
cd agentforge

# Copy and configure environment
cp .env.example .env
# Edit .env with production values
```

#### 2. Configure Production Settings

Update `.env` with:
- Strong `SECRET_KEY`
- Production `DATABASE_URL`
- Production `REDIS_URL`
- Valid API keys for OpenAI/Anthropic
- Production `CORS_ORIGINS`

#### 3. Build and Deploy

```bash
# Build images
docker-compose build

# Start services
docker-compose up -d

# Initialize database
./scripts/init_db.sh

# Check logs
docker-compose logs -f
```

#### 4. Set Up Reverse Proxy (Nginx)

```nginx
server {
    listen 80;
    server_name agentforge.com www.agentforge.com;
    
    # Redirect to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name agentforge.com www.agentforge.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    # Frontend
    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
    
    # Backend API
    location /api {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

#### 5. Set Up SSL (Let's Encrypt)

```bash
# Install certbot
sudo apt-get install certbot python3-certbot-nginx

# Obtain certificate
sudo certbot --nginx -d agentforge.com -d www.agentforge.com
```

#### 6. Database Backups

Set up automated backups:

```bash
# Add to crontab
0 2 * * * docker-compose exec -T db pg_dump -U agentforge agentforge > /backups/agentforge_$(date +\%Y\%m\%d).sql
```

#### 7. Monitoring

- Set up Prometheus/Grafana for metrics
- Configure alerting for critical errors
- Monitor disk space and database size
- Set up log aggregation (ELK stack or similar)

### Kubernetes Deployment

For Kubernetes deployment, see `k8s/` directory (to be created).

### Scaling

#### Horizontal Scaling

```yaml
# docker-compose.prod.yml
services:
  backend:
    deploy:
      replicas: 3
    environment:
      - DATABASE_URL=...
      - REDIS_URL=...
```

#### Database Scaling

- Use read replicas for read-heavy workloads
- Implement connection pooling
- Consider database sharding for very large scale

### Security Checklist

- [ ] Strong SECRET_KEY set
- [ ] Database credentials secured
- [ ] API keys stored securely
- [ ] SSL/TLS enabled
- [ ] CORS properly configured
- [ ] Rate limiting enabled
- [ ] Firewall rules configured
- [ ] Regular security updates
- [ ] Backup encryption enabled
- [ ] Access logs monitored

### Maintenance

#### Regular Tasks

- **Daily**: Monitor logs and metrics
- **Weekly**: Review error rates and performance
- **Monthly**: Security updates, dependency updates
- **Quarterly**: Capacity planning review

#### Updates

```bash
# Pull latest code
git pull

# Rebuild and restart
docker-compose build
docker-compose up -d

# Run migrations
docker-compose exec backend alembic upgrade head
```

### Troubleshooting

#### Service Won't Start

```bash
# Check logs
docker-compose logs backend
docker-compose logs frontend

# Check service status
docker-compose ps

# Restart services
docker-compose restart
```

#### Database Connection Issues

```bash
# Test connection
docker-compose exec backend python -c "from core.database import engine; print(engine)"

# Check database
docker-compose exec db psql -U agentforge -d agentforge -c "\dt"
```

#### Performance Issues

- Check database query performance
- Review Redis cache hit rates
- Monitor API response times
- Check for memory leaks
- Review agent execution times

### Disaster Recovery

1. **Backup Strategy**: Daily database backups, weekly full backups
2. **Recovery Plan**: Documented recovery procedures
3. **Testing**: Regular backup restoration tests
4. **Monitoring**: Alert on backup failures

### Support

For deployment issues:
- Check logs: `docker-compose logs`
- Review documentation: `docs/`
- GitHub Issues: [Create an issue](https://github.com/agentforge/issues)

