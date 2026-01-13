# Quick Start - ManageEngine API Integration

## Bước 1: Lấy API Key

1. Đăng nhập vào ManageEngine ServiceDesk Plus
2. Vào **Admin** → **API** → **Generate API Key**
3. Copy API Key

## Bước 2: Cấu hình

Tạo/sửa file `.env`:

```bash
# ManageEngine API Connection
ME_API_URL=https://itsm.cmcts.com.vn
ME_API_KEY=your-api-key-here
```

## Bước 3: Cài đặt

```bash
pip install -r requirements.txt
```

## Bước 4: Chạy

```bash
python run.py
```

## Bước 5: Truy cập

```
http://localhost:5000/manageengine
```

## Kiểm tra Connection

Trang sẽ tự động test API connection. Nếu thấy:
- ✅ **Màu xanh** = Kết nối thành công
- ❌ **Màu đỏ** = Lỗi kết nối (kiểm tra lại API key)

## Sử dụng

1. **Dashboard Summary** - Xem tổng quan ở trên cùng
2. **All Requests** - Tab xem tất cả tickets
3. **By Technician** - Tab xem theo technician
4. **By Customer** - Tab xem theo customer
5. **Distributions** - Tab xem phân bố priority/status/category

## API Testing

Test API trực tiếp:

```bash
# Test connection
curl http://localhost:5000/api/manageengine/test-connection

# Get summary
curl http://localhost:5000/api/manageengine/dashboard/summary

# Get requests
curl http://localhost:5000/api/manageengine/requests?limit=10

# Get technician stats
curl http://localhost:5000/api/manageengine/requests/by-technician
```

## Troubleshooting

### Lỗi: 403 Forbidden

```bash
# API Key không hợp lệ hoặc hết hạn
# Tạo API Key mới trong ManageEngine
```

### Lỗi: Connection timeout

```bash
# Kiểm tra ME_API_URL trong .env
# Đảm bảo server có thể truy cập được
```

### Lỗi: No data

```bash
# API Key có thể không có quyền đọc requests
# Kiểm tra permissions của API Key
```

## Ưu điểm so với Database Access

✅ **Không cần database credentials**  
✅ **Không cần biết database schema**  
✅ **Dữ liệu đã được format sẵn**  
✅ **An toàn hơn** (read-only API)  
✅ **Dễ maintain** (không bị ảnh hưởng khi schema thay đổi)

## Next Steps

- Xem file `README-MANAGEENGINE-API.md` để biết chi tiết
- Customize dashboard theo nhu cầu
- Thêm charts/visualizations
- Setup auto-refresh

## Support

Nếu gặp vấn đề:
1. Check logs: `logs/itsm-reporting.log`
2. Verify API key còn hiệu lực
3. Test API bằng Postman/curl
4. Check ManageEngine API documentation
