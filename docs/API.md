# ITSM Ticket Reporting Service - API Documentation

## Base URL
```
http://localhost:5000/api
```

## Authentication
Currently using basic authentication. JWT authentication can be enabled via configuration.

---

## Endpoints

### 1. Ticket Management

#### Create Ticket
```http
POST /api/tickets
Content-Type: application/json

{
  "ticket_id": "INC0001234",
  "ticket_type": "incident",
  "priority": "high",
  "severity": "sev2",
  "service_name": "Email Service",
  "affected_system": "Exchange Server",
  "hostname": "exch-srv-01",
  "description": "Email service down for all users",
  "status": "new",
  "assigned_group": "Infrastructure Team",
  "assigned_engineer": "john.doe@company.com"
}
```

**Response (201 Created):**
```json
{
  "ticket_id": "INC0001234",
  "ticket_type": "incident",
  "priority": "high",
  "severity": "sev2",
  "service_name": "Email Service",
  "affected_system": "Exchange Server",
  "hostname": "exch-srv-01",
  "description": "Email service down for all users",
  "status": "new",
  "created_time": "2026-01-12T10:30:00",
  "updated_time": "2026-01-12T10:30:00",
  "assigned_group": "Infrastructure Team",
  "assigned_engineer": "john.doe@company.com",
  "sla_state": "within_sla",
  "source_system": null,
  "external_url": null
}
```

#### Get Ticket
```http
GET /api/tickets/INC0001234
```

**Response (200 OK):**
```json
{
  "ticket_id": "INC0001234",
  "ticket_type": "incident",
  ...
}
```

#### Update Ticket
```http
PUT /api/tickets/INC0001234
Content-Type: application/json

{
  "status": "in_progress",
  "assigned_engineer": "jane.smith@company.com"
}
```

**Response (200 OK):**
```json
{
  "ticket_id": "INC0001234",
  "status": "in_progress",
  "assigned_engineer": "jane.smith@company.com",
  ...
}
```

#### List Tickets
```http
GET /api/tickets?status=new&priority=high&page=1&per_page=50
```

**Query Parameters:**
- `status` - Filter by status (new, in_progress, pending, resolved, closed)
- `priority` - Filter by priority (low, medium, high, critical)
- `service_name` - Filter by service name
- `assigned_group` - Filter by assigned group
- `assigned_engineer` - Filter by assigned engineer
- `page` - Page number (default: 1)
- `per_page` - Items per page (default: 50)

**Response (200 OK):**
```json
{
  "tickets": [
    {
      "ticket_id": "INC0001234",
      ...
    }
  ],
  "pagination": {
    "total": 150,
    "page": 1,
    "per_page": 50,
    "pages": 3
  }
}
```

---

### 2. Reports

#### Summary Report
```http
GET /api/report/summary
```

**Response (200 OK):**
```json
{
  "generated_at": "2026-01-12T15:30:00",
  "total_tickets": 500,
  "open_tickets": 120,
  "closed_tickets": 380,
  "by_status": {
    "new": 45,
    "in_progress": 60,
    "pending": 15,
    "resolved": 200,
    "closed": 180
  },
  "by_priority": {
    "low": 150,
    "medium": 200,
    "high": 100,
    "critical": 50
  },
  "sla_compliance": {
    "compliance_rate": 92.5,
    "total_tickets": 500,
    "within_sla": 462,
    "breached_sla": 38
  }
}
```

#### SLA Report
```http
GET /api/report/sla
```

**Response (200 OK):**
```json
{
  "generated_at": "2026-01-12T15:30:00",
  "overall_compliance": {
    "compliance_rate": 92.5,
    "total_tickets": 500,
    "within_sla": 462,
    "breached_sla": 38
  },
  "by_priority": {
    "critical": {
      "within_sla": 45,
      "breached_sla": 5
    },
    "high": {
      "within_sla": 90,
      "breached_sla": 10
    },
    ...
  },
  "by_service": {
    "Email Service": {
      "within_sla": 80,
      "breached_sla": 5
    },
    ...
  }
}
```

#### Service Report
```http
GET /api/report/by-service
```

**Response (200 OK):**
```json
{
  "generated_at": "2026-01-12T15:30:00",
  "total_services": 15,
  "services": [
    {
      "service_name": "Email Service",
      "total_tickets": 85,
      "by_status": {
        "new": 10,
        "in_progress": 15,
        "resolved": 60
      },
      "by_priority": {
        "low": 20,
        "medium": 40,
        "high": 20,
        "critical": 5
      }
    },
    ...
  ]
}
```

#### Top Systems Report
```http
GET /api/report/top-systems?limit=10
```

**Query Parameters:**
- `limit` - Number of top systems to return (default: 10)

**Response (200 OK):**
```json
{
  "generated_at": "2026-01-12T15:30:00",
  "top_systems": [
    {
      "affected_system": "Exchange Server",
      "ticket_count": 45,
      "recent_tickets": [
        {
          "ticket_id": "INC0001234",
          "priority": "high",
          "status": "in_progress",
          "created_time": "2026-01-12T10:30:00"
        },
        ...
      ]
    },
    ...
  ]
}
```

---

## Error Responses

### 400 Bad Request
```json
{
  "error": "Missing required field: ticket_id"
}
```

### 404 Not Found
```json
{
  "error": "Ticket not found"
}
```

### 500 Internal Server Error
```json
{
  "error": "Internal server error"
}
```

---

## Swagger Documentation

Interactive API documentation is available at:
```
http://localhost:5000/api/docs
```
