# ManageEngine Direct Database Integration

## Tổng quan

Module này cho phép kết nối trực tiếp đến database của ManageEngine ServiceDesk Plus để query và hiển thị dữ liệu real-time mà không cần qua API.

## Tính năng

### 1. **Dashboard Summary**
- Tổng số tickets
- Tickets mở/đóng/đang xử lý
- Tickets quá hạn
- Số lượng technicians và customers

### 2. **All Requests**
- Danh sách tất cả service requests
- Filter theo status (Open, Closed, In Progress, Pending)
- Giới hạn số lượng records
- Hiển thị đầy đủ thông tin: ID, Subject, Requester, Customer, Technician, Status, Priority, Category, Created Date

### 3. **By Technician**
- Thống kê tickets theo từng technician
- Tổng số tickets, open, closed, in progress, overdue
- Tìm kiếm theo tên technician

### 4. **By Customer**
- Thống kê tickets theo từng customer/account
- Tổng số tickets, open, closed, high priority, critical
- Tìm kiếm theo tên customer

### 5. **SLA Statistics**
- Thống kê tuân thủ SLA
- Tỷ lệ compliance theo từng SLA
- Số lượng tickets met/overdue SLA

### 6. **Distributions**
- Phân bố theo Priority
- Phân bố theo Status
- Phân bố theo Category (Top 10)

## Cấu hình

### 1. Cập nhật file `.env`

Thêm thông tin kết nối đến ManageEngine database:

```bash
# ManageEngine Database Connection
ME_DB_HOST=your-manageengine-server
ME_DB_PORT=5432
ME_DB_NAME=servicedesk
ME_DB_USER=postgres
ME_DB_PASSWORD=your-password
```

### 2. Cài đặt dependencies

```bash
pip install -r requirements.txt
```

Hoặc cài đặt riêng psycopg2:

```bash
pip install psycopg2-binary
```

### 3. Kiểm tra kết nối

Truy cập: `http://localhost:5000/manageengine`

Trang sẽ tự động kiểm tra kết nối đến database và hiển thị trạng thái.

## API Endpoints

### Test Connection
```
GET /api/manageengine/test-connection
```

### Dashboard Summary
```
GET /api/manageengine/dashboard/summary
```

Response:
```json
{
  "total_tickets": 1234,
  "open_tickets": 456,
  "closed_tickets": 778,
  "in_progress_tickets": 123,
  "overdue_tickets": 45,
  "total_technicians": 25,
  "total_customers": 50
}
```

### All Requests
```
GET /api/manageengine/requests?limit=100&status=Open
```

Parameters:
- `limit` (optional): Maximum number of records (default: 100)
- `status` (optional): Filter by status (Open, Closed, etc.)

### Requests by Technician
```
GET /api/manageengine/requests/by-technician?technician_name=John
```

Parameters:
- `technician_name` (optional): Filter by technician name

### Requests by Customer
```
GET /api/manageengine/requests/by-customer?customer_name=ABC
```

Parameters:
- `customer_name` (optional): Filter by customer name

### SLA Statistics
```
GET /api/manageengine/sla/statistics
```

### Priority Distribution
```
GET /api/manageengine/distribution/priority
```

### Status Distribution
```
GET /api/manageengine/distribution/status
```

### Category Distribution
```
GET /api/manageengine/distribution/category
```

### Custom Query (Advanced)
```
POST /api/manageengine/custom-query
Content-Type: application/json

{
  "query": "SELECT * FROM WorkOrder LIMIT 10"
}
```

**⚠️ Lưu ý:** Chỉ cho phép SELECT queries (read-only)

## Database Schema

Module này sử dụng các bảng chính của ManageEngine:

- `WorkOrder` - Service requests/tickets
- `SDUser` - ServiceDesk users
- `AaaUser` - Authentication users
- `StatusDefinition` - Status definitions
- `PriorityDefinition` - Priority definitions
- `CategoryDefinition` - Category definitions
- `AccountDefinition` - Customer/Account definitions
- `AccountSiteMapping` - Site to account mapping
- `SLADefinition` - SLA definitions
- `WorkOrderToSLA` - WorkOrder to SLA mapping

## Hỗ trợ Database khác

### MySQL/MariaDB

Nếu ManageEngine của bạn dùng MySQL, cần:

1. Cài đặt MySQL connector:
```bash
pip install mysql-connector-python
```

2. Sửa file `app/services/manageengine_db_service.py`:
```python
import mysql.connector

def _get_connection(self):
    conn = mysql.connector.connect(
        host=self.connection_params['host'],
        port=self.connection_params['port'],
        database=self.connection_params['database'],
        user=self.connection_params['user'],
        password=self.connection_params['password']
    )
    return conn
```

### MSSQL

Nếu dùng Microsoft SQL Server:

1. Cài đặt:
```bash
pip install pyodbc
```

2. Sửa connection string tương ứng

## Troubleshooting

### Lỗi kết nối database

1. Kiểm tra thông tin kết nối trong `.env`
2. Đảm bảo database server cho phép remote connection
3. Kiểm tra firewall/network
4. Verify credentials

### Lỗi query

1. Kiểm tra schema database (có thể khác tùy version ManageEngine)
2. Xem logs: `logs/itsm-reporting.log`
3. Test query trực tiếp trên database

### Performance

Nếu query chậm:

1. Giảm `limit` parameter
2. Thêm index vào database (nếu có quyền)
3. Tối ưu queries trong `manageengine_db_service.py`

## Security Notes

- ✅ Read-only queries
- ✅ Parameterized queries (SQL injection protection)
- ✅ Custom query chỉ cho phép SELECT
- ⚠️ Bảo mật thông tin database credentials trong `.env`
- ⚠️ Không commit `.env` vào Git

## Sử dụng

1. Truy cập: `http://localhost:5000/manageengine`
2. Kiểm tra connection status (màu xanh = OK)
3. Xem dashboard summary ở trên cùng
4. Chọn tab để xem dữ liệu chi tiết
5. Sử dụng filters để lọc dữ liệu
6. Click "🔄 Refresh All" để cập nhật dữ liệu

## Files Created

```
app/
├── services/
│   └── manageengine_db_service.py    # Database service layer
├── routes/
│   └── manageengine.py               # API routes
├── templates/
│   └── manageengine.html             # Web UI
└── static/
    └── js/
        └── manageengine.js           # Frontend JavaScript
```

## Next Steps

Bạn có thể mở rộng thêm:

1. Thêm charts/visualizations (Chart.js, D3.js)
2. Export data (CSV, Excel)
3. Scheduled reports
4. Email notifications
5. Advanced filtering
6. Custom dashboards per user role
