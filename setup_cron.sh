#!/bin/bash
#
# Setup cron job để sync ManageEngine tickets mỗi sáng
#

echo "=== ManageEngine Sync - Cron Job Setup ==="
echo ""

# Get current directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
VENV_PATH="$SCRIPT_DIR/venv/bin/python"
SYNC_SCRIPT="$SCRIPT_DIR/sync_manageengine.py"
LOG_DIR="$SCRIPT_DIR/logs"

# Create logs directory
mkdir -p "$LOG_DIR"

# Cron job command
CRON_CMD="0 7 * * * cd $SCRIPT_DIR && $VENV_PATH $SYNC_SCRIPT >> $LOG_DIR/sync_manageengine.log 2>&1"

echo "Cron job sẽ chạy:"
echo "  - Thời gian: Mỗi sáng lúc 7:00 AM"
echo "  - Script: $SYNC_SCRIPT"
echo "  - Log file: $LOG_DIR/sync_manageengine.log"
echo ""

# Check if cron job already exists
if crontab -l 2>/dev/null | grep -q "sync_manageengine.py"; then
    echo "⚠️  Cron job đã tồn tại!"
    echo ""
    echo "Current cron jobs:"
    crontab -l | grep sync_manageengine
    echo ""
    read -p "Bạn có muốn replace? (y/n) " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Cancelled."
        exit 0
    fi
    
    # Remove old cron job
    crontab -l | grep -v "sync_manageengine.py" | crontab -
fi

# Add new cron job
(crontab -l 2>/dev/null; echo "$CRON_CMD") | crontab -

echo "✓ Cron job đã được setup!"
echo ""
echo "Verify:"
echo "  crontab -l | grep sync_manageengine"
echo ""
echo "Test chạy thủ công:"
echo "  $VENV_PATH $SYNC_SCRIPT"
echo ""
echo "Xem logs:"
echo "  tail -f $LOG_DIR/sync_manageengine.log"
echo ""
