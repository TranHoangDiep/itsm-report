// Dashboard JavaScript - API Integration and UI Logic

const API_BASE_URL = window.location.origin + '/api';

// Utility Functions
const formatDate = (dateString) => {
    if (!dateString) return 'N/A';
    const date = new Date(dateString);
    return date.toLocaleString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
};

const formatPriority = (priority) => {
    const badges = {
        'critical': '<span class="badge critical">Critical</span>',
        'high': '<span class="badge high">High</span>',
        'medium': '<span class="badge medium">Medium</span>',
        'low': '<span class="badge low">Low</span>'
    };
    return badges[priority] || priority;
};

const formatStatus = (status) => {
    const badges = {
        'new': '<span class="badge new">New</span>',
        'in_progress': '<span class="badge in_progress">In Progress</span>',
        'pending': '<span class="badge pending">Pending</span>',
        'resolved': '<span class="badge resolved">Resolved</span>',
        'closed': '<span class="badge closed">Closed</span>'
    };
    return badges[status] || status;
};

const formatSLA = (sla) => {
    const badges = {
        'within_sla': '<span class="badge within_sla">Within SLA</span>',
        'breached_sla': '<span class="badge breached_sla">Breached</span>'
    };
    return badges[sla] || sla;
};

// API Calls
const api = {
    async getSummary() {
        const response = await fetch(`${API_BASE_URL}/report/summary`);
        if (!response.ok) throw new Error('Failed to fetch summary');
        return await response.json();
    },

    async getSLAReport() {
        const response = await fetch(`${API_BASE_URL}/report/sla`);
        if (!response.ok) throw new Error('Failed to fetch SLA report');
        return await response.json();
    },

    async getServiceReport() {
        const response = await fetch(`${API_BASE_URL}/report/by-service`);
        if (!response.ok) throw new Error('Failed to fetch service report');
        return await response.json();
    },

    async getTopSystems() {
        const response = await fetch(`${API_BASE_URL}/report/top-systems?limit=10`);
        if (!response.ok) throw new Error('Failed to fetch top systems');
        return await response.json();
    },

    async getTickets(filters = {}) {
        const params = new URLSearchParams(filters);
        const response = await fetch(`${API_BASE_URL}/tickets?${params}`);
        if (!response.ok) throw new Error('Failed to fetch tickets');
        return await response.json();
    },

    async getTicket(ticketId) {
        const response = await fetch(`${API_BASE_URL}/tickets/${ticketId}`);
        if (!response.ok) throw new Error('Failed to fetch ticket');
        return await response.json();
    },

    async getSystemOverview() {
        const response = await fetch(`${API_BASE_URL}/report/system-overview`);
        if (!response.ok) throw new Error('Failed to fetch system overview');
        return await response.json();
    },

    async getCustomerOverview(filters = {}) {
        const params = new URLSearchParams(filters);
        const response = await fetch(`${API_BASE_URL}/report/customer-overview?${params}`);
        if (!response.ok) throw new Error('Failed to fetch customer overview');
        return await response.json();
    },

    async getEngineerOverview(filters = {}) {
        const params = new URLSearchParams(filters);
        const response = await fetch(`${API_BASE_URL}/report/engineer-overview?${params}`);
        if (!response.ok) throw new Error('Failed to fetch engineer overview');
        return await response.json();
    }
};

// Dashboard Functions
const dashboard = {
    async loadOverview() {
        try {
            // Load all overview data in parallel
            const [systemData, customerData, engineerData] = await Promise.all([
                api.getSystemOverview(),
                api.getCustomerOverview(),
                api.getEngineerOverview()
            ]);

            // Update system overview cards
            this.updateSystemCards(systemData);

            // Render customer and engineer tables
            this.renderCustomerTable(customerData.customers || []);
            this.renderEngineerTable(engineerData.engineers || []);

            // Render charts
            this.renderCustomerChart(customerData.customers || []);
            this.renderEngineerChart(engineerData.engineers || []);
            this.renderStatusChart(systemData.status_breakdown || {});
            this.renderPriorityChart(systemData.priority_breakdown || {});

        } catch (error) {
            console.error('Error loading overview:', error);
            this.showError('Failed to load overview data');
        }
    },

    updateSystemCards(data) {
        document.getElementById('total-customers').textContent = data.total_customers || 0;
        document.getElementById('active-customers').textContent = data.active_customers || 0;
        document.getElementById('total-engineers').textContent = data.total_engineers || 0;
        document.getElementById('total-tickets').textContent = data.total_tickets || 0;
        document.getElementById('open-tickets').textContent = data.open_tickets || 0;
        document.getElementById('closed-tickets').textContent =
            (data.status_breakdown?.closed || 0) + (data.status_breakdown?.resolved || 0);
    },

    renderCustomerTable(customers) {
        const tbody = document.getElementById('customer-tbody');

        if (!customers || customers.length === 0) {
            tbody.innerHTML = '<tr><td colspan="7" style="text-align:center;padding:2rem;color:#6b7280;">No customer data available</td></tr>';
            return;
        }

        tbody.innerHTML = customers.map(customer => {
            const status = customer.status_breakdown || {};
            return `
                <tr>
                    <td><strong>${customer.customer_name}</strong><br><small style="color:#6b7280;">${customer.customer_code}</small></td>
                    <td><strong>${customer.total_tickets}</strong></td>
                    <td>${status.new || 0}</td>
                    <td>${status.in_progress || 0}</td>
                    <td>${status.pending || 0}</td>
                    <td>${status.resolved || 0}</td>
                    <td>${status.closed || 0}</td>
                </tr>
            `;
        }).join('');
    },

    renderEngineerTable(engineers) {
        const tbody = document.getElementById('engineer-tbody');

        if (!engineers || engineers.length === 0) {
            tbody.innerHTML = '<tr><td colspan="7" style="text-align:center;padding:2rem;color:#6b7280;">No engineer data available</td></tr>';
            return;
        }

        tbody.innerHTML = engineers.map(engineer => {
            const status = engineer.status_breakdown || {};
            return `
                <tr>
                    <td><strong>${engineer.engineer_name}</strong></td>
                    <td><strong>${engineer.total_tickets}</strong></td>
                    <td>${status.new || 0}</td>
                    <td>${status.in_progress || 0}</td>
                    <td>${status.pending || 0}</td>
                    <td>${status.resolved || 0}</td>
                    <td>${status.closed || 0}</td>
                </tr>
            `;
        }).join('');
    },

    renderCustomerChart(customers) {
        const ctx = document.getElementById('customerChart');
        if (!ctx) return;

        // Get top 10 customers by ticket count
        const top10 = customers.slice(0, 10);

        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: top10.map(c => c.customer_name),
                datasets: [{
                    label: 'Total Tickets',
                    data: top10.map(c => c.total_tickets),
                    backgroundColor: '#2563eb'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    y: { beginAtZero: true }
                }
            }
        });
    },

    renderEngineerChart(engineers) {
        const ctx = document.getElementById('engineerChart');
        if (!ctx) return;

        // Get top 10 engineers by ticket count
        const top10 = engineers.slice(0, 10);

        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: top10.map(e => e.engineer_name),
                datasets: [{
                    label: 'Total Tickets',
                    data: top10.map(e => e.total_tickets),
                    backgroundColor: '#10b981'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    y: { beginAtZero: true }
                }
            }
        });
    },

    async loadSummary() {
        try {
            const data = await api.getSummary();

            // Update stat cards
            document.getElementById('total-tickets').textContent = data.total_tickets || 0;
            document.getElementById('open-tickets').textContent = data.open_tickets || 0;
            document.getElementById('closed-tickets').textContent = data.closed_tickets || 0;

            if (data.sla_compliance) {
                document.getElementById('sla-rate').textContent =
                    `${data.sla_compliance.compliance_rate}%`;
            }

            // Update charts
            if (data.by_status) {
                this.renderStatusChart(data.by_status);
            }

            if (data.by_priority) {
                this.renderPriorityChart(data.by_priority);
            }

        } catch (error) {
            console.error('Error loading summary:', error);
            this.showError('Failed to load summary data');
        }
    },

    renderStatusChart(data) {
        const ctx = document.getElementById('statusChart');
        if (!ctx) return;

        new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: Object.keys(data).map(k => k.replace('_', ' ').toUpperCase()),
                datasets: [{
                    data: Object.values(data),
                    backgroundColor: [
                        '#3b82f6', // new
                        '#f59e0b', // in_progress
                        '#ef4444', // pending
                        '#10b981', // resolved
                        '#6b7280'  // closed
                    ]
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom'
                    }
                }
            }
        });
    },

    renderPriorityChart(data) {
        const ctx = document.getElementById('priorityChart');
        if (!ctx) return;

        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: Object.keys(data).map(k => k.toUpperCase()),
                datasets: [{
                    label: 'Tickets',
                    data: Object.values(data),
                    backgroundColor: [
                        '#10b981', // low
                        '#f59e0b', // medium
                        '#ef4444', // high
                        '#dc2626'  // critical
                    ]
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    },

    async loadTickets(filters = {}) {
        try {
            const tbody = document.getElementById('tickets-tbody');
            tbody.innerHTML = '<tr><td colspan="7" class="loading">Loading...</td></tr>';

            const data = await api.getTickets(filters);

            if (!data.tickets || data.tickets.length === 0) {
                tbody.innerHTML = '<tr><td colspan="7" style="text-align:center;padding:2rem;color:#6b7280;">No tickets found</td></tr>';
                return;
            }

            tbody.innerHTML = data.tickets.map(ticket => `
                <tr>
                    <td><a href="#" onclick="dashboard.viewTicket('${ticket.ticket_id}'); return false;" style="color:#2563eb;text-decoration:none;">${ticket.ticket_id}</a></td>
                    <td>${formatPriority(ticket.priority)}</td>
                    <td>${formatStatus(ticket.status)}</td>
                    <td>${ticket.service_name || 'N/A'}</td>
                    <td>${ticket.assigned_engineer || 'Unassigned'}</td>
                    <td>${formatSLA(ticket.sla_state)}</td>
                    <td>${formatDate(ticket.created_time)}</td>
                </tr>
            `).join('');

            // Update pagination info
            if (data.pagination) {
                document.getElementById('pagination-info').textContent =
                    `Showing ${data.tickets.length} of ${data.pagination.total} tickets`;
            }

        } catch (error) {
            console.error('Error loading tickets:', error);
            this.showError('Failed to load tickets');
        }
    },

    async loadSLAReport() {
        try {
            const data = await api.getSLAReport();

            // Update overall compliance
            if (data.overall_compliance) {
                document.getElementById('overall-compliance').textContent =
                    `${data.overall_compliance.compliance_rate}%`;
                document.getElementById('within-sla-count').textContent =
                    data.overall_compliance.within_sla || 0;
                document.getElementById('breached-sla-count').textContent =
                    data.overall_compliance.breached_sla || 0;
            }

            // Render SLA by priority chart
            if (data.by_priority) {
                this.renderSLAByPriorityChart(data.by_priority);
            }

        } catch (error) {
            console.error('Error loading SLA report:', error);
            this.showError('Failed to load SLA report');
        }
    },

    renderSLAByPriorityChart(data) {
        const ctx = document.getElementById('slaByPriorityChart');
        if (!ctx) return;

        const priorities = Object.keys(data);
        const withinSLA = priorities.map(p => data[p].within_sla || 0);
        const breachedSLA = priorities.map(p => data[p].breached_sla || 0);

        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: priorities.map(p => p.toUpperCase()),
                datasets: [
                    {
                        label: 'Within SLA',
                        data: withinSLA,
                        backgroundColor: '#10b981'
                    },
                    {
                        label: 'Breached SLA',
                        data: breachedSLA,
                        backgroundColor: '#ef4444'
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    x: { stacked: true },
                    y: { stacked: true, beginAtZero: true }
                }
            }
        });
    },

    applyFilters() {
        const filters = {};

        const status = document.getElementById('filter-status')?.value;
        if (status) filters.status = status;

        const priority = document.getElementById('filter-priority')?.value;
        if (priority) filters.priority = priority;

        const service = document.getElementById('filter-service')?.value;
        if (service) filters.service_name = service;

        this.loadTickets(filters);
    },

    clearFilters() {
        document.getElementById('filter-status').value = '';
        document.getElementById('filter-priority').value = '';
        document.getElementById('filter-service').value = '';
        this.loadTickets();
    },

    async viewTicket(ticketId) {
        try {
            const ticket = await api.getTicket(ticketId);
            // Show ticket details in modal or new page
            alert(`Ticket Details:\n\nID: ${ticket.ticket_id}\nStatus: ${ticket.status}\nPriority: ${ticket.priority}\nDescription: ${ticket.description}`);
        } catch (error) {
            console.error('Error viewing ticket:', error);
            this.showError('Failed to load ticket details');
        }
    },

    showError(message) {
        // Simple error display - can be enhanced with toast notifications
        console.error(message);
        alert(message);
    },

    async refresh() {
        const currentPage = window.location.pathname;

        if (currentPage.includes('index') || currentPage === '/') {
            await this.loadSummary();
        } else if (currentPage.includes('tickets')) {
            await this.loadTickets();
        } else if (currentPage.includes('sla')) {
            await this.loadSLAReport();
        }
    }
};

// Auto-refresh every 5 minutes
setInterval(() => {
    dashboard.refresh();
}, 5 * 60 * 1000);
