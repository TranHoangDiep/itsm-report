"""
Dashboard Routes - Web UI for ITSM Reporting
"""
from flask import Blueprint, render_template, jsonify
from app.services.manageengine_sync_service import manageengine_sync_service

# Create blueprint
dashboard_bp = Blueprint('dashboard_routes', __name__)

@dashboard_bp.route('/')
@dashboard_bp.route('/dashboard')
def index():
    """Dashboard home page"""
    return render_template('index.html')

@dashboard_bp.route('/tickets')
def tickets_page():
    """Tickets list page"""
    return render_template('tickets.html')

@dashboard_bp.route('/sla')
def sla_page():
    """SLA report page"""
    return render_template('sla_report.html')

@dashboard_bp.route('/manageengine')
def manageengine_page():
    """ManageEngine live database page"""
    return render_template('manageengine.html')

@dashboard_bp.route('/customer-detail')
def customer_detail_page():
    """Customer detail view page"""
    return render_template('customer_detail.html')

@dashboard_bp.route('/workload-report')
def workload_report_page():
    """Engineer workload evaluation report page"""
    return render_template('engineer_workload.html')

@dashboard_bp.route('/customer-service-report')
def customer_service_report_page():
    """Customer service report page"""
    return render_template('customer_service_report.html')

@dashboard_bp.route('/weekly-report')
def weekly_report_page():
    """Weekly operational report page"""
    return render_template('weekly_customer_report.html')

@dashboard_bp.route('/quarterly-report')
def quarterly_report_page():
    """Quarterly business review (QBR) page"""
    return render_template('quarterly_service_report.html')

@dashboard_bp.route('/api/sync', methods=['POST'])
def trigger_sync():
    """API endpoint to trigger manual sync"""
    try:
        results = manageengine_sync_service.sync_managed_data(limit=1000)
        return jsonify(results)
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


