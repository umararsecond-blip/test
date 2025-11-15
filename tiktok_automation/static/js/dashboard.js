/*
 * TikTok Automation Dashboard - JavaScript
 * Real-time updates via WebSocket, Chart.js visualizations, interactive UI
 */

// ═══════════════════════════════════════════════════════════════════════════════
// GLOBAL STATE & CONFIGURATION
// ═══════════════════════════════════════════════════════════════════════════════

const state = {
    socket: null,
    charts: {},
    devices: [],
    accounts: [],
    uploads: [],
    stats: {},
    filters: {
        accountStatus: 'all',
        accountSearch: ''
    }
};

// ═══════════════════════════════════════════════════════════════════════════════
// INITIALIZATION
// ═══════════════════════════════════════════════════════════════════════════════

document.addEventListener('DOMContentLoaded', () => {
    initializeWebSocket();
    setupEventListeners();
    initializeCharts();
    loadInitialData();
});

// ═══════════════════════════════════════════════════════════════════════════════
// WEBSOCKET CONNECTION
// ═══════════════════════════════════════════════════════════════════════════════

function initializeWebSocket() {
    state.socket = io();

    state.socket.on('connect', () => {
        console.log('✅ Connected to server');
        showToast('Connected to server', 'success');
        updateSystemStatus('running');
    });

    state.socket.on('disconnect', () => {
        console.log('❌ Disconnected from server');
        showToast('Disconnected from server', 'error');
        updateSystemStatus('disconnected');
    });

    state.socket.on('connected', (data) => {
        console.log('Server message:', data.message);
    });

    state.socket.on('status_update', (status) => {
        updateDashboardStatus(status);
    });

    state.socket.on('stats_update', (stats) => {
        updateStats(stats);
    });

    state.socket.on('uploads_update', (uploads) => {
        state.uploads = uploads;
        updateLiveUploads(uploads);
    });

    state.socket.on('devices_update', (devices) => {
        state.devices = devices;
        updateDevicesGrid(devices);
    });

    state.socket.on('success', (data) => {
        showToast(data.message, 'success');
    });

    state.socket.on('error', (data) => {
        showToast(data.message, 'error');
    });
}

// ═══════════════════════════════════════════════════════════════════════════════
// EVENT LISTENERS
// ═══════════════════════════════════════════════════════════════════════════════

function setupEventListeners() {
    // Refresh button
    document.getElementById('refresh-btn')?.addEventListener('click', () => {
        refreshAllData();
    });

    // Quick action buttons
    document.getElementById('start-all')?.addEventListener('click', () => {
        state.socket.emit('start_system');
    });

    document.getElementById('pause-all')?.addEventListener('click', () => {
        state.socket.emit('stop_system');
    });

    document.getElementById('export-stats')?.addEventListener('click', () => {
        exportStatistics();
    });

    // Account search & filter
    document.getElementById('account-search')?.addEventListener('input', (e) => {
        state.filters.accountSearch = e.target.value.toLowerCase();
        filterAccounts();
    });

    document.getElementById('account-filter')?.addEventListener('change', (e) => {
        state.filters.accountStatus = e.target.value;
        filterAccounts();
    });

    // Time filter buttons
    document.querySelectorAll('.time-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            document.querySelectorAll('.time-btn').forEach(b => b.classList.remove('active'));
            e.target.classList.add('active');
            const period = e.target.dataset.period;
            updateChartsForPeriod(period);
        });
    });
}

// ═══════════════════════════════════════════════════════════════════════════════
// DATA LOADING
// ═══════════════════════════════════════════════════════════════════════════════

async function loadInitialData() {
    try {
        // Load stats
        const statsRes = await fetch('/api/stats/today');
        const stats = await statsRes.json();
        updateStats(stats);

        // Load devices
        const devicesRes = await fetch('/api/devices');
        const devices = await devicesRes.json();
        state.devices = devices;
        updateDevicesGrid(devices);

        // Load accounts
        const accountsRes = await fetch('/api/accounts');
        const accounts = await accountsRes.json();
        state.accounts = accounts;
        updateAccountsTable(accounts);

        // Load recent uploads
        const uploadsRes = await fetch('/api/uploads/recent?limit=20');
        const uploads = await uploadsRes.json();
        state.uploads = uploads;
        updateLiveUploads(uploads);

        // Load chart data
        loadChartData();

    } catch (error) {
        console.error('Failed to load initial data:', error);
        showToast('Failed to load data', 'error');
    }
}

async function refreshAllData() {
    showToast('Refreshing data...', 'success');
    await loadInitialData();
}

// ═══════════════════════════════════════════════════════════════════════════════
// STATISTICS UPDATE
// ═══════════════════════════════════════════════════════════════════════════════

function updateStats(stats) {
    state.stats = stats;

    // Update hero stats
    updateElement('uploads-today', stats.total_uploads || 0);
    updateElement('success-rate', `${(stats.success_rate || 0).toFixed(1)}%`);
    updateElement('active-devices', stats.active_devices || 0);
    updateElement('active-accounts', stats.active_accounts || 0);

    // Update progress bar
    const target = 400;
    const percentage = Math.min((stats.total_uploads / target) * 100, 100);
    updateProgressBar('uploads-progress', percentage);

    // Update trend
    const trendElement = document.getElementById('success-trend');
    if (trendElement && stats.success_rate) {
        const trend = stats.success_rate >= 95 ? '↑ Excellent' : stats.success_rate >= 85 ? '→ Good' : '↓ Needs attention';
        trendElement.textContent = trend;
        trendElement.className = `stat-sub ${stats.success_rate >= 95 ? 'success-text' : stats.success_rate >= 85 ? '' : 'error-text'}`;
    }
}

function updateDashboardStatus(status) {
    if (status.stats) {
        updateStats(status.stats);
    }

    if (status.devices) {
        const devicesList = Object.values(status.devices);
        state.devices = devicesList;
        updateDevicesGrid(devicesList);
    }

    const running = status.running;
    updateSystemStatus(running ? 'running' : 'stopped');
}

function updateSystemStatus(status) {
    const statusPill = document.getElementById('system-status-pill');
    const statusDot = statusPill?.querySelector('.status-dot');
    const statusText = statusPill?.querySelector('.status-text');

    if (status === 'running') {
        statusDot?.classList.add('pulse');
        if (statusText) statusText.textContent = 'Running';
    } else if (status === 'stopped') {
        statusDot?.classList.remove('pulse');
        if (statusText) statusText.textContent = 'Stopped';
    } else {
        statusDot?.classList.remove('pulse');
        if (statusText) statusText.textContent = 'Disconnected';
    }
}

// ═══════════════════════════════════════════════════════════════════════════════
// DEVICES GRID
// ═══════════════════════════════════════════════════════════════════════════════

function updateDevicesGrid(devices) {
    const grid = document.getElementById('devices-grid');
    if (!grid) return;

    updateElement('devices-count', `${devices.length} devices connected`);

    if (devices.length === 0) {
        grid.innerHTML = '<div class="empty-state"><p>No devices connected</p></div>';
        return;
    }

    grid.innerHTML = devices.map(device => `
        <div class="device-card glass-card hover-lift">
            <div class="device-header">
                <div class="device-name">
                    <span class="device-icon">📱</span>
                    <span>${device.device_name || device.device_id}</span>
                </div>
                <span class="status-badge ${getStatusClass(device.status)}">${device.status || 'idle'}</span>
            </div>
            <div class="device-stats">
                <div class="device-stat">
                    <span class="stat-value">${device.account_count || 0}</span>
                    <span class="stat-label">Accounts</span>
                </div>
                <div class="device-stat">
                    <span class="stat-value">${device.total_uploads || 0}</span>
                    <span class="stat-label">Total</span>
                </div>
                <div class="device-stat">
                    <span class="stat-value">${device.successful_uploads || 0}</span>
                    <span class="stat-label">Success</span>
                </div>
            </div>
            ${device.current_account ? `
                <div class="device-progress">
                    <div class="progress-info">
                        <span>Current: ${device.current_account}</span>
                        <span>${device.status === 'uploading' ? 'Uploading...' : 'Idle'}</span>
                    </div>
                    <div class="progress-bar slim">
                        <div class="progress-fill animated" style="width: ${device.status === 'uploading' ? '65%' : '0%'}"></div>
                    </div>
                </div>
            ` : ''}
            <button class="device-action-btn" onclick="viewDeviceDetails('${device.device_id}')">View Details →</button>
        </div>
    `).join('');
}

function getStatusClass(status) {
    const statusMap = {
        'active': 'success',
        'uploading': 'success',
        'idle': 'idle',
        'error': 'error',
        'stopped': 'warning'
    };
    return statusMap[status] || 'idle';
}

function viewDeviceDetails(deviceId) {
    showToast(`Loading details for ${deviceId}...`, 'success');
    // Implement device details modal/page
}

// ═══════════════════════════════════════════════════════════════════════════════
// LIVE UPLOADS
// ═══════════════════════════════════════════════════════════════════════════════

function updateLiveUploads(uploads) {
    const container = document.getElementById('live-uploads');
    if (!container) return;

    const activeUploads = uploads.filter(u => u.status === 'processing');

    updateElement('live-uploads-count', `${activeUploads.length} videos uploading`);

    if (activeUploads.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <svg width="64" height="64" viewBox="0 0 64 64" fill="none" stroke="currentColor" opacity="0.3">
                    <path d="M16 32h32M32 16v32" stroke-width="3" stroke-linecap="round"/>
                </svg>
                <p>No active uploads</p>
            </div>
        `;
        return;
    }

    container.innerHTML = activeUploads.slice(0, 10).map(upload => {
        const progress = Math.floor(Math.random() * 100); // Simulated progress
        return `
            <div class="upload-item glass-card">
                <div class="upload-icon">
                    <div class="spinner"></div>
                </div>
                <div class="upload-info">
                    <p class="upload-title">${upload.video_filename || 'Unknown'}</p>
                    <p class="upload-meta">${upload.device_id} • ${upload.account_name}</p>
                </div>
                <div class="circular-progress">
                    <svg viewBox="0 0 36 36">
                        <circle cx="18" cy="18" r="16" class="circle-bg"/>
                        <circle cx="18" cy="18" r="16" class="circle"
                                stroke-dasharray="${progress}, 100"/>
                    </svg>
                    <div class="percentage">${progress}%</div>
                </div>
                <div class="upload-time">
                    <span>${Math.floor(Math.random() * 60)}s</span>
                </div>
            </div>
        `;
    }).join('');
}

// ═══════════════════════════════════════════════════════════════════════════════
// ACCOUNTS TABLE
// ═══════════════════════════════════════════════════════════════════════════════

function updateAccountsTable(accounts) {
    const tbody = document.getElementById('accounts-tbody');
    if (!tbody) return;

    if (accounts.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="7" style="text-align: center; padding: 40px;">
                    <div class="empty-state">
                        <p>No accounts found</p>
                    </div>
                </td>
            </tr>
        `;
        return;
    }

    tbody.innerHTML = accounts.slice(0, 20).map(account => {
        const initials = account.account_name.substring(0, 2).toUpperCase();
        const lastUpload = account.last_upload ? formatTimeAgo(account.last_upload) : 'Never';

        return `
            <tr class="account-row">
                <td>
                    <div class="account-cell">
                        <div class="account-avatar">${initials}</div>
                        <span>${account.account_name}</span>
                    </div>
                </td>
                <td>${account.device_id || 'N/A'}</td>
                <td><span class="status-badge ${getStatusClass(account.status)}">${account.status || 'idle'}</span></td>
                <td><span class="badge">${account.uploads_today || 0}</span></td>
                <td>${account.total_uploads || 0}</td>
                <td>${lastUpload}</td>
                <td><button class="icon-btn" onclick="viewAccountDetails('${account.account_name}')">→</button></td>
            </tr>
        `;
    }).join('');
}

function filterAccounts() {
    let filtered = state.accounts;

    // Filter by search
    if (state.filters.accountSearch) {
        filtered = filtered.filter(acc =>
            acc.account_name.toLowerCase().includes(state.filters.accountSearch)
        );
    }

    // Filter by status
    if (state.filters.accountStatus !== 'all') {
        filtered = filtered.filter(acc => acc.status === state.filters.accountStatus);
    }

    updateAccountsTable(filtered);
}

function viewAccountDetails(accountName) {
    showToast(`Loading details for ${accountName}...`, 'success');
    // Implement account details modal/page
}

// ═══════════════════════════════════════════════════════════════════════════════
// CHARTS
// ═══════════════════════════════════════════════════════════════════════════════

function initializeCharts() {
    Chart.defaults.color = '#98989D';
    Chart.defaults.borderColor = 'rgba(255, 255, 255, 0.1)';
    Chart.defaults.font.family = '-apple-system, BlinkMacSystemFont, Inter, sans-serif';

    // Upload Trends Chart
    const uploadCtx = document.getElementById('upload-chart')?.getContext('2d');
    if (uploadCtx) {
        state.charts.upload = new Chart(uploadCtx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Uploads',
                    data: [],
                    borderColor: '#0A84FF',
                    backgroundColor: 'rgba(10, 132, 255, 0.1)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4
                }]
            },
            options: getChartOptions()
        });
    }

    // Device Performance Chart
    const deviceCtx = document.getElementById('device-chart')?.getContext('2d');
    if (deviceCtx) {
        state.charts.device = new Chart(deviceCtx, {
            type: 'bar',
            data: {
                labels: [],
                datasets: [{
                    label: 'Uploads per Device',
                    data: [],
                    backgroundColor: 'rgba(48, 209, 88, 0.5)',
                    borderColor: '#30D158',
                    borderWidth: 1
                }]
            },
            options: getChartOptions()
        });
    }

    // Success Rate Chart
    const successCtx = document.getElementById('success-chart')?.getContext('2d');
    if (successCtx) {
        state.charts.success = new Chart(successCtx, {
            type: 'doughnut',
            data: {
                labels: ['Success', 'Failed'],
                datasets: [{
                    data: [0, 0],
                    backgroundColor: ['#30D158', '#FF453A'],
                    borderWidth: 0
                }]
            },
            options: {
                ...getChartOptions(),
                cutout: '70%'
            }
        });
    }

    // Peak Hours Chart
    const hoursCtx = document.getElementById('hours-chart')?.getContext('2d');
    if (hoursCtx) {
        state.charts.hours = new Chart(hoursCtx, {
            type: 'bar',
            data: {
                labels: Array.from({length: 24}, (_, i) => `${i}:00`),
                datasets: [{
                    label: 'Uploads by Hour',
                    data: Array(24).fill(0),
                    backgroundColor: 'rgba(191, 90, 242, 0.5)',
                    borderColor: '#BF5AF2',
                    borderWidth: 1
                }]
            },
            options: getChartOptions()
        });
    }
}

function getChartOptions() {
    return {
        responsive: true,
        maintainAspectRatio: true,
        plugins: {
            legend: {
                display: false
            }
        },
        scales: {
            y: {
                beginAtZero: true,
                grid: {
                    color: 'rgba(255, 255, 255, 0.05)'
                }
            },
            x: {
                grid: {
                    display: false
                }
            }
        }
    };
}

async function loadChartData() {
    try {
        // Load stats for charts
        const rangeRes = await fetch('/api/stats/range?start=2024-01-01');
        const rangeData = await rangeRes.json();

        // Update upload trends chart
        if (state.charts.upload && rangeData.length > 0) {
            state.charts.upload.data.labels = rangeData.map(d => d.date).slice(-7);
            state.charts.upload.data.datasets[0].data = rangeData.map(d => d.total).slice(-7);
            state.charts.upload.update();
        }

        // Load device performance
        const deviceRes = await fetch('/api/stats/devices');
        const deviceData = await deviceRes.json();

        if (state.charts.device && deviceData.length > 0) {
            state.charts.device.data.labels = deviceData.map(d => d.device_id);
            state.charts.device.data.datasets[0].data = deviceData.map(d => d.total_uploads);
            state.charts.device.update();
        }

        // Update success rate chart
        if (state.charts.success && state.stats) {
            const successful = state.stats.successful_uploads || 0;
            const failed = state.stats.failed_uploads || 0;
            state.charts.success.data.datasets[0].data = [successful, failed];
            state.charts.success.update();
        }

    } catch (error) {
        console.error('Failed to load chart data:', error);
    }
}

function updateChartsForPeriod(period) {
    showToast(`Loading ${period} data...`, 'success');
    loadChartData();
}

// ═══════════════════════════════════════════════════════════════════════════════
// UTILITY FUNCTIONS
// ═══════════════════════════════════════════════════════════════════════════════

function updateElement(id, value) {
    const element = document.getElementById(id);
    if (element) element.textContent = value;
}

function updateProgressBar(id, percentage) {
    const element = document.getElementById(id);
    if (element) element.style.width = `${percentage}%`;
}

function showToast(message, type = 'success') {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor">
            ${type === 'success' ? '<path d="M5 10l3 3 7-7" stroke-width="2"/>' :
              type === 'error' ? '<path d="M5 5l10 10M15 5l-10 10" stroke-width="2"/>' :
              '<path d="M10 5v6M10 14v1" stroke-width="2"/>'}
        </svg>
        <span>${message}</span>
    `;

    container.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

function formatTimeAgo(timestamp) {
    const now = new Date();
    const time = new Date(timestamp);
    const seconds = Math.floor((now - time) / 1000);

    if (seconds < 60) return `${seconds}s ago`;
    if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`;
    if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`;
    return `${Math.floor(seconds / 86400)}d ago`;
}

function exportStatistics() {
    showToast('Exporting statistics...', 'success');
    // Implement CSV export
    const csvData = generateCSV(state.stats);
    downloadCSV(csvData, 'tiktok_stats.csv');
}

function generateCSV(data) {
    return `Date,Total Uploads,Successful,Failed,Success Rate\n${new Date().toISOString()},${data.total_uploads},${data.successful_uploads},${data.failed_uploads},${data.success_rate}%`;
}

function downloadCSV(csv, filename) {
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    window.URL.revokeObjectURL(url);
}

// ═══════════════════════════════════════════════════════════════════════════════
// AUTO-REFRESH
// ═══════════════════════════════════════════════════════════════════════════════

setInterval(() => {
    state.socket.emit('request_status');
}, 5000); // Request status every 5 seconds
