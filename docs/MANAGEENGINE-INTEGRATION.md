# ManageEngine Integration Guide

## 🎯 Overview

Tích hợp với ManageEngine ServiceDesk Plus để fetch tickets và lưu vào database.

---

## 📋 Prerequisites

### 1. ManageEngine API Key

**Cách lấy API Key:**

1. Login vào ManageEngine ServiceDesk Plus
2. Go to **Admin** → **Technicians**
3. Click vào technician account
4. Scroll xuống **Generate API Key**
5. Copy API key

### 2. API URL

Format: `http://your-server:8080` hoặc `https://your-instance.manageengine.com`

---

## 🔧 Configuration

### Update `.env` file:

```bash
# ManageEngine Configuration
ITSM_PLATFORM=manageengine
ITSM_API_URL=http://sdp-server:8080
ITSM_API_TOKEN=YOUR_API_KEY_HERE
ITSM_AUTH_TYPE=token
```

---

## 🚀 Usage

### Method 1: Sync Script (Recommended)

**File:** `sync_manageengine.py`

```bash
# Edit sync_manageengine.py với thông tin của bạn
python sync_manageengine.py
```

**Script sẽ:**
1. ✅ Connect đến ManageEngine API
2. ✅ Fetch tickets (requests) theo filters
3. ✅ Normalize data từ ManageEngine format sang internal schema
4. ✅ Save vào database (create hoặc update)
5. ✅ Log kết quả

**Output:**
```
INFO:__main__:Creating ManageEngine client...
INFO:__main__:Fetching tickets from ManageEngine...
INFO:__main__:Fetched 45 tickets from ManageEngine
INFO:__main__:Created ticket: REQ12345
INFO:__main__:Created ticket: REQ12346
...
============================================================
Sync completed!
  Total fetched: 45
  Successfully saved: 45
  Errors: 0
============================================================
```

### Method 2: Python Code

```python
from app import create_app
from app.services.manageengine_client import create_itsm_client_extended
from app.services.ticket_service import TicketService

app = create_app()

with app.app_context():
    # Create client
    client = create_itsm_client_extended(
        platform='manageengine',
        api_url='http://sdp-server:8080',
        api_token='YOUR_API_KEY'
    )
    
    # Fetch tickets
    tickets, error = client.sync_tickets(filters={'limit': 100})
    
    # Save to database
    for ticket_data in tickets:
        TicketService.create_ticket(ticket_data)
```

### Method 3: Scheduled Sync (Cron Job)

**Setup cron để sync mỗi giờ:**

```bash
# Edit crontab
crontab -e

# Add line (sync every hour)
0 * * * * cd /path/to/itsm-reporting-service && /path/to/venv/bin/python sync_manageengine.py >> logs/sync.log 2>&1
```

---

## 📊 Data Mapping

### ManageEngine → Internal Schema

| ManageEngine Field | Internal Field | Mapping |
|-------------------|----------------|---------|
| `request_id` | `ticket_id` | REQ{request_id} |
| `category.name` | `ticket_type` | incident/request/change |
| `priority.name` | `priority` | Low→low, High→high, Urgent→critical |
| `status.name` | `status` | Open→new, In Progress→in_progress |
| `subject` | `description` | Direct mapping |
| `technician.email_id` | `assigned_engineer` | Direct mapping |
| `group.name` | `assigned_group` | Direct mapping |
| `service.name` | `service_name` | Direct mapping |
| `category + subcategory + item` | `affected_system` | Combined |
| `created_time.value` | `created_time` | Timestamp conversion |

### Priority Mapping

```python
ManageEngine → Internal
Low         → low
Medium      → medium
High        → high
Urgent      → critical
Critical    → critical
```

### Status Mapping

```python
ManageEngine → Internal
Open         → new
In Progress  → in_progress
On Hold      → pending
Pending      → pending
Resolved     → resolved
Closed       → closed
```

---

## 🔍 API Filters

### Available Filters

```python
filters = {
    'limit': 100,                    # Number of tickets to fetch
    'status': 'Open',                # Filter by status
    'priority': 'High',              # Filter by priority
    'created_after': '2026-01-01'    # Filter by creation date
}

tickets, error = client.sync_tickets(filters=filters)
```

### Example Queries

**Fetch all open high-priority tickets:**
```python
filters = {
    'status': 'Open',
    'priority': 'High',
    'limit': 50
}
```

**Fetch tickets created today:**
```python
from datetime import datetime
filters = {
    'created_after': datetime.now().strftime('%Y-%m-%d'),
    'limit': 100
}
```

---

## 🔄 Sync Flow

```
ManageEngine API
      ↓
[1] Fetch Requests (GET /api/v3/requests)
      ↓
[2] Normalize Data (ManageEngine format → Internal schema)
      ↓
[3] Check if ticket exists in database
      ↓
[4a] If exists → Update ticket
[4b] If not exists → Create new ticket
      ↓
[5] Save to database (SQLite/PostgreSQL)
      ↓
[6] Calculate SLA state
      ↓
[7] Log result
```

---

## 📝 Example: Complete Sync

```python
from app import create_app
from app.services.manageengine_client import create_itsm_client_extended
from app.services.ticket_service import TicketService

app = create_app()

with app.app_context():
    # Step 1: Create client
    client = create_itsm_client_extended(
        platform='manageengine',
        api_url='http://sdp-server:8080',
        api_token='YOUR_API_KEY'
    )
    
    # Step 2: Fetch tickets
    tickets, error = client.sync_tickets(filters={
        'status': 'Open',
        'limit': 100
    })
    
    if error:
        print(f"Error: {error}")
        exit(1)
    
    print(f"Fetched {len(tickets)} tickets")
    
    # Step 3: Save to database
    for ticket_data in tickets:
        # Create or update
        existing, _ = TicketService.get_ticket(ticket_data['ticket_id'])
        
        if existing:
            ticket, error = TicketService.update_ticket(
                ticket_data['ticket_id'],
                ticket_data
            )
            print(f"Updated: {ticket_data['ticket_id']}")
        else:
            ticket, error = TicketService.create_ticket(ticket_data)
            print(f"Created: {ticket_data['ticket_id']}")
    
    print("Sync completed!")
```

---

## 🔧 Troubleshooting

### Error: "Authentication failed"

**Solution:**
- Check API key is correct
- Verify technician has API access enabled
- Check API key hasn't expired

### Error: "Connection refused"

**Solution:**
- Verify ManageEngine server is running
- Check API URL is correct (include port)
- Check firewall allows connection

### Error: "No tickets returned"

**Solution:**
- Check filters are correct
- Verify tickets exist in ManageEngine
- Check API permissions

### Debug Mode

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Run sync with debug logs
client.sync_tickets(filters={...})
```

---

## 📊 Database Schema

Tickets được lưu vào table `tickets`:

```sql
SELECT * FROM tickets WHERE source_system = 'manageengine';
```

**Example row:**
```
ticket_id: REQ12345
ticket_type: incident
priority: high
status: in_progress
service_name: Email Service
affected_system: Hardware - Server - Email Server
assigned_engineer: john.doe@company.com
source_system: manageengine
external_url: http://sdp-server:8080/WorkOrder.do?woMode=viewWO&woID=12345
```

---

## ✅ Verification

### Check synced tickets

```bash
# Via API
curl http://localhost:5000/api/tickets?source_system=manageengine

# Via Python
from app import create_app, db
from app.models.ticket import Ticket

app = create_app()
with app.app_context():
    tickets = Ticket.query.filter_by(source_system='manageengine').all()
    print(f"Found {len(tickets)} ManageEngine tickets")
```

---

## 🎯 Production Deployment

### Automated Sync

**Option 1: Cron Job**
```bash
# Every hour
0 * * * * cd /app && python sync_manageengine.py
```

**Option 2: Systemd Timer**
```ini
[Unit]
Description=ManageEngine Ticket Sync

[Timer]
OnCalendar=hourly
Persistent=true

[Install]
WantedBy=timers.target
```

**Option 3: Celery Task**
```python
from celery import Celery

@celery.task
def sync_manageengine():
    # Run sync
    pass
```

---

## 📞 Support

**ManageEngine API Documentation:**
https://www.manageengine.com/products/service-desk/sdpod-v3-api/

**Common Issues:**
- API key permissions
- Network connectivity
- Data format changes

---

**Ready to sync ManageEngine tickets!** 🚀
