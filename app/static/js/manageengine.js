/**
 * ManageEngine Live Database Dashboard
 */

const API_BASE = '/api/manageengine';

// Tab switching
function switchTab(tabName) {
    // Hide all tabs
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });

    // Deactivate all tab buttons
    document.querySelectorAll('.tab').forEach(btn => {
        btn.classList.remove('active');
    });

    // Show selected tab
    document.getElementById(tabName + 'Tab').classList.add('active');

    // Activate selected button
    event.target.classList.add('active');

    // Load data for the tab if not already loaded
    switch (tabName) {
        case 'requests':
            loadRequests();
            break;
        case 'technicians':
            loadTechnicians();
            break;
        case 'customers':
            loadCustomers();
            break;
        case 'sla':
            loadSLA();
            break;
        case 'distributions':
            loadDistributions();
            break;
    }
}

// Test database connection
async function testConnection() {
    try {
        const response = await fetch(`${API_BASE}/test-connection`);
        const data = await response.json();

        const statusDiv = document.getElementById('connectionStatus');

        if (data.status === 'success') {
            statusDiv.className = 'connection-status success';
            statusDiv.innerHTML = `
                <span class="status-indicator online"></span>
                <span><strong>Connected:</strong> ${data.message}</span>
            `;
        } else {
            statusDiv.className = 'connection-status error';
            statusDiv.innerHTML = `
                <span class="status-indicator offline"></span>
                <span><strong>Connection Failed:</strong> ${data.message}</span>
            `;
        }
    } catch (error) {
        const statusDiv = document.getElementById('connectionStatus');
        statusDiv.className = 'connection-status error';
        statusDiv.innerHTML = `
            <span class="status-indicator offline"></span>
            <span><strong>Error:</strong> ${error.message}</span>
        `;
    }
}

// Load dashboard summary
async function loadSummary() {
    try {
        const response = await fetch(`${API_BASE}/dashboard/summary`);
        const data = await response.json();

        document.getElementById('totalTickets').textContent = data.total_tickets || 0;
        document.getElementById('openTickets').textContent = data.open_tickets || 0;
        document.getElementById('closedTickets').textContent = data.closed_tickets || 0;
        document.getElementById('inProgressTickets').textContent = data.in_progress_tickets || 0;
        document.getElementById('overdueTickets').textContent = data.overdue_tickets || 0;
        document.getElementById('totalTechnicians').textContent = data.total_technicians || 0;
        document.getElementById('totalCustomers').textContent = data.total_customers || 0;
    } catch (error) {
        console.error('Error loading summary:', error);
    }
}

// Load all requests
async function loadRequests() {
    const content = document.getElementById('requestsContent');
    content.innerHTML = '<div class="loading">Loading requests...</div>';

    try {
        const status = document.getElementById('statusFilter').value;
        const limit = document.getElementById('limitFilter').value;

        let url = `${API_BASE}/requests?limit=${limit}`;
        if (status) {
            url += `&status=${encodeURIComponent(status)}`;
        }

        const response = await fetch(url);
        const data = await response.json();

        if (data.error) {
            content.innerHTML = `<div class="error-message">${data.error}</div>`;
            return;
        }

        if (data.requests.length === 0) {
            content.innerHTML = '<p>No requests found.</p>';
            return;
        }

        let html = `
            <p><strong>Total:</strong> ${data.total} requests</p>
            <table class="data-table">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Subject</th>
                        <th>Requester</th>
                        <th>Customer</th>
                        <th>Technician</th>
                        <th>Status</th>
                        <th>Priority</th>
                        <th>Category</th>
                        <th>Created</th>
                    </tr>
                </thead>
                <tbody>
        `;

        data.requests.forEach(req => {
            const createdDate = req.created_time ? new Date(parseInt(req.created_time)).toLocaleString() : 'N/A';
            const statusBadge = getStatusBadge(req.status);
            const priorityBadge = getPriorityBadge(req.priority);

            html += `
                <tr>
                    <td>${req.request_id || 'N/A'}</td>
                    <td>${req.subject || 'N/A'}</td>
                    <td>${req.requester || 'N/A'}</td>
                    <td>${req.customer_name || 'N/A'}</td>
                    <td>${req.technician || 'Unassigned'}</td>
                    <td>${statusBadge}</td>
                    <td>${priorityBadge}</td>
                    <td>${req.category || 'N/A'}</td>
                    <td>${createdDate}</td>
                </tr>
            `;
        });

        html += '</tbody></table>';
        content.innerHTML = html;

    } catch (error) {
        content.innerHTML = `<div class="error-message">Error: ${error.message}</div>`;
    }
}

// Load technician statistics
async function loadTechnicians() {
    const content = document.getElementById('techniciansContent');
    content.innerHTML = '<div class="loading">Loading technician statistics...</div>';

    try {
        const technicianName = document.getElementById('technicianFilter').value;

        let url = `${API_BASE}/requests/by-technician`;
        if (technicianName) {
            url += `?technician_name=${encodeURIComponent(technicianName)}`;
        }

        const response = await fetch(url);
        const data = await response.json();

        if (data.error) {
            content.innerHTML = `<div class="error-message">${data.error}</div>`;
            return;
        }

        if (data.technicians.length === 0) {
            content.innerHTML = '<p>No technicians found.</p>';
            return;
        }

        let html = `
            <p><strong>Total:</strong> ${data.total_technicians} technicians</p>
            <table class="data-table">
                <thead>
                    <tr>
                        <th>Technician</th>
                        <th>Total Tickets</th>
                        <th>Open</th>
                        <th>Closed</th>
                        <th>In Progress</th>
                        <th>Overdue</th>
                        <th>Total Hours</th>
                    </tr>
                </thead>
                <tbody>
        `;

        data.technicians.forEach(tech => {
            html += `
                <tr>
                    <td><strong>${tech.technician_name || 'Unassigned'}</strong></td>
                    <td>${tech.total_tickets || 0}</td>
                    <td><span class="badge badge-open">${tech.open_tickets || 0}</span></td>
                    <td><span class="badge badge-closed">${tech.closed_tickets || 0}</span></td>
                    <td>${tech.in_progress_tickets || 0}</td>
                    <td><span class="badge badge-high">${tech.overdue_tickets || 0}</span></td>
                    <td><strong>${tech.total_hours || 0}h</strong></td>
                </tr>
            `;
        });

        html += '</tbody></table>';
        content.innerHTML = html;

    } catch (error) {
        content.innerHTML = `<div class="error-message">Error: ${error.message}</div>`;
    }
}

// Load customer statistics
async function loadCustomers() {
    const content = document.getElementById('customersContent');
    content.innerHTML = '<div class="loading">Loading customer statistics...</div>';

    try {
        const customerName = document.getElementById('customerFilter').value;

        let url = `${API_BASE}/requests/by-customer`;
        if (customerName) {
            url += `?customer_name=${encodeURIComponent(customerName)}`;
        }

        const response = await fetch(url);
        const data = await response.json();

        if (data.error) {
            content.innerHTML = `<div class="error-message">${data.error}</div>`;
            return;
        }

        if (data.customers.length === 0) {
            content.innerHTML = '<p>No customers found.</p>';
            return;
        }

        // Get all requests to find technicians per customer
        const allRequestsResponse = await fetch(`${API_BASE}/requests?limit=1000`);
        const allRequestsData = await allRequestsResponse.json();

        // Build technician map per customer
        const customerTechnicians = {};
        if (allRequestsData.requests) {
            allRequestsData.requests.forEach(req => {
                const customer = req.customer_name || 'Unknown';
                const tech = req.technician || 'Unassigned';

                if (!customerTechnicians[customer]) {
                    customerTechnicians[customer] = new Set();
                }
                customerTechnicians[customer].add(tech);
            });
        }

        let html = `
            <p><strong>Total:</strong> ${data.total_customers} customers</p>
            <table class="data-table">
                <thead>
                    <tr>
                        <th>Customer</th>
                        <th>Total Tickets</th>
                        <th>Open</th>
                        <th>Closed</th>
                        <th>High Priority</th>
                        <th>Critical</th>
                        <th>Total Hours</th>
                        <th>Engineers Assigned</th>
                    </tr>
                </thead>
                <tbody>
        `;

        data.customers.forEach(cust => {
            const customerName = cust.customer_name || 'Unknown';
            const technicians = customerTechnicians[customerName]
                ? Array.from(customerTechnicians[customerName]).join(', ')
                : 'None';

            html += `
                <tr>
                    <td><strong>${customerName}</strong></td>
                    <td>${cust.total_tickets || 0}</td>
                    <td><span class="badge badge-open">${cust.open_tickets || 0}</span></td>
                    <td><span class="badge badge-closed">${cust.closed_tickets || 0}</span></td>
                    <td><span class="badge badge-medium">${cust.high_priority || 0}</span></td>
                    <td><span class="badge badge-high">${cust.critical_priority || 0}</span></td>
                    <td><strong>${cust.total_hours || 0}h</strong></td>
                    <td><small>${technicians}</small></td>
                </tr>
            `;
        });

        html += '</tbody></table>';
        content.innerHTML = html;

    } catch (error) {
        content.innerHTML = `<div class="error-message">Error: ${error.message}</div>`;
    }
}

// Load SLA statistics
async function loadSLA() {
    const content = document.getElementById('slaContent');
    content.innerHTML = '<div class="loading">Loading SLA statistics...</div>';

    try {
        const response = await fetch(`${API_BASE}/sla/statistics`);
        const data = await response.json();

        if (data.error) {
            content.innerHTML = `<div class="error-message">${data.error}</div>`;
            return;
        }

        if (data.sla_stats.length === 0) {
            content.innerHTML = '<p>No SLA data found.</p>';
            return;
        }

        let html = `
            <table class="data-table">
                <thead>
                    <tr>
                        <th>SLA Name</th>
                        <th>Total Tickets</th>
                        <th>Met SLA</th>
                        <th>Overdue</th>
                        <th>Compliance %</th>
                    </tr>
                </thead>
                <tbody>
        `;

        data.sla_stats.forEach(sla => {
            const compliance = parseFloat(sla.compliance_percentage || 0);
            const complianceClass = compliance >= 90 ? 'badge-closed' : compliance >= 70 ? 'badge-medium' : 'badge-high';

            html += `
                <tr>
                    <td><strong>${sla.sla_name || 'N/A'}</strong></td>
                    <td>${sla.total_tickets || 0}</td>
                    <td><span class="badge badge-closed">${sla.met_sla || 0}</span></td>
                    <td><span class="badge badge-high">${sla.overdue_tickets || 0}</span></td>
                    <td><span class="badge ${complianceClass}">${compliance.toFixed(2)}%</span></td>
                </tr>
            `;
        });

        html += '</tbody></table>';
        content.innerHTML = html;

    } catch (error) {
        content.innerHTML = `<div class="error-message">Error: ${error.message}</div>`;
    }
}

// Load all distributions
async function loadDistributions() {
    loadPriorityDistribution();
    loadStatusDistribution();
    loadCategoryDistribution();
}

// Load priority distribution
async function loadPriorityDistribution() {
    const content = document.getElementById('priorityContent');
    content.innerHTML = '<div class="loading">Loading...</div>';

    try {
        const response = await fetch(`${API_BASE}/distribution/priority`);
        const data = await response.json();

        if (data.error) {
            content.innerHTML = `<div class="error-message">${data.error}</div>`;
            return;
        }

        let html = '<table class="data-table"><thead><tr><th>Priority</th><th>Count</th><th>%</th></tr></thead><tbody>';

        data.distribution.forEach(item => {
            const badge = getPriorityBadge(item.priority);
            html += `
                <tr>
                    <td>${badge}</td>
                    <td>${item.count || 0}</td>
                    <td>${item.percentage || 0}%</td>
                </tr>
            `;
        });

        html += '</tbody></table>';
        content.innerHTML = html;

    } catch (error) {
        content.innerHTML = `<div class="error-message">Error: ${error.message}</div>`;
    }
}

// Load status distribution
async function loadStatusDistribution() {
    const content = document.getElementById('statusContent');
    content.innerHTML = '<div class="loading">Loading...</div>';

    try {
        const response = await fetch(`${API_BASE}/distribution/status`);
        const data = await response.json();

        if (data.error) {
            content.innerHTML = `<div class="error-message">${data.error}</div>`;
            return;
        }

        let html = '<table class="data-table"><thead><tr><th>Status</th><th>Count</th><th>%</th></tr></thead><tbody>';

        data.distribution.forEach(item => {
            const badge = getStatusBadge(item.status);
            html += `
                <tr>
                    <td>${badge}</td>
                    <td>${item.count || 0}</td>
                    <td>${item.percentage || 0}%</td>
                </tr>
            `;
        });

        html += '</tbody></table>';
        content.innerHTML = html;

    } catch (error) {
        content.innerHTML = `<div class="error-message">Error: ${error.message}</div>`;
    }
}

// Load category distribution
async function loadCategoryDistribution() {
    const content = document.getElementById('categoryContent');
    content.innerHTML = '<div class="loading">Loading...</div>';

    try {
        const response = await fetch(`${API_BASE}/distribution/category`);
        const data = await response.json();

        if (data.error) {
            content.innerHTML = `<div class="error-message">${data.error}</div>`;
            return;
        }

        let html = '<table class="data-table"><thead><tr><th>Category</th><th>Count</th></tr></thead><tbody>';

        data.distribution.forEach(item => {
            html += `
                <tr>
                    <td>${item.category || 'N/A'}</td>
                    <td>${item.count || 0}</td>
                </tr>
            `;
        });

        html += '</tbody></table>';
        content.innerHTML = html;

    } catch (error) {
        content.innerHTML = `<div class="error-message">Error: ${error.message}</div>`;
    }
}

// Helper: Get status badge
function getStatusBadge(status) {
    if (!status) return '<span class="badge">N/A</span>';

    const statusLower = status.toLowerCase();
    if (statusLower.includes('open')) {
        return `<span class="badge badge-open">${status}</span>`;
    } else if (statusLower.includes('closed') || statusLower.includes('resolved')) {
        return `<span class="badge badge-closed">${status}</span>`;
    } else {
        return `<span class="badge">${status}</span>`;
    }
}

// Helper: Get priority badge
function getPriorityBadge(priority) {
    if (!priority) return '<span class="badge">N/A</span>';

    const priorityLower = priority.toLowerCase();
    if (priorityLower.includes('high') || priorityLower.includes('critical') || priorityLower.includes('urgent')) {
        return `<span class="badge badge-high">${priority}</span>`;
    } else if (priorityLower.includes('medium') || priorityLower.includes('normal')) {
        return `<span class="badge badge-medium">${priority}</span>`;
    } else if (priorityLower.includes('low')) {
        return `<span class="badge badge-low">${priority}</span>`;
    } else {
        return `<span class="badge">${priority}</span>`;
    }
}

// Refresh all data
function refreshAll() {
    testConnection();
    loadSummary();
    loadRequests();
    loadTechnicians();
    loadCustomers();
    loadSLA();
    loadPeriodicStats();
}

async function loadPeriodicStats() {
    const container = document.getElementById('periodic-stats');
    if (!container) return;

    try {
        const response = await fetch('/api/manageengine/reports/periodic');
        const data = await response.json();

        let html = `
            <table class="data-table">
                <thead>
                    <tr>
                        <th>Period</th>
                        <th>Total Tickets</th>
                        <th>Closed</th>
                        <th>Open/Pending</th>
                        <th>Resolution Rate</th>
                    </tr>
                </thead>
                <tbody>
        `;

        const periods = [
            { id: 'weekly', label: 'Last 7 Days (Weekly)' },
            { id: 'monthly', label: 'This Month' },
            { id: 'quarterly', label: 'This Quarter' },
            { id: 'yearly', label: 'This Year' }
        ];

        periods.forEach(p => {
            const stats = data[p.id];
            const rate = stats.total > 0 ? ((stats.closed / stats.total) * 100).toFixed(1) : 0;
            html += `
                <tr>
                    <td><strong>${p.label}</strong></td>
                    <td>${stats.total}</td>
                    <td><span class="badge badge-closed">${stats.closed}</span></td>
                    <td><span class="badge badge-open">${stats.open}</span></td>
                    <td><strong>${rate}%</strong></td>
                </tr>
            `;
        });

        html += '</tbody></table>';
        container.innerHTML = html;

    } catch (error) {
        console.error('Error loading periodic stats:', error);
    }
}

async function triggerSync() {
    const btn = document.getElementById('syncBtn');
    if (!btn) return;
    const originalText = btn.innerText;

    try {
        btn.disabled = true;
        btn.innerText = '⏳ Syncing...';
        btn.style.opacity = '0.7';

        const resp = await fetch('/api/sync', { method: 'POST' });
        const data = await resp.json();

        if (data.status === 'success') {
            alert(`Sync Completed!\nInserted: ${data.stats.inserted}\nUpdated: ${data.stats.updated}`);
            refreshAll();
        } else {
            alert(`Sync Failed: ${data.message}`);
        }
    } catch (err) {
        alert(`Error: ${err.message}`);
    } finally {
        btn.disabled = false;
        btn.innerText = originalText;
        btn.style.opacity = '1';
    }
}
