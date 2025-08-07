# TripSync Backend

A collaborative trip planning application backend built with FastAPI, PostgreSQL, and modern Python practices.

## Features

- **User Authentication**: JWT-based authentication with access and refresh tokens
- **Trip Management**: Create, update, and manage trips with role-based permissions
- **Member Management**: Invite users and manage permissions (Owner, Admin, Member)
- **Future Features**: Itinerary planning, todo lists, packing lists, expense tracking

## Technology Stack

- **Python 3.12** - Latest stable Python version
- **FastAPI** - Modern, fast web framework with automatic API documentation
- **SQLAlchemy 2.0** - Modern ORM with async support
- **PostgreSQL** - Primary database with JSONB support
- **Redis** - Caching and session management
- **Alembic** - Database migrations
- **Pydantic V2** - Data validation and serialization
- **JWT** - Authentication tokens
- **Docker** - Containerization

## Getting Started

### Prerequisites

- Python 3.12+
- PostgreSQL 15+
- Redis 7+
- Docker and Docker Compose (recommended)

### Development Setup

1. **Clone the repository**
   ```bash
   cd tripsync-backend
   ```

2. **Environment Setup**
   ```bash
   # Copy environment template
   cp .env.example .env
   
   # Edit .env with your database credentials
   ```

3. **Using Docker (Recommended)**
   ```bash
   # Start all services
   docker-compose up -d
   
   # Run database migrations
   docker-compose --profile migration up migrate
   
   # View logs
   docker-compose logs -f api
   ```

4. **Manual Setup**
   ```bash
   # Create virtual environment (already created as .venv)
   # Activate virtual environment
   # On Windows Command Prompt:
   activate.cmd
   # Or on Windows PowerShell:
   .\activate.ps1
   # Or manually:
   .venv\Scripts\activate  # Windows
   source .venv/bin/activate  # Linux/Mac
   
   # Dependencies are already installed, but to reinstall:
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   pip install asyncpg pytest-cov pydantic-settings
   
   # Run database migrations
   alembic upgrade head
   
   # Start the development server
   uvicorn app.main:app --reload
   ```

### API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Database Migrations

```bash
# Create a new migration
alembic revision --autogenerate -m "Description of changes"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

### Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test categories
pytest -m auth
pytest -m trips
```

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/refresh` - Refresh access token
- `GET /api/v1/auth/me` - Get current user profile
- `PUT /api/v1/auth/profile` - Update user profile
- `POST /api/v1/auth/logout` - User logout

### Trip Management
- `GET /api/v1/trips/` - List user's trips
- `POST /api/v1/trips/` - Create new trip
- `GET /api/v1/trips/{trip_id}` - Get trip details
- `PUT /api/v1/trips/{trip_id}` - Update trip
- `DELETE /api/v1/trips/{trip_id}` - Delete trip

### Member Management
- `GET /api/v1/trips/{trip_id}/members` - List trip members
- `POST /api/v1/trips/{trip_id}/members/invite` - Invite user to trip
- `PUT /api/v1/trips/{trip_id}/members/{user_id}` - Update member role
- `DELETE /api/v1/trips/{trip_id}/members/{user_id}` - Remove member

## Project Structure

```
tripsync-backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application setup
│   ├── config.py              # Configuration settings
│   ├── database.py            # Database connection
│   ├── dependencies.py        # Common dependencies
│   ├── models/                # SQLAlchemy models
│   ├── schemas/               # Pydantic schemas
│   ├── api/                   # API route handlers
│   │   └── v1/
│   │       ├── auth.py
│   │       └── trips.py
│   ├── services/              # Business logic
│   ├── utils/                 # Utility functions
│   │   ├── security.py
│   │   └── validators.py
│   └── tests/                # Test files
├── alembic/                  # Database migrations
├── requirements.txt          # Python dependencies
├── requirements-dev.txt      # Development dependencies
├── .env.example             # Environment variables template
├── docker-compose.yml       # Docker setup
├── Dockerfile              # Container definition
└── README.md               # This file
```

## Environment Variables

```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/tripsync
TEST_DATABASE_URL=postgresql://user:password@localhost:5432/tripsync_test

# Redis
REDIS_URL=redis://localhost:6379/0

# JWT
JWT_SECRET_KEY=your-secret-key-here
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=15
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7

# Environment
ENVIRONMENT=development
DEBUG=True
```

## Security Features

- Password hashing with bcrypt
- JWT token authentication with expiration
- Role-based access control
- Input validation and sanitization
- SQL injection prevention via ORM
- CORS configuration

## Development Guidelines

- Follow PEP 8 coding standards
- Use type hints throughout the codebase
- Write comprehensive tests for all endpoints
- Document API endpoints with docstrings
- Use meaningful commit messages

## Contributing

1. Create a feature branch
2. Make your changes
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## License

This project is licensed under the MIT License.