# CDPH Future Disease Surveillance System (FDSS)

A comprehensive web-based disease surveillance system for the California Department of Public Health (CDPH) with real-time tracking, predictive analytics, case management, and data visualization capabilities.

## Features

- **Real-time Disease Tracking**: Monitor disease cases, outbreaks, and trends with automated alerts
- **Case Management**: Complete case and patient management with contact tracing workflows
- **Predictive Analytics**: Machine learning models for outbreak prediction and risk assessment
- **Data Visualization**: Interactive dashboards, charts, and geographic heat maps
- **Data Ingestion**: CSV/Excel imports and external API integrations
- **Reporting**: Automated PDF/Excel report generation with scheduling
- **HIPAA Compliant**: Field-level encryption, audit logging, and secure authentication

## Technology Stack

- **Backend**: Python 3.11+, Django 5.0+, Django REST Framework
- **Database**: PostgreSQL 15+ with PostGIS extension
- **Cache/Queue**: Redis 7+, Celery 5+
- **Real-time**: Django Channels (WebSockets)
- **Frontend**: Django Templates, HTMX, Alpine.js
- **ML/Analytics**: scikit-learn, pandas, Prophet, MLflow
- **Visualization**: Plotly.js, Chart.js, Leaflet.js
- **Deployment**: Docker, Docker Compose

## Project Structure

```
fdss/
├── apps/                   # Django applications
│   ├── accounts/          # User authentication & RBAC
│   ├── surveillance/      # Disease tracking core
│   ├── cases/             # Case management
│   ├── alerts/            # Alert & notification system
│   ├── analytics/         # ML & predictive models
│   ├── visualization/     # Dashboards & charts
│   ├── data_ingestion/    # CSV/Excel import
│   ├── integrations/      # External APIs
│   └── reporting/         # Report generation
├── fdss_project/          # Django project configuration
│   └── settings/          # Multi-environment settings
├── frontend/              # Templates and static files
├── docker/                # Docker configuration
├── ml_artifacts/          # ML models and artifacts
├── requirements/          # Python dependencies
└── scripts/               # Utility scripts
```

## Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 15+ with PostGIS extension
- Redis 7+
- Docker and Docker Compose (for containerized setup)

### Local Development Setup

1. **Clone the repository**
```bash
cd "C:\Users\Bhanu\Desktop\Project Work\fdss"
```

2. **Activate the conda environment**
```bash
conda activate fdss
```

3. **Install dependencies**
```bash
pip install -r requirements/development.txt
```

4. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. **Run database migrations**
```bash
python manage.py makemigrations
python manage.py migrate
```

6. **Create a superuser**
```bash
python manage.py createsuperuser
```

7. **Run the development server**
```bash
python manage.py runserver
```

Visit http://localhost:8000 to access the application.

### Docker Setup

1. **Build and start all services**
```bash
docker-compose up -d
```

2. **Run migrations**
```bash
docker-compose exec web python manage.py migrate
```

3. **Create superuser**
```bash
docker-compose exec web python manage.py createsuperuser
```

4. **Access the application**
- Web App: http://localhost:8000
- Admin: http://localhost:8000/admin
- API Docs: http://localhost:8000/api/docs
- Flower (Celery): http://localhost:5555
- MLflow: http://localhost:5000

### Services

The Docker setup includes:
- **web**: Django application server
- **db**: PostgreSQL with PostGIS
- **redis**: Redis cache and message broker
- **celery_worker**: Background task processor
- **celery_beat**: Scheduled task scheduler
- **nginx**: Reverse proxy
- **flower**: Celery monitoring dashboard
- **mlflow**: ML experiment tracking

## Development Workflow

### Creating Database Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### Running Tests

```bash
pytest
pytest --cov=apps  # With coverage
```

### Code Quality

```bash
black .                    # Format code
flake8                     # Lint code
isort .                    # Sort imports
mypy apps/                 # Type checking
```

### Starting Celery Workers

```bash
celery -A fdss_project worker -l info
celery -A fdss_project beat -l info  # Scheduler
```

## API Documentation

API documentation is available at `/api/docs` (Swagger UI) and `/api/redoc` (ReDoc) when the server is running.

## Core Modules

### Accounts
- User authentication with MFA
- Role-based access control (RBAC)
- Organization management
- Audit logging

### Surveillance
- Disease definitions and tracking
- Case reporting and management
- Outbreak detection and monitoring
- Surveillance data aggregation

### Cases
- Patient management (encrypted PHI)
- Contact tracing workflows
- Case follow-up tracking
- Lab result integration

### Alerts
- Configurable alert rules
- Real-time notifications (email, SMS, in-app)
- Alert acknowledgment and resolution
- WebSocket-based real-time updates

### Analytics
- ML model registry
- Outbreak prediction
- Time-series forecasting
- Risk classification
- Anomaly detection

### Visualization
- Interactive dashboards
- Geographic heat maps
- Epidemiological charts
- Custom visualization builder

### Data Ingestion
- CSV/Excel file uploads
- Data validation and mapping
- Async processing with progress tracking
- Import history and error reporting

### Reporting
- PDF/Excel report generation
- Scheduled reports
- Email distribution
- Custom report templates

## Security & Compliance

- **HIPAA Compliant**: Field-level encryption for PHI
- **Audit Logging**: Complete audit trail for all data access
- **Authentication**: Multi-factor authentication (MFA)
- **Authorization**: Role-based access control (RBAC)
- **Session Management**: 15-minute timeout for compliance
- **Encryption**: TLS 1.3 for transmission, AES for storage
- **Security Headers**: CSP, HSTS, X-Frame-Options, etc.

## Environment Variables

Key environment variables (see `.env.example` for complete list):

- `FDSS_ENVIRONMENT`: development, testing, or production
- `SECRET_KEY`: Django secret key
- `DB_NAME`, `DB_USER`, `DB_PASSWORD`: Database credentials
- `REDIS_HOST`, `REDIS_PORT`: Redis configuration
- `EMAIL_HOST`, `EMAIL_PORT`: Email settings
- `SENTRY_DSN`: Error tracking

## Contributing

1. Create a feature branch
2. Make your changes
3. Run tests and code quality checks
4. Submit a pull request

## License

Proprietary - California Department of Public Health

## Support

For issues and questions, please contact the development team.

## Timeline

- **MVP** (Week 7): Basic case management + surveillance
- **Beta** (Week 14): With ML and reporting
- **Production** (Week 18): Fully tested and deployed

## Success Metrics

### Technical Metrics
- API response time < 200ms (95th percentile)
- Page load time < 2 seconds
- Test coverage > 80%
- 99.9% uptime

### Business Metrics
- Time to report new case < 5 minutes
- Alert notification delivery < 30 seconds
- Contact tracing completion rate > 90%
- Outbreak detection accuracy > 85%
