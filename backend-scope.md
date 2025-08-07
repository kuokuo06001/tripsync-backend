# TripSync Backend Scope Document

## Project Overview

TripSync is a collaborative trip planning application that enables groups to organize, plan, and manage travel itineraries together. The backend will serve as the API layer supporting a React-based frontend with real-time collaboration features.

## Technology Stack

### Core Framework
- **Python 3.12** - Latest stable Python version
- **FastAPI** - Modern, fast web framework with automatic API documentation
- **Uvicorn** - ASGI server for high-performance async operations

### Database Solution Recommendation

**Primary Database: PostgreSQL**

**Rationale:**
- **Relational Structure**: Trip data has clear relationships (users, trips, itineraries, expenses)
- **ACID Compliance**: Critical for financial data (expenses, settlements)
- **JSON Support**: Native JSONB for flexible data storage (user preferences, metadata)
- **Scalability**: Excellent performance with proper indexing
- **Full-text Search**: Built-in search capabilities for locations and activities

**Alternative Considerations:**
- MongoDB could work for rapid prototyping but lacks ACID guarantees for financial transactions
- SQLite for development/testing environments

### Additional Technologies
- **SQLAlchemy 2.0** - Modern ORM with async support
- **Alembic** - Database migrations
- **Pydantic V2** - Data validation and serialization
- **Redis** - Caching and session management
- **JWT** - Authentication tokens
- **Pytest** - Testing framework
- **Docker** - Containerization

## Database Schema Design

### Core Tables

#### Users
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(255) NOT NULL,
    avatar_url VARCHAR(500),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    is_active BOOLEAN DEFAULT TRUE,
    email_verified BOOLEAN DEFAULT FALSE
);
```

#### Trips
```sql
CREATE TABLE trips (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    destination VARCHAR(255) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    created_by UUID NOT NULL REFERENCES users(id),
    currency_code VARCHAR(3) DEFAULT 'USD',
    budget DECIMAL(12,2),
    status VARCHAR(20) DEFAULT 'planning' CHECK (status IN ('planning', 'active', 'completed')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

#### Trip Members
```sql
CREATE TABLE trip_members (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    trip_id UUID NOT NULL REFERENCES trips(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id),
    role VARCHAR(20) DEFAULT 'member' CHECK (role IN ('owner', 'admin', 'member')),
    joined_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(trip_id, user_id)
);
```

#### Itinerary Items
```sql
CREATE TABLE itinerary_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    trip_id UUID NOT NULL REFERENCES trips(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    start_time TIMESTAMP WITH TIME ZONE NOT NULL,
    end_time TIMESTAMP WITH TIME ZONE,
    location_data JSONB, -- {latitude, longitude, address, place_id}
    category VARCHAR(50) DEFAULT 'other' CHECK (category IN ('attraction', 'restaurant', 'accommodation', 'transport', 'activity', 'other')),
    order_index INTEGER NOT NULL,
    created_by UUID NOT NULL REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

#### Todo Items
```sql
CREATE TABLE todo_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    trip_id UUID NOT NULL REFERENCES trips(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    assigned_to UUID REFERENCES users(id),
    completed BOOLEAN DEFAULT FALSE,
    due_date DATE,
    created_by UUID NOT NULL REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    completed_at TIMESTAMP WITH TIME ZONE
);
```

#### Packing Items
```sql
CREATE TABLE packing_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    trip_id UUID NOT NULL REFERENCES trips(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    category VARCHAR(100) NOT NULL,
    quantity INTEGER DEFAULT 1,
    assigned_to UUID REFERENCES users(id),
    packed BOOLEAN DEFAULT FALSE,
    created_by UUID NOT NULL REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

#### Expenses
```sql
CREATE TABLE expenses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    trip_id UUID NOT NULL REFERENCES trips(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    amount DECIMAL(12,2) NOT NULL,
    currency_code VARCHAR(3) NOT NULL,
    category VARCHAR(50) DEFAULT 'other' CHECK (category IN ('food', 'transport', 'accommodation', 'activity', 'shopping', 'other')),
    paid_by UUID NOT NULL REFERENCES users(id),
    split_type VARCHAR(20) DEFAULT 'equal' CHECK (split_type IN ('equal', 'exact', 'percentage')),
    receipt_url VARCHAR(500),
    location VARCHAR(255),
    expense_date DATE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

#### Expense Splits
```sql
CREATE TABLE expense_splits (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    expense_id UUID NOT NULL REFERENCES expenses(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id),
    amount DECIMAL(12,2) NOT NULL,
    percentage DECIMAL(5,2),
    settled BOOLEAN DEFAULT FALSE,
    settled_at TIMESTAMP WITH TIME ZONE,
    UNIQUE(expense_id, user_id)
);
```

#### Settlements
```sql
CREATE TABLE settlements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    trip_id UUID NOT NULL REFERENCES trips(id) ON DELETE CASCADE,
    from_user_id UUID NOT NULL REFERENCES users(id),
    to_user_id UUID NOT NULL REFERENCES users(id),
    amount DECIMAL(12,2) NOT NULL,
    currency_code VARCHAR(3) NOT NULL,
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'completed', 'cancelled')),
    note TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    settled_at TIMESTAMP WITH TIME ZONE
);
```

### Indexes for Performance
```sql
-- User lookups
CREATE INDEX idx_users_email ON users(email);

-- Trip queries
CREATE INDEX idx_trips_created_by ON trips(created_by);
CREATE INDEX idx_trips_status ON trips(status);
CREATE INDEX idx_trip_members_user_id ON trip_members(user_id);
CREATE INDEX idx_trip_members_trip_id ON trip_members(trip_id);

-- Itinerary queries
CREATE INDEX idx_itinerary_items_trip_id ON itinerary_items(trip_id);
CREATE INDEX idx_itinerary_items_start_time ON itinerary_items(start_time);

-- Todo and packing items
CREATE INDEX idx_todo_items_trip_id ON todo_items(trip_id);
CREATE INDEX idx_todo_items_assigned_to ON todo_items(assigned_to);
CREATE INDEX idx_packing_items_trip_id ON packing_items(trip_id);

-- Expense queries
CREATE INDEX idx_expenses_trip_id ON expenses(trip_id);
CREATE INDEX idx_expenses_paid_by ON expenses(paid_by);
CREATE INDEX idx_expense_splits_user_id ON expense_splits(user_id);
CREATE INDEX idx_settlements_trip_id ON settlements(trip_id);
```

## API Endpoint Design

### Authentication Endpoints
```
POST   /api/v1/auth/register          # User registration
POST   /api/v1/auth/login             # User login
POST   /api/v1/auth/logout            # User logout
POST   /api/v1/auth/refresh           # Refresh access token
GET    /api/v1/auth/me                # Get current user info
PUT    /api/v1/auth/profile           # Update user profile
POST   /api/v1/auth/forgot-password   # Password reset request
POST   /api/v1/auth/reset-password    # Password reset confirmation
```

### Trip Management Endpoints
```
GET    /api/v1/trips                  # List user's trips
POST   /api/v1/trips                  # Create new trip
GET    /api/v1/trips/{trip_id}        # Get trip details
PUT    /api/v1/trips/{trip_id}        # Update trip
DELETE /api/v1/trips/{trip_id}        # Delete trip
```

### Trip Member Management
```
GET    /api/v1/trips/{trip_id}/members           # List trip members
POST   /api/v1/trips/{trip_id}/members/invite    # Invite user to trip
PUT    /api/v1/trips/{trip_id}/members/{user_id} # Update member role
DELETE /api/v1/trips/{trip_id}/members/{user_id} # Remove member
```

### Itinerary Endpoints
```
GET    /api/v1/trips/{trip_id}/itinerary         # Get trip itinerary
POST   /api/v1/trips/{trip_id}/itinerary         # Add itinerary item
PUT    /api/v1/trips/{trip_id}/itinerary/{item_id} # Update item
DELETE /api/v1/trips/{trip_id}/itinerary/{item_id} # Delete item
PUT    /api/v1/trips/{trip_id}/itinerary/reorder   # Reorder items
```

### Todo List Endpoints
```
GET    /api/v1/trips/{trip_id}/todos             # List todos
POST   /api/v1/trips/{trip_id}/todos             # Create todo
PUT    /api/v1/trips/{trip_id}/todos/{todo_id}   # Update todo
DELETE /api/v1/trips/{trip_id}/todos/{todo_id}   # Delete todo
```

### Packing List Endpoints
```
GET    /api/v1/trips/{trip_id}/packing           # List packing items
POST   /api/v1/trips/{trip_id}/packing           # Add packing item
PUT    /api/v1/trips/{trip_id}/packing/{item_id} # Update item
DELETE /api/v1/trips/{trip_id}/packing/{item_id} # Delete item
```

### Expense Management Endpoints
```
GET    /api/v1/trips/{trip_id}/expenses          # List expenses
POST   /api/v1/trips/{trip_id}/expenses          # Add expense
PUT    /api/v1/trips/{trip_id}/expenses/{expense_id} # Update expense
DELETE /api/v1/trips/{trip_id}/expenses/{expense_id} # Delete expense
GET    /api/v1/trips/{trip_id}/expenses/report   # Expense report
POST   /api/v1/trips/{trip_id}/settlements       # Create settlement
PUT    /api/v1/trips/{trip_id}/settlements/{settlement_id} # Update settlement
```

### File Upload Endpoints
```
POST   /api/v1/upload/avatar           # Upload user avatar
POST   /api/v1/upload/receipt          # Upload expense receipt
```

## Data Models (Pydantic Schemas)

### Request/Response Models
```python
# User Models
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: UUID
    name: str
    email: str
    avatar_url: Optional[str] = None
    created_at: datetime

# Trip Models
class TripCreate(BaseModel):
    name: str
    description: Optional[str] = None
    destination: str
    start_date: date
    end_date: date
    currency_code: str = "USD"
    budget: Optional[Decimal] = None

class TripResponse(BaseModel):
    id: UUID
    name: str
    description: Optional[str]
    destination: str
    start_date: date
    end_date: date
    status: TripStatus
    currency_code: str
    budget: Optional[Decimal]
    created_by: UUID
    members: List[TripMemberResponse]
    created_at: datetime

# Itinerary Models
class ItineraryItemCreate(BaseModel):
    title: str
    description: Optional[str] = None
    start_time: datetime
    end_time: Optional[datetime] = None
    location: Optional[LocationData] = None
    category: ItemCategory
    order_index: int

class ItineraryItemResponse(BaseModel):
    id: UUID
    title: str
    description: Optional[str]
    start_time: datetime
    end_time: Optional[datetime]
    location: Optional[LocationData]
    category: ItemCategory
    order_index: int
    created_by: UUID
    created_at: datetime
```

## Authentication & Authorization

### JWT Token Strategy
- **Access Tokens**: 15-minute expiry, contains user ID and basic claims
- **Refresh Tokens**: 7-day expiry, stored in database for revocation
- **Token Rotation**: New refresh token issued on each refresh

### Authorization Levels
1. **Trip Owner**: Full access to all trip features
2. **Trip Admin**: Can manage itinerary, todos, packing, expenses
3. **Trip Member**: Can view and add items, limited edit permissions
4. **Public**: No access (all endpoints require authentication)

### Security Features
- Password hashing with bcrypt
- Rate limiting on authentication endpoints
- CORS configuration for frontend domain
- Input validation and sanitization
- SQL injection prevention via ORM

## Essential Features

### Core Functionality
1. **User Management**: Registration, login, profile management
2. **Trip Creation**: Basic trip information and member management
3. **Itinerary Planning**: Day-by-day activity scheduling with drag-drop
4. **Todo Lists**: Task management with assignments and due dates
5. **Packing Lists**: Categorized item tracking with assignments
6. **Expense Tracking**: Shared expense management with splitting

### Real-time Features (Future)
- WebSocket connections for live collaboration
- Real-time updates for itinerary changes
- Live expense calculations

### File Handling
- Avatar uploads with image resizing
- Receipt uploads for expenses
- File storage using cloud services (AWS S3/CloudFront)

## Project Setup & Structure

### Directory Structure
```
tripsync-backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application setup
│   ├── config.py              # Configuration settings
│   ├── database.py            # Database connection
│   ├── dependencies.py        # Common dependencies
│   ├── models/                # SQLAlchemy models
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── trip.py
│   │   ├── itinerary.py
│   │   ├── todo.py
│   │   ├── packing.py
│   │   └── expense.py
│   ├── schemas/               # Pydantic schemas
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── trip.py
│   │   ├── itinerary.py
│   │   ├── todo.py
│   │   ├── packing.py
│   │   └── expense.py
│   ├── api/                   # API route handlers
│   │   ├── __init__.py
│   │   ├── v1/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py
│   │   │   ├── trips.py
│   │   │   ├── itinerary.py
│   │   │   ├── todos.py
│   │   │   ├── packing.py
│   │   │   └── expenses.py
│   ├── services/              # Business logic
│   │   ├── __init__.py
│   │   ├── auth_service.py
│   │   ├── trip_service.py
│   │   ├── expense_service.py
│   │   └── file_service.py
│   ├── utils/                 # Utility functions
│   │   ├── __init__.py
│   │   ├── security.py
│   │   ├── email.py
│   │   └── validators.py
│   └── tests/                # Test files
│       ├── __init__.py
│       ├── conftest.py
│       ├── test_auth.py
│       ├── test_trips.py
│       └── test_expenses.py
├── alembic/                  # Database migrations
├── requirements.txt          # Python dependencies
├── requirements-dev.txt      # Development dependencies
├── .env.example             # Environment variables template
├── docker-compose.yml       # Docker setup
├── Dockerfile              # Container definition
└── README.md               # Setup instructions
```

### Environment Configuration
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

# File Storage
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=10485760  # 10MB

# Email (for future features)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# Environment
ENVIRONMENT=development
DEBUG=True
```

## Recommended Dependencies

### Core Dependencies
```txt
fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
alembic==1.13.1
psycopg2-binary==2.9.9
redis==5.0.1
pydantic[email]==2.5.0
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6
```

### Development Dependencies
```txt
pytest==7.4.3
pytest-asyncio==0.21.1
httpx==0.25.2
black==23.11.0
isort==5.12.0
flake8==6.1.0
mypy==1.7.1
pre-commit==3.6.0
```

## Testing Strategy

### Test Categories
1. **Unit Tests**: Individual function testing
2. **Integration Tests**: API endpoint testing
3. **Database Tests**: Model and query testing
4. **Authentication Tests**: Security feature testing

### Test Coverage Goals
- Minimum 80% code coverage
- 100% coverage for authentication and payment logic
- End-to-end API testing for all endpoints

### Testing Tools
- **Pytest**: Test framework with async support
- **HTTPX**: Async HTTP client for API testing
- **Factory Boy**: Test data generation
- **TestContainers**: Database testing with Docker

## Deployment Considerations

### Development Environment
- Local PostgreSQL instance
- Redis for development
- Hot reload with uvicorn
- Debug logging enabled

### Production Environment
- **Containerization**: Docker with multi-stage builds
- **Database**: Managed PostgreSQL (AWS RDS, Google Cloud SQL)
- **Caching**: Redis cluster for session storage
- **Load Balancing**: Multiple FastAPI instances behind load balancer
- **Monitoring**: Structured logging with correlation IDs

### CI/CD Pipeline
1. **Code Quality**: Black, isort, flake8, mypy
2. **Testing**: Full test suite with coverage reporting
3. **Security**: Dependency vulnerability scanning
4. **Deployment**: Automated deployment to staging/production

### Performance Considerations
- Database connection pooling
- Redis caching for frequently accessed data
- Async/await for all I/O operations
- Database query optimization with proper indexes
- API response pagination for large datasets

## Security Best Practices

### Data Protection
- Input validation on all endpoints
- SQL injection prevention via ORM
- XSS prevention through proper serialization
- CORS configuration for frontend domain only

### Authentication Security
- Strong password requirements
- Account lockout after failed attempts
- JWT token expiration and rotation
- Secure password reset flow

### Infrastructure Security
- Environment variable configuration
- Secrets management for production
- HTTPS enforcement
- Database access restrictions

## Future Enhancements

### Phase 2 Features
- Real-time collaboration with WebSockets
- Email notifications for trip updates
- Mobile push notifications
- Advanced expense splitting algorithms

### Phase 3 Features
- Integration with booking platforms
- Map integration for location services
- Photo sharing and trip albums
- Trip template marketplace

### Scalability Preparations
- Database read replicas
- Microservice architecture consideration
- Event-driven architecture with message queues
- API versioning strategy

## Conclusion

This backend scope provides a comprehensive foundation for the TripSync application, focusing on:

1. **Scalable Architecture**: Modern FastAPI with async support
2. **Robust Data Model**: PostgreSQL with proper relationships and constraints
3. **Security First**: JWT authentication with proper authorization
4. **Developer Experience**: Clear project structure and comprehensive testing
5. **Production Ready**: Docker containerization and deployment considerations

The recommended technology stack balances development speed with production reliability, while the database design ensures data consistency and performance. The API design follows RESTful principles and provides all necessary endpoints for the frontend functionality.