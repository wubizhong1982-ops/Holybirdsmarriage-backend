# Holy Marriage Backend - AI Agent Project Summary

## 🎯 Project Overview

**Holy Marriage Backend** is a modern Django-based web application with a comprehensive user management system, CMS functionality, and business logic. The project is fully containerized using Docker and includes PostgreSQL, Redis, Celery, and Wagtail CMS.

## 🏗️ Architecture & Technology Stack

### Core Technologies
- **Backend Framework**: Django 5.2.6
- **Database**: PostgreSQL 17
- **Cache & Task Queue**: Redis 6 + Celery 5.5.3
- **CMS**: Wagtail (for content management)
- **Authentication**: django-allauth with custom admin approval system
- **API**: Django REST Framework with OpenAPI documentation
- **Containerization**: Docker + Docker Compose
- **Development**: Hot reload support, comprehensive testing

### Project Structure
```
holy_marriage_backend/
├── config/                    # Django configuration
│   ├── settings/             # Environment-specific settings
│   ├── api_router.py         # API routing configuration
│   └── urls.py              # Main URL configuration
├── holy_marriage_backend/    # Main application directory
│   ├── users/               # User management app
│   ├── business/            # Business logic app (employees)
│   ├── pages/               # Wagtail CMS pages
│   ├── contrib/             # Contrib modules
│   ├── static/              # Static files (CSS, JS, images)
│   └── templates/           # HTML templates
├── compose/                 # Docker configurations
│   ├── local/              # Local development setup
│   └── production/         # Production setup
├── database/               # Database scripts and data
└── docker-compose.*.yml    # Docker Compose files
```

## 🔐 User Management System

### Custom User Model
- **Email-based authentication** (no username)
- **Admin approval required** for login (`is_admin_approved` field)
- **Custom authentication backend** that enforces admin approval
- **Automatic staff permission** when approved by admin

### Key Features
1. **Registration Flow**: Users register with email/password, but cannot login until admin approval
2. **Admin Approval**: Administrators can approve/reject users in Django admin
3. **Permission Management**: Approved users automatically get staff permissions
4. **No Email Verification**: System relies entirely on admin approval instead of email verification

### User Model Fields
```python
class User(AbstractUser):
    email = EmailField(unique=True)           # Primary identifier
    name = CharField(blank=True)              # Display name
    is_admin_approved = BooleanField(default=False)  # Admin approval status
    created_at = DateTimeField(auto_now_add=True)
    updated_at = DateTimeField(auto_now=True)
    # Removed: username, first_name, last_name
```

## 📊 Business Logic

### Employees Model
- **UUID primary key** for security
- **Role-based system** (admin/staff)
- **Legacy database integration** (unmanaged model)
- **Full CRUD API** through DRF

### Database Integration
- **PostgreSQL** with comprehensive schema
- **Legacy data support** through unmanaged models
- **Migration system** for schema updates

## 🎨 Content Management (Wagtail CMS)

### Page Types
1. **HomePage**: Hero sections with title, subtitle, image, and rich content
2. **ActivityPage**: Event management with date, location, description, and galleries
3. **StaticPage**: Flexible content with stream fields for various content blocks
4. **ContentModule**: Reusable content blocks for consistent design

### CMS Features
- **Rich text editing** with Wagtail's editor
- **Image management** with automatic optimization
- **Document handling** for file uploads
- **Stream fields** for flexible content layouts
- **SEO-friendly URLs** with slug-based routing

## 🔌 API Structure

### API Endpoints
- **Users API**: `/api/users/` - User management and authentication
- **Business API**: `/api/business/employees/` - Employee data management
- **Pages API**: `/api/pages/` - CMS content access
  - `/api/pages/homepage/` - Homepage content
  - `/api/pages/activities/` - Activity pages
  - `/api/pages/static-pages/` - Static content
  - `/api/pages/content-modules/` - Reusable content blocks

### API Features
- **OpenAPI documentation** at `/api/docs/`
- **Token authentication** for API access
- **CORS support** for frontend integration
- **Comprehensive serializers** for all models

## 🐳 Docker Development Environment

### ⚠️ CRITICAL: Docker-Only Development
**This project MUST be run in Docker containers. Do NOT attempt to install dependencies locally or run the project outside of Docker.**

### Services
1. **Django App** (Port 8000) - Main application with hot reload
2. **PostgreSQL** (Port 5434) - Database with persistent volumes
3. **Redis** (Port 6379) - Cache and Celery broker
4. **Celery Worker** - Background task processing
5. **Celery Beat** - Scheduled task management
6. **Flower** (Port 5555) - Celery monitoring dashboard
7. **Mailpit** (Port 8025) - Email testing interface

### Development Commands
```bash
# Start all services
docker-compose -f docker-compose.local.yml up -d

# Stop all services
docker-compose -f docker-compose.local.yml down

# Run Django commands
docker-compose -f docker-compose.local.yml exec django python manage.py migrate
docker-compose -f docker-compose.local.yml exec django python manage.py createsuperuser

# View logs
docker-compose -f docker-compose.local.yml logs django
```

## 🧪 Testing & Quality Assurance

### Test Structure
- **Comprehensive test suite** with pytest
- **Factory Boy** for test data generation
- **Coverage reporting** with django-coverage-plugin
- **Type checking** with mypy
- **Code formatting** with Ruff and djLint

### Test Commands (Docker)
```bash
# Run all tests
docker-compose -f docker-compose.local.yml exec django python -m pytest

# Run specific test module
docker-compose -f docker-compose.local.yml exec django python -m pytest holy_marriage_backend/users/tests/

# Run with coverage
docker-compose -f docker-compose.local.yml exec django python -m pytest --cov=holy_marriage_backend
```

## 🔧 Configuration Management

### Environment Settings
- **Base settings** in `config/settings/base.py`
- **Local development** in `config/settings/local.py`
- **Production** in `config/settings/production.py`
- **Environment variables** in `.envs/` directory

### Key Configuration
- **Database**: PostgreSQL with connection pooling
- **Cache**: Redis for session and Celery
- **Email**: Mailpit for development, configurable for production
- **Static Files**: WhiteNoise for serving static content
- **Security**: CSRF protection, secure cookies, CORS configuration

## 🚀 Deployment & Production

### Production Features
- **Nginx** reverse proxy with static file serving
- **Gunicorn** WSGI server
- **Traefik** load balancer and SSL termination
- **Database backups** with automated scripts
- **Health checks** and monitoring

### Production Commands
```bash
# Production deployment
docker-compose -f docker-compose.production.yml up -d

# Database backup
docker-compose -f docker-compose.production.yml exec postgres /backup

# Database restore
docker-compose -f docker-compose.production.yml exec postgres /restore
```

## 📝 Development Workflow

### 1. Setup
```bash
# Clone repository
git clone <repository-url>
cd holy_marriage_backend

# Start development environment
docker-compose -f docker-compose.local.yml up -d

# Run migrations
docker-compose -f docker-compose.local.yml exec django python manage.py migrate

# Create superuser
docker-compose -f docker-compose.local.yml exec django python manage.py createsuperuser
```

### 2. Development
- **Hot reload** enabled - code changes reflect immediately
- **Database persistence** - data survives container restarts
- **Email testing** - use Mailpit at http://localhost:8025
- **API testing** - use Swagger UI at http://localhost:8000/api/docs/

### 3. Testing
- **All tests run in Docker** - never run locally
- **Database isolation** - each test gets clean database
- **Coverage reporting** - comprehensive test coverage tracking

## 🔍 Key Files to Understand

### Core Application Files
- `holy_marriage_backend/users/models.py` - User model and authentication
- `holy_marriage_backend/users/admin.py` - Admin interface customization
- `holy_marriage_backend/users/backends.py` - Custom authentication backend
- `holy_marriage_backend/users/adapters.py` - Registration flow customization
- `config/settings/base.py` - Main configuration
- `config/api_router.py` - API routing

### CMS Files
- `holy_marriage_backend/pages/models.py` - Wagtail page models
- `holy_marriage_backend/pages/views.py` - Page views and API endpoints

### Business Logic
- `holy_marriage_backend/business/models.py` - Employee model
- `holy_marriage_backend/business/views.py` - Business API views

### Docker Configuration
- `docker-compose.local.yml` - Development environment
- `compose/local/django/Dockerfile` - Django container setup
- `compose/production/` - Production configurations

## 🎯 Project Purpose

This is a **marriage/relationship counseling platform** backend that provides:
- **User management** with admin approval workflow
- **Content management** for articles, activities, and static pages
- **Employee management** for staff and administrators
- **API endpoints** for frontend applications
- **Comprehensive admin interface** for content and user management

## ⚠️ Important Notes for AI Agents

1. **Docker-Only Development**: Never attempt to run this project outside Docker
2. **Admin Approval Required**: New users cannot login until admin approval
3. **Email Authentication**: Uses email as primary identifier, not username
4. **Wagtail CMS**: Content management through Wagtail admin interface
5. **Comprehensive Testing**: All development and testing must be done in Docker
6. **Production Ready**: Full production deployment configuration included
7. **API-First Design**: RESTful APIs for all major functionality
8. **Security Focused**: Custom authentication, admin approval, and secure defaults

## 🔗 Access Points

- **Main Application**: http://localhost:8000
- **Django Admin**: http://localhost:8000/admin/ (globalyy2020@gmail.com / admin123)
- **Wagtail CMS**: http://localhost:8000/cms/
- **API Documentation**: http://localhost:8000/api/docs/
- **Celery Monitoring**: http://localhost:5555
- **Email Testing**: http://localhost:8025

## 📋 Quick Start Commands

```bash
# Start development environment
docker-compose -f docker-compose.local.yml up -d

# Check service status
docker-compose -f docker-compose.local.yml ps

# Run migrations
docker-compose -f docker-compose.local.yml exec django python manage.py migrate

# Create admin user
docker-compose -f docker-compose.local.yml exec django python manage.py createsuperuser

# Run tests
docker-compose -f docker-compose.local.yml exec django python -m pytest

# Stop all services
docker-compose -f docker-compose.local.yml down
```

## 🗄️ Database Schema

The project uses a comprehensive PostgreSQL schema with:
- **Users table**: Custom user model with admin approval
- **Employees table**: Legacy employee data (unmanaged model)
- **Wagtail tables**: CMS pages, images, documents
- **Django tables**: Standard Django framework tables
- **Custom tables**: Business-specific data structures

## 🔄 Admin Approval Workflow

1. **User Registration**: User signs up with email/password
2. **Account Creation**: User account created with `is_admin_approved=False`
3. **Admin Review**: Admin reviews pending users in Django admin
4. **Approval/Rejection**: Admin approves (sets `is_admin_approved=True` and `is_staff=True`) or rejects
5. **Login Access**: Only approved users can login to the system

This workflow ensures controlled access to the platform and maintains security through manual admin verification.

# Holy Marriage Backend - AI Agent Prompt

## 🚨 MANDATORY: Read `agent_readme.md` First

Before ANY task, you MUST read the complete project documentation in `agent_readme.md`.

## ⚠️ Critical Rules
- **Docker-only development** - NEVER run locally
- **Admin approval required** - Users need `is_admin_approved=True` to login
- **Email authentication** - No username, email is primary identifier

## 🔧 Essential Commands
```bash
# Start environment
docker-compose -f docker-compose.local.yml up -d

# Django commands
docker-compose -f docker-compose.local.yml exec django python manage.py <command>

# Run tests
docker-compose -f docker-compose.local.yml exec django python -m pytest
```

## 🎯 Project Context
Django 5.2.6 marriage counseling platform with:
- Custom user management (admin approval workflow)
- Wagtail CMS for content
- PostgreSQL + Redis + Celery
- RESTful APIs

## 📖 Documentation
**MUST READ**: `agent_readme.md` - Complete project guide

---
**Remember**: docker is running already