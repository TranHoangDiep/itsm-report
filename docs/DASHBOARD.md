# Dashboard Quick Start Guide

## 🎨 Web Dashboard

The ITSM Reporting Service now includes a **web dashboard** for visualizing ticket data and reports.

---

## 🚀 Access Dashboard

### Start the application:

```bash
cd itsm-reporting-service
source venv/bin/activate  # Linux/Mac
# or
.\venv\Scripts\activate  # Windows

python run.py
```

### Open in browser:

```
http://localhost:5000
```

---

## 📊 Dashboard Pages

### 1. **Main Dashboard** (`/`)
- 📈 Summary statistics (Total, Open, Closed tickets)
- 📊 SLA compliance rate
- 🎯 Charts: Tickets by Status & Priority
- 📋 Recent tickets table

### 2. **Tickets Page** (`/tickets`)
- 📋 Full ticket list with pagination
- 🔍 Filters: Status, Priority, Service
- 🔎 Search functionality
- 📊 Sortable columns

### 3. **SLA Report** (`/sla`)
- 📈 Overall SLA compliance
- 📊 SLA by priority breakdown
- 📉 Breached SLA count
- 📋 SLA details by service

---

## 🎯 Features

### Real-time Data
- ✅ Calls Flask API endpoints
- ✅ Auto-refresh every 5 minutes
- ✅ Manual refresh available

### Interactive Charts
- ✅ Doughnut chart for status distribution
- ✅ Bar chart for priority breakdown
- ✅ Stacked bar chart for SLA compliance
- ✅ Built with Chart.js

### Responsive Design
- ✅ Mobile-friendly
- ✅ Modern UI with clean design
- ✅ Color-coded badges for status/priority
- ✅ Professional look & feel

### Filters & Search
- ✅ Filter by status, priority, service
- ✅ Real-time filtering
- ✅ Clear filters option

---

## 📁 Dashboard Files

```
app/
├── static/
│   ├── css/
│   │   └── dashboard.css       # Styles
│   └── js/
│       └── dashboard.js        # JavaScript logic
├── templates/
│   ├── base.html              # Base template
│   ├── index.html             # Main dashboard
│   ├── tickets.html           # Tickets page
│   └── sla_report.html        # SLA report
└── routes/
    └── dashboard.py           # Dashboard routes
```

---

## 🔄 Data Flow

```
Browser → Dashboard Page
    ↓
JavaScript (dashboard.js)
    ↓
Fetch from API (/api/tickets, /api/report/*)
    ↓
Flask API Routes
    ↓
Query Database
    ↓
Return JSON
    ↓
Render Charts & Tables
```

---

## 🎨 Customization

### Change Colors

Edit `app/static/css/dashboard.css`:

```css
:root {
    --primary-color: #2563eb;    /* Blue */
    --success-color: #10b981;    /* Green */
    --warning-color: #f59e0b;    /* Orange */
    --danger-color: #ef4444;     /* Red */
}
```

### Modify Auto-refresh Interval

Edit `app/static/js/dashboard.js`:

```javascript
// Change from 5 minutes to 10 minutes
setInterval(() => {
    dashboard.refresh();
}, 10 * 60 * 1000);  // 10 minutes
```

### Add Custom Pages

1. Create HTML template in `app/templates/`
2. Add route in `app/routes/dashboard.py`
3. Add navigation link in `base.html`

---

## 📊 Screenshots

### Main Dashboard
- Summary cards with key metrics
- Visual charts for quick insights
- Recent tickets table

### Tickets Page
- Full ticket list
- Advanced filters
- Sortable columns

### SLA Report
- Compliance metrics
- Priority breakdown
- Service-level details

---

## 🔧 Troubleshooting

### Dashboard shows "Loading..." forever

**Check:**
1. Flask app is running
2. API endpoints are accessible
3. Browser console for errors

```bash
# Test API
curl http://localhost:5000/api/report/summary
```

### Charts not displaying

**Solution:**
- Ensure Chart.js CDN is accessible
- Check browser console for errors
- Verify data format from API

### Filters not working

**Solution:**
- Clear browser cache
- Check JavaScript console
- Verify filter values match API enum values

---

## 🚀 Production Deployment

### Nginx Configuration

```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
    
    location /static {
        alias /path/to/itsm-reporting-service/app/static;
        expires 30d;
    }
}
```

### Run with Gunicorn

```bash
gunicorn -w 4 -b 0.0.0.0:5000 run:app
```

---

## ✅ Quick Checklist

- [ ] Flask app running
- [ ] Database has data (run sync first)
- [ ] Access http://localhost:5000
- [ ] Dashboard loads successfully
- [ ] Charts display correctly
- [ ] Filters work
- [ ] API endpoints accessible

---

**Dashboard is ready!** 🎉

Access at: `http://localhost:5000`
