# Finance Dashboard API

A modern finance management backend demonstrating clean architecture and practical API design with role-based access control.

## 🌟 What This Project Shows

- **Clean Architecture**: Separation of concerns with clear layers
- **Security First**: JWT auth, proper password hashing, role-based permissions  
- **Developer Experience**: Auto-generated docs, clear error messages
- **Scalability**: Pagination, filtering, soft deletes, efficient queries

## 🏗️ Project Structure

```
finance-dashboard-api/
├── main.py                 # Application entry point
├── config.py              # Configuration management
├── database.py            # Database setup
├── models/                # Database models
├── schemas/               # API validation
├── services/              # Business logic
├── routers/               # API endpoints
├── middleware/            # Security middleware
├── utils/                 # Helper functions
└── seed.py               # Database seeding
```

## 🚀 Getting Started

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Initialize Database
```bash
python seed.py
```

### 3. Start Server
```bash
python main.py
```

### 4. Access API
**API**: `http://localhost:8000`  
**Docs**: `http://localhost:8000/docs`

## 👤 Test Accounts

| Role | Username | Password | Permissions |
|-------|-----------|----------|-------------|
| Admin | `admin` | `Admin123!` | Full system control |
| Analyst | `analyst` | `Analyst123!` | Manage records, view analytics |
| Viewer | `viewer` | `Viewer123!` | Read-only access |

## 🔐 Security Features

- JWT token-based authentication
- Bcrypt password hashing
- Role-based access control
- Secure token expiration
- Protection against timing attacks

## 📊 Core Functionality

### Financial Records
- Create, read, update, delete (soft delete)
- Filter by type, category, date range
- Pagination for large datasets
- Search functionality

### Role-Based Access
| Feature | Viewer | Analyst | Admin |
|---------|---------|---------|--------|
| View Records | ✅ | ✅ | ✅ |
| Create Records | ❌ | ✅ | ✅ |
| Update Records | ❌ | ✅ | ✅ |
| Delete Records | ❌ | ❌ | ✅ |
| Analytics | Basic | Full | Full |
| User Management | ❌ | ❌ | ✅ |

### Dashboard Analytics
- Income/expense summaries
- Category breakdowns
- Monthly trends
- Recent activity

## 🛠️ Technology Stack

- **Framework**: FastAPI 0.115.0
- **Database**: SQLAlchemy 2.0 + SQLite
- **Authentication**: JWT + Bcrypt
- **Validation**: Pydantic v2
- **Documentation**: Auto-generated Swagger UI

## 📚 API Endpoints

### Authentication
- `POST /auth/login` - User login and token generation

### User Management (Admin only)
- `GET /users/me` - Current user info
- `GET /users/` - List users (paginated)
- `POST /users/` - Create user
- `GET /users/{id}` - Get user by ID
- `PATCH /users/{id}` - Update user

### Financial Records
- `GET /records/` - List records (filtered, paginated)
- `POST /records/` - Create record (Analyst+)
- `GET /records/{id}` - Get record by ID
- `PATCH /records/{id}` - Update record (Analyst+)
- `DELETE /records/{id}` - Delete record (Admin only)

### Dashboard Analytics
- `GET /dashboard/` - Complete dashboard (Analyst+)
- `GET /dashboard/summary` - Basic totals (All users)
- `GET /dashboard/categories` - Category breakdown (Analyst+)
- `GET /dashboard/trends` - Monthly trends (Analyst+)
- `GET /dashboard/recent` - Recent activity (All users)

## 🔧 Configuration

Create `.env` file for production:

```env
SECRET_KEY=your-production-secret-key
DATABASE_URL=sqlite:///./production.db
DEBUG=false
ACCESS_TOKEN_EXPIRE_MINUTES=1440
RATE_LIMIT_PER_MINUTE=60
```

## 📈 Usage Examples

### Login
```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "Admin123!"}'
```

### Create Record
```bash
curl -X POST "http://localhost:8000/records/" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"amount": 1000.00, "type": "income", "category": "salary", "date": "2024-01-15"}'
```

## 🚀 Production Deployment

### Security Considerations
- Use HTTPS in production
- Configure proper CORS origins
- Set up rate limiting
- Use production database (PostgreSQL recommended)
- Monitor application health

### Database Migration
Switch to PostgreSQL for production by updating `DATABASE_URL` in `.env`.

---

