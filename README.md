# ITSM Ticket Reporting Service

Flask-based backend service for ITSM ticket processing, SLA tracking, and reporting. Acts as an integration layer between monitoring systems (Prometheus/Alertmanager/Pushgateway) and ITSM platforms.

## Features

- ✅ **Ticket Data Ingestion** - REST API for receiving and storing ticket data
- ✅ **Ticket Status Processing** - Classify and track tickets by status, priority, and SLA state
- ✅ **Report Generation** - Generate summary, SLA, service, and system reports
- ✅ **ITSM Integration** - Pull tickets from ServiceNow, Jira, and other ITSM platforms
- ✅ **RESTful API** - Well-documented API with Swagger/OpenAPI support
- ✅ **Modular Architecture** - Clean separation of models, services, and routes

---

## Quick Start

### 1. Installation

```bash
# Clone or navigate to project directory
cd itsm-reporting-service

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env file with your settings
nano .env
```

**Key configuration:**
- `DATABASE_URL` - Database connection string
- `ITSM_API_URL` - Your ITSM platform API URL
- `ITSM_API_TOKEN` - API authentication token

### 3. Run Application

```bash
# Development mode
python run.py

# Or with Flask CLI
export FLASK_APP=run.py
flask run
```

Application will be available at: `http://localhost:5000`

### 4. Access API Documentation

Open browser: `http://localhost:5000/api/docs`

---

## Project Structure

```
itsm-reporting-service/
├── app/
│   ├── __init__.py              # Flask app factory
│   ├── config.py                # Configuration
│   ├── models/
│   │   ├── ticket.py            # Ticket data model
│   ├── routes/
│   │   ├── tickets.py           # Ticket API endpoints
│   │   └── reports.py           # Report API endpoints
│   ├── services/
│   │   ├── ticket_service.py    # Ticket business logic
│   │   ├── report_service.py    # Report generation
│   │   └── itsm_client.py       # ITSM platform integration
│   ├── middleware/
│   │   └── error_handler.py     # Error handling
│   └── utils/
├── docs/
│   └── API.md                   # API documentation
├── tests/
├── requirements.txt
├── .env.example
└── run.py                       # Application entry point
```

---

## API Endpoints

### Ticket Management

- `POST /api/tickets` - Create new ticket
- `GET /api/tickets` - List tickets with filters
- `GET /api/tickets/{ticket_id}` - Get specific ticket
- `PUT /api/tickets/{ticket_id}` - Update ticket

### Reports

- `GET /api/report/summary` - Overall ticket summary
- `GET /api/report/sla` - SLA compliance report
- `GET /api/report/by-service` - Service breakdown
- `GET /api/report/top-systems` - Most affected systems

**See [docs/API.md](docs/API.md) for detailed API documentation**

---

## Usage Examples

### Create Ticket

```bash
curl -X POST http://localhost:5000/api/tickets \
  -H "Content-Type: application/json" \
  -d '{
    "ticket_id": "INC0001234",
    "ticket_type": "incident",
    "priority": "high",
    "service_name": "Email Service",
    "status": "new",
    "description": "Email service down"
  }'
```

### Get Summary Report

```bash
curl http://localhost:5000/api/report/summary
```

### Query Tickets

```bash
curl "http://localhost:5000/api/tickets?status=new&priority=high"
```

---

## ITSM Integration

### Supported Platforms

- ✅ ServiceNow
- ✅ Jira Service Management
- 🔄 Custom ITSM (extend `ITSMClient` base class)

### Sync Tickets from ITSM

```python
from app.services.itsm_client import create_itsm_client
from app.services.ticket_service import TicketService

# Create ITSM client
client = create_itsm_client(
    platform='servicenow',
    api_url='https://your-instance.service-now.com',
    api_token='your-api-token'
)

# Fetch and normalize tickets
tickets, error = client.sync_tickets(filters={'status': 'active'})

# Save to database
for ticket_data in tickets:
    TicketService.create_ticket(ticket_data)
```

---

## Database

### SQLite (Development)
Default configuration uses SQLite for easy development.

### PostgreSQL (Production)
Update `.env`:
```
DATABASE_URL=postgresql://user:password@localhost/itsm_tickets
```

---

## Testing

```bash
# Run tests
pytest

# Run with coverage
pytest --cov=app tests/
```

---

## Deployment

### Docker (Recommended)

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["gunicorn", "-b", "0.0.0.0:5000", "run:app"]
```

### Production Server

```bash
# Install gunicorn
pip install gunicorn

# Run with gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 run:app
```

---

## Best Practices for MSP Operations

### 1. SLA Tracking
- Configure SLA thresholds in `ticket_service.py`
- Monitor SLA compliance via `/api/report/sla`
- Set up alerts for SLA breaches

### 2. Service Categorization
- Use consistent `service_name` values
- Map ITSM services to internal service catalog
- Track tickets per service for capacity planning

### 3. Integration with Monitoring
- Push Prometheus alerts as tickets
- Use Alertmanager webhook to create incidents
- Link tickets to affected systems/hosts

### 4. Reporting Cadence
- Daily summary reports for operations team
- Weekly SLA reports for management
- Monthly service reports for capacity planning

### 5. Data Retention
- Archive closed tickets after 90 days
- Maintain aggregated metrics for historical analysis
- Export reports to data warehouse for long-term storage

---

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `FLASK_ENV` | Environment (development/production) | development |
| `DATABASE_URL` | Database connection string | sqlite:///itsm_tickets_dev.db |
| `ITSM_API_URL` | ITSM platform API URL | - |
| `ITSM_API_TOKEN` | ITSM API token | - |
| `JWT_SECRET_KEY` | JWT secret for authentication | - |
| `LOG_LEVEL` | Logging level | INFO |

---

## Troubleshooting

### Database Connection Issues
```bash
# Check database URL
echo $DATABASE_URL

# Test connection
python -c "from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all()"
```

### ITSM API Connection
```bash
# Test ITSM connectivity
curl -H "Authorization: Bearer YOUR_TOKEN" https://your-itsm-instance.com/api/health
```

---

## License

MIT License

---

## Support

For issues and questions:
- Check [docs/API.md](docs/API.md) for API documentation
- Review logs in `logs/itsm-reporting.log`
- Enable debug mode: `FLASK_ENV=development`

---

**Built for MSP operational excellence** 🚀
