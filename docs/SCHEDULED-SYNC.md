# Scheduled Sync Setup Guide

## 🕐 Mục đích

Setup sync tự động từ ManageEngine vào database **mỗi sáng 1 lần**.

---

## 🚀 Quick Setup (Linux/Mac)

### Option 1: Auto Setup Script

```bash
cd itsm-reporting-service

# Make script executable
chmod +x setup_cron.sh

# Run setup
./setup_cron.sh
```

Script sẽ tự động:
- ✅ Tạo cron job chạy lúc 7:00 AM mỗi ngày
- ✅ Setup logging
- ✅ Verify installation

---

### Option 2: Manual Setup

```bash
# Edit crontab
crontab -e

# Add this line (chạy lúc 7:00 AM mỗi ngày)
0 7 * * * cd /path/to/itsm-reporting-service && /path/to/venv/bin/python sync_manageengine.py >> logs/sync_manageengine.log 2>&1
```

**Thay đổi thời gian:**
```bash
# 6:00 AM
0 6 * * * ...

# 8:00 AM
0 8 * * * ...

# 7:30 AM
30 7 * * * ...
```

---

## 🪟 Windows Setup

### Option 1: Task Scheduler (GUI)

1. Mở **Task Scheduler**
2. Click **Create Basic Task**
3. Name: "ManageEngine Sync"
4. Trigger: **Daily** at **7:00 AM**
5. Action: **Start a program**
   - Program: `C:\path\to\venv\Scripts\python.exe`
   - Arguments: `C:\path\to\sync_manageengine.py`
   - Start in: `C:\path\to\itsm-reporting-service`
6. Finish

### Option 2: PowerShell

```powershell
# Tạo scheduled task
$action = New-ScheduledTaskAction `
    -Execute "C:\path\to\venv\Scripts\python.exe" `
    -Argument "C:\path\to\sync_manageengine.py" `
    -WorkingDirectory "C:\path\to\itsm-reporting-service"

$trigger = New-ScheduledTaskTrigger -Daily -At 7:00AM

$principal = New-ScheduledTaskPrincipal `
    -UserId "SYSTEM" `
    -LogonType ServiceAccount `
    -RunLevel Highest

Register-ScheduledTask `
    -TaskName "ManageEngine Sync" `
    -Action $action `
    -Trigger $trigger `
    -Principal $principal `
    -Description "Sync tickets from ManageEngine every morning"
```

---

## ⏰ Cron Schedule Examples

| Time | Cron Expression | Description |
|------|----------------|-------------|
| 7:00 AM daily | `0 7 * * *` | Mỗi sáng 7h |
| 6:00 AM daily | `0 6 * * *` | Mỗi sáng 6h |
| 8:30 AM daily | `30 8 * * *` | Mỗi sáng 8h30 |
| 7:00 AM weekdays | `0 7 * * 1-5` | Thứ 2-6 lúc 7h |
| Every 6 hours | `0 */6 * * *` | Mỗi 6 tiếng |
| Twice daily | `0 7,19 * * *` | 7h sáng và 7h tối |

---

## 📊 Workflow

```
7:00 AM (Daily)
    ↓
Cron job triggers
    ↓
sync_manageengine.py runs
    ↓
[1] Connect to ManageEngine API
    ↓
[2] Fetch all active tickets
    ↓
[3] Normalize data
    ↓
[4] Save/Update in database
    ↓
[5] Log results
    ↓
Done! (Database updated)
    ↓
API queries use fresh data all day
```

---

## 🔍 Verify Setup

### Check cron job exists

```bash
# Linux/Mac
crontab -l | grep sync_manageengine

# Should show:
# 0 7 * * * cd /path/to/itsm-reporting-service && ...
```

```powershell
# Windows
Get-ScheduledTask -TaskName "ManageEngine Sync"
```

### Test run manually

```bash
# Linux/Mac
cd itsm-reporting-service
source venv/bin/activate
python sync_manageengine.py
```

```powershell
# Windows
cd itsm-reporting-service
.\venv\Scripts\activate
python sync_manageengine.py
```

### Check logs

```bash
# Linux/Mac
tail -f logs/sync_manageengine.log

# Windows
Get-Content logs\sync_manageengine.log -Tail 50 -Wait
```

---

## 📝 Log Output Example

```
2026-01-12 07:00:01 INFO:__main__:Creating ManageEngine client...
2026-01-12 07:00:02 INFO:__main__:Fetching tickets from ManageEngine...
2026-01-12 07:00:05 INFO:__main__:Fetched 127 tickets from ManageEngine
2026-01-12 07:00:06 INFO:__main__:Created ticket: REQ12345
2026-01-12 07:00:06 INFO:__main__:Updated ticket: REQ12346
...
2026-01-12 07:00:15 INFO:__main__:============================================================
2026-01-12 07:00:15 INFO:__main__:Sync completed!
2026-01-12 07:00:15 INFO:__main__:  Total fetched: 127
2026-01-12 07:00:15 INFO:__main__:  Successfully saved: 127
2026-01-12 07:00:15 INFO:__main__:  Errors: 0
2026-01-12 07:00:15 INFO:__main__:============================================================
```

---

## 🔧 Troubleshooting

### Cron job không chạy

**Check:**
```bash
# Verify cron service running
sudo systemctl status cron  # Linux
# or
sudo service cron status

# Check cron logs
grep CRON /var/log/syslog
```

**Common issues:**
- Path không đúng (dùng absolute paths)
- Virtual environment không activate
- Permissions issues

### Script chạy thủ công OK nhưng cron fail

**Solution:**
```bash
# Use absolute paths trong cron
0 7 * * * /usr/bin/python3 /full/path/to/sync_manageengine.py

# Or với venv
0 7 * * * /full/path/to/venv/bin/python /full/path/to/sync_manageengine.py
```

### No logs generated

**Check:**
```bash
# Ensure logs directory exists
mkdir -p logs

# Check permissions
chmod 755 logs

# Test write
echo "test" > logs/test.log
```

---

## 📧 Email Notifications (Optional)

### Send email on sync completion

```bash
# Install mailutils
sudo apt-get install mailutils

# Update cron job
0 7 * * * cd /path && python sync.py 2>&1 | mail -s "ManageEngine Sync Report" admin@company.com
```

### Send email on errors only

```bash
# Only email if exit code != 0
0 7 * * * cd /path && python sync.py || echo "Sync failed!" | mail -s "ALERT: Sync Failed" admin@company.com
```

---

## 🎯 Best Practices

### 1. Sync Frequency
- **Daily (morning)**: ✅ Recommended cho most use cases
- **Twice daily**: Nếu cần data fresher
- **Hourly**: Chỉ khi cần real-time

### 2. Logging
- ✅ Always log to file
- ✅ Rotate logs (logrotate)
- ✅ Monitor log size

### 3. Error Handling
- ✅ Script có error handling
- ✅ Retry logic cho network errors
- ✅ Alert on failures

### 4. Monitoring
- ✅ Check logs daily
- ✅ Monitor database size
- ✅ Alert if sync fails

---

## 📊 After Sync

Sau khi sync xong (7:00 AM), data sẽ available trong database cả ngày:

```bash
# Query tickets via API
curl http://localhost:5000/api/tickets

# Generate reports
curl http://localhost:5000/api/report/summary
curl http://localhost:5000/api/report/sla
```

**Data freshness:** Updated mỗi sáng, valid cả ngày

---

## ✅ Checklist

- [ ] Cron job/Scheduled task đã setup
- [ ] Test run thủ công thành công
- [ ] Logs directory tồn tại
- [ ] Verify cron job trong crontab/Task Scheduler
- [ ] Check logs sau lần chạy đầu tiên
- [ ] Verify data trong database
- [ ] Test API endpoints với fresh data

---

**Sync sẽ chạy tự động mỗi sáng!** 🌅
