# AvatarKit API

AI-powered avatar generation service backend for OpenClaw.

## Features

- **User Authentication**: JWT-based auth with register/login/refresh
- **Avatar Management**: Create, update, delete avatars with reference images
- **AI Generation**:
  - Image generation via FAL AI
  - Voice generation via ElevenLabs
  - Video generation (coming soon)
- **Quota Management**: Redis-based monthly quota tracking
- **Cloud Storage**: Cloudflare R2 for file storage

## Tech Stack

- FastAPI + Python 3.11
- PostgreSQL + SQLAlchemy (async)
- Redis (quota caching)
- Docker + Docker Compose
- Cloudflare R2 (S3-compatible storage)

## Quick Start

```bash
# Copy environment variables
cp .env.example .env
# Edit .env with your API keys

# Start services
docker-compose up -d

# API will be available at http://localhost:8000
# Docs at http://localhost:8000/docs
```

## API Endpoints

### Auth
- `POST /api/v1/auth/register` - Register
- `POST /api/v1/auth/login` - Login
- `POST /api/v1/auth/refresh` - Refresh token

### Avatars
- `POST /api/v1/avatars` - Create avatar
- `GET /api/v1/avatars` - List avatars
- `GET /api/v1/avatars/{id}` - Get avatar
- `PUT /api/v1/avatars/{id}` - Update avatar
- `DELETE /api/v1/avatars/{id}` - Delete avatar
- `POST /api/v1/avatars/{id}/reference` - Upload reference image

### Generate
- `POST /api/v1/generate/image` - Generate scene image
- `POST /api/v1/generate/voice` - Generate voice
- `POST /api/v1/generate/video` - Generate video

### Billing
- `GET /api/v1/quota` - Get quota status
- `POST /api/v1/billing/upgrade` - Upgrade plan
- `POST /api/v1/billing/webhook` - Stripe webhook

## Development

```bash
# Run tests
docker-compose exec api pytest

# Database migrations
docker-compose exec api alembic revision --autogenerate -m "message"
docker-compose exec api alembic upgrade head
```

## Plans

| Plan | Images | Voice | Videos | Price |
|------|--------|-------|--------|-------|
| Free | 10/mo | 60s/mo | 0 | ¥0 |
| Lite | 100/mo | 600s/mo | 5/mo | ¥19/mo |
| Pro | 500/mo | Unlimited | 20/mo | ¥49/mo |
