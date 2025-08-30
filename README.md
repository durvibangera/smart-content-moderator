# Smart Content Moderator API

A production-ready, AI-powered content moderation API built with FastAPI, featuring asynchronous processing, background task queues, and comprehensive notification systems.

## 🚀 Features

- **AI-Powered Moderation**: Supports both OpenAI and Google Gemini for text and image content analysis
- **Asynchronous Processing**: FastAPI with async SQLAlchemy for high-performance database operations
- **Background Task Processing**: Celery with Redis for non-blocking content moderation workflows
- **Multi-Channel Notifications**: Slack and email alerts for flagged content via Brevo API
- **Content Deduplication**: Hash-based content identification to avoid re-processing
- **Comprehensive Analytics**: User-specific moderation statistics and insights
- **Production Ready**: Docker containerization, health checks, and proper error handling
- **Database Migrations**: Alembic for schema management and version control

## 🛠️ Tech Stack

- **Backend Framework**: FastAPI 0.104.1
- **Database**: PostgreSQL 15 with SQLAlchemy 2.0 (async)
- **Task Queue**: Celery 5.3.4 with Redis 7
- **Migrations**: Alembic 1.12.1
- **AI Services**: OpenAI GPT-4 Vision / Google Gemini Pro Vision
- **Notifications**: Slack SDK, Brevo API
- **Containerization**: Docker & Docker Compose
- **Python Version**: 3.11+

## 📁 Project Structure

```
smart-content-moderator/
├── app/
│   ├── core/
│   │   └── config.py          # Pydantic settings and configuration
│   ├── db/
│   │   └── database.py        # Database connection and session management
│   ├── routers/
│   │   ├── moderation.py      # Content moderation endpoints
│   │   └── analytics.py       # Analytics and reporting endpoints
│   ├── __init__.py
│   ├── main.py                # FastAPI application entry point
│   ├── models.py              # SQLAlchemy ORM models
│   ├── schemas.py             # Pydantic request/response models
│   ├── services.py            # Business logic and external integrations
│   └── tasks.py               # Celery background tasks
├── alembic/                   # Database migration configuration
├── celery_worker.py           # Celery worker configuration
├── docker-compose.yml         # Multi-service orchestration
├── Dockerfile                 # Application containerization
├── requirements.txt           # Python dependencies
├── env.example                # Environment variables template
└── README.md                  # This file
```

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose installed
- API keys for your chosen services:
  - OpenAI API key (for GPT-4 Vision)
  - Google Gemini API key (alternative AI service)
  - Slack Bot Token and Channel ID
  - Brevo API key (for email notifications)

### 1. Environment Setup

Copy the environment template and configure your API keys:

```bash
cp env.example .env
```

Edit `.env` with your actual API keys and configuration:

```bash
# AI Service Configuration
OPENAI_API_KEY=your_openai_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here
AI_SERVICE=openai  # or gemini

# Slack Configuration
SLACK_BOT_TOKEN=your_slack_bot_token_here
SLACK_CHANNEL_ID=your_slack_channel_id_here

# Brevo Configuration
BREVO_API_KEY=your_brevo_api_key_here
BREVO_SENDER_EMAIL=noreply@yourdomain.com
```

### 2. Start the Application

Launch the entire stack with Docker Compose:

```bash
docker-compose up -d
```

This will start:
- **PostgreSQL Database** (port 5432)
- **Redis** (port 6379)
- **FastAPI Web Service** (port 8000)
- **Celery Worker** (background processing)

### 3. Verify Installation

Check the application health:

```bash
curl http://localhost:8000/health
```

Access the interactive API documentation:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 📚 API Usage

### 1. Text Content Moderation

Submit text for AI-powered moderation:

```bash
curl -X POST "http://localhost:8000/api/v1/moderate/text" \
  -H "Content-Type: application/json" \
  -d '{
    "user_email": "user@example.com",
    "text": "This is some text content to moderate"
  }'
```

**Response:**
```json
{
  "task_id": "1",
  "message": "Text moderation task submitted successfully",
  "status": "accepted"
}
```

### 2. Image Content Moderation

Submit an image for moderation:

```bash
curl -X POST "http://localhost:8000/api/v1/moderate/image" \
  -F "user_email=user@example.com" \
  -F "image=@/path/to/your/image.jpg"
```

**Response:**
```json
{
  "task_id": "2",
  "message": "Image moderation task submitted successfully",
  "status": "accepted"
}
```

### 3. Check Moderation Status

Get the status and results of a moderation request:

```bash
curl "http://localhost:8000/api/v1/moderate/status/1"
```

**Response:**
```json
{
  "id": 1,
  "user_email": "user@example.com",
  "content_type": "text",
  "created_at": "2024-01-15T10:30:00Z",
  "result": {
    "id": 1,
    "classification": "safe",
    "confidence_score": 95,
    "reasoning": "Content appears to be appropriate and non-harmful",
    "ai_service_used": "openai",
    "processing_time_ms": 1250,
    "created_at": "2024-01-15T10:30:01Z"
  }
}
```

### 4. Analytics Summary

Get moderation analytics for a specific user:

```bash
curl "http://localhost:8000/api/v1/analytics/summary?user_email=user@example.com"
```

**Response:**
```json
{
  "user_email": "user@example.com",
  "total_requests": 15,
  "safe_content_count": 12,
  "toxic_content_count": 1,
  "inappropriate_content_count": 2,
  "average_confidence_score": 87.5,
  "total_processing_time_ms": 18750,
  "requests_by_type": {
    "text": 10,
    "image": 5
  }
}
```

## 🔧 Configuration Options

### AI Service Selection

Choose between OpenAI and Google Gemini by setting `AI_SERVICE` in your `.env` file:

```bash
# For OpenAI (default)
AI_SERVICE=openai

# For Google Gemini
AI_SERVICE=gemini
```

### Content Classification

The AI service returns one of three classifications:
- **safe**: Content is appropriate and non-harmful
- **toxic**: Content contains hate speech, threats, or severe harassment
- **inappropriate**: Content is mildly inappropriate but not toxic

### Notification Triggers

Notifications are automatically sent when content is classified as:
- `toxic` - Triggers both Slack and email alerts
- `inappropriate` - Triggers both Slack and email alerts
- `safe` - No notifications sent

## 🐳 Docker Commands

### Development

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down

# Rebuild and restart
docker-compose up -d --build
```

### Production

```bash
# Start with production settings
docker-compose -f docker-compose.yml up -d

# Scale worker instances
docker-compose up -d --scale worker=3
```

## 📊 Monitoring and Health Checks

### Service Health

- **FastAPI**: http://localhost:8000/health
- **PostgreSQL**: Built-in health check in Docker Compose
- **Redis**: Built-in health check in Docker Compose

### Celery Monitoring

Monitor background task processing:

```bash
# Check worker status
docker-compose exec worker celery -A celery_worker.celery_app inspect active

# View task results
docker-compose exec worker celery -A celery_worker.celery_app inspect stats
```

## 🔒 Security Considerations

- **Environment Variables**: Never commit API keys to version control
- **Database**: Use strong passwords in production
- **Network**: Configure firewall rules appropriately
- **CORS**: Adjust CORS settings for production environments
- **Rate Limiting**: Consider implementing rate limiting for production use

## 🚀 Production Deployment

### Environment Variables

Ensure all required environment variables are set in your production environment:

```bash
# Required for production
DEBUG=false
LOG_LEVEL=WARNING
DATABASE_URL=postgresql+asyncpg://user:password@host:5432/dbname
REDIS_URL=redis://host:6379/0
```

### Scaling

- **Web Service**: Scale horizontally behind a load balancer
- **Workers**: Scale Celery workers based on queue depth
- **Database**: Consider read replicas for high-traffic scenarios
- **Redis**: Use Redis Cluster for high availability

### Monitoring

- **Application Metrics**: Implement Prometheus metrics
- **Logging**: Centralized logging with ELK stack or similar
- **Alerting**: Set up alerts for failed tasks and service health

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For issues and questions:
- Check the API documentation at `/docs`
- Review the logs: `docker-compose logs -f`
- Ensure all environment variables are properly configured
- Verify database and Redis connectivity

---

**Built with ❤️ using FastAPI, Celery, and modern Python practices**
