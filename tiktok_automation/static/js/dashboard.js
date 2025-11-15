/* ═══════════════════════════════════════════════════════════════════════════
   TikTok Automation Dashboard - Interactive JavaScript
   Real-time updates via WebSocket, smooth animations, Chart.js visualization
   ═══════════════════════════════════════════════════════════════════════════ */

// Global state
const state = {
    socket: null,
    charts: {},
    currentPage: 1,
    accountsPerPage: 20,
    chartPeriod: 7,
    searchQuery: '',
    statusFilter: ''
};

/* ═══════════════════════════════════════════════════════════════════════════
   INITIALIZATION
   ═══════════════════════════════════════════════════════════════════════════ */

document.addEventListener('DOMContentLoaded', () => {
    console.log('🚀 TikTok Automation Dashboard Initializing...');

    // Initialize WebSocket
    initWebSocket();

    // Initialize event listeners
    initEventListeners();

    // Initialize charts
    initCharts();

    // Load initial data
    loadDashboardData();

    console.log('✅ Dashboard Ready!');
});

/* ═══════════════════════════════════════════════════════════════════════════
   WEBSOCKET CONNECTION
   ═══════════════════════════════════════════════════════════════════════════ */

function initWebSocket() {
    state.socket = io();

    state.socket.on('connect', () => {
        console.log('✅ WebSocket Connected');
        showToast('Connected to server', 'success');
        updateSystemStatus('Running', true);
    });

    state.socket.on('disconnect', () => {
        console.log('❌ WebSocket Disconnected');
        showToast('Disconnected from server', 'error');
        updateSystemStatus('Disconnected', false);
    });

    state.socket.on('initial_data', (data) => {
        console.log('📊 Received initial data');
        updateDashboard(data);
    });

    state.socket.on('update', (data) => {
        console.log('🔄 Received update');
        updateDashboard(data);
    });
}

/* ═══════════════════════════════════════════════════════════════════════════
   EVENT LISTENERS
   ═══════════════════════════════════════════════════════════════════════════ */

function initEventListeners() {
    // Refresh button
    document.getElementById('refresh-btn')?.addEventListener('click', () => {
        loadDashboardData();
        showToast('Refreshed', 'info');
    });

    // Control buttons
    document.getElementById('start-all')?.addEventListener('click', startAll);
    document.getElementById('pause-all')?.addEventListener('click', pauseAll);
    document.getElementById('export-stats')?.addEventListener('click', exportStats);

    // Account search
    document.getElementById('account-search')?.addEventListener('input', (e) => {
        state.searchQuery = e.target.value;
        state.currentPage = 1;
        loadAccounts();
    });

    // Account filter
    document.getElementById('account-filter')?.addEventListener('change', (e) => {
        state.statusFilter = e.target.value;
        state.currentPage = 1;
        loadAccounts();
    });

    // Chart time filters
    document.querySelectorAll('.time-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            document.querySelectorAll('.time-btn').forEach(b => b.classList.remove('active'));
            e.target.classList.add('active');
            state.chartPeriod = parseInt(e.target.dataset.period);
            loadChartData();
        });
    });
}

/* ═══════════════════════════════════════════════════════════════════════════
   DATA LOADING
   ═══════════════════════════════════════════════════════════════════════════ */

async function loadDashboardData() {
    try {
        showLoading(true);

        // Load all data in parallel
        await Promise.all([
            loadTodayStats(),
            loadDevices(),
            loadAccounts(),
            loadActiveUploads(),
            loadChartData()
        ]);

        showLoading(false);
    } catch (error) {
        console.error('Error loading dashboard data:', error);
        showToast('Failed to load data', 'error');
        showLoading(false);
    }
}

async function loadTodayStats() {
    try {
        const response = await fetch('/api/today');
        const data = await response.json();

        if (data.success && data.today) {
            updateHeroStats(data.today);
        }
    } catch (error) {
        console.error('Error loading today stats:', error);
    }
}

async function loadDevices() {
    try {
        const response = await fetch('/api/devices');
        const data = await response.json();

        if (data.success) {
            updateDevicesSection(data.devices);
        }
    } catch (error) {
        console.error('Error loading devices:', error);
    }
}

async function loadAccounts() {
    try {
        const params = new URLSearchParams({
            page: state.currentPage,
            per_page: state.accountsPerPage
        });

        if (state.statusFilter) {
            params.append('status', state.statusFilter);
        }

        const response = await fetch(`/api/accounts?${params}`);
        const data = await response.json();

        if (data.success) {
            updateAccountsTable(data.accounts);
            updatePagination(data.page, data.total_pages);
        }
    } catch (error) {
        console.error('Error loading accounts:', error);
    }
}

async function loadActiveUploads() {
    try {
        const response = await fetch('/api/uploads?status=uploading&limit=20');
        const data = await response.json();

        if (data.success) {
            updateActiveUploads(data.uploads);
        }
    } catch (error) {
        console.error('Error loading active uploads:', error);
    }
}

async function loadChartData() {
    try {
        const response = await fetch(`/api/statistics?days=${state.chartPeriod}`);
        const data = await response.json();

        if (data.success) {
            updateCharts(data.statistics);
        }
    } catch (error) {
        console.error('Error loading chart data:', error);
    }
}

/* ═══════════════════════════════════════════════════════════════════════════
   UPDATE FUNCTIONS
   ═══════════════════════════════════════════════════════════════════════════ */

function updateDashboard(data) {
    if (data.today_stats) {
        updateHeroStats(data.today_stats);
    }

    if (data.devices) {
        updateDevicesSection(data.devices);
    }

    if (data.active_uploads) {
        updateActiveUploads(data.active_uploads);
    }

    if (data.upload_trends) {
        updateCharts(data.upload_trends);
    }
}

function updateHeroStats(stats) {
    // Uploads Today
    animateNumber('uploads-today', stats.total_uploads || 0);
    document.getElementById('uploads-total').textContent = `of ${stats.total_uploads || 0} total`;

    const uploadProgress = stats.total_uploads ? (stats.successful_uploads / stats.total_uploads * 100) : 0;
    document.getElementById('uploads-progress').style.width = `${uploadProgress}%`;

    // Success Rate
    const successRate = stats.success_rate || 0;
    animateNumber('success-rate', successRate, '%');

    // Active Devices
    animateNumber('active-devices', stats.active_devices || 0);
    document.getElementById('total-devices').textContent = `of ${stats.active_devices || 0} connected`;

    // Active Accounts
    animateNumber('active-accounts', stats.active_accounts || 0);
    document.getElementById('total-accounts').textContent = `of 100 accounts`;
}

function updateDevicesSection(devices) {
    const grid = document.getElementById('devices-grid');
    if (!grid) return;

    document.getElementById('devices-subtitle').textContent =
        `${devices.length} devices connected`;

    grid.innerHTML = devices.map(device => createDeviceCard(device)).join('');
}

function createDeviceCard(device) {
    const statusClass = device.status === 'active' ? 'success' : 'idle';
    const successRate = device.total_uploads > 0
        ? (device.successful_uploads / device.total_uploads * 100).toFixed(1)
        : 100;

    return `
        <div class="device-card glass-card hover-lift">
            <div class="device-header">
                <div class="device-name">
                    <span class="device-icon">${device.icon || '📱'}</span>
                    <span>${device.name}</span>
                </div>
                <span class="status-badge ${statusClass}">${device.status}</span>
            </div>
            <div class="device-stats">
                <div class="device-stat">
                    <span class="stat-value">${device.queue_size || 0}</span>
                    <span class="stat-label">Queue</span>
                </div>
                <div class="device-stat">
                    <span class="stat-value">${device.successful_uploads || 0}</span>
                    <span class="stat-label">Today</span>
                </div>
                <div class="device-stat">
                    <span class="stat-value">${successRate}%</span>
                    <span class="stat-label">Success</span>
                </div>
            </div>
            <div class="device-progress">
                <div class="progress-info">
                    <span>${device.worker_status || 'Idle'}</span>
                    <span>${device.queue_size || 0} tasks</span>
                </div>
                <div class="progress-bar slim">
                    <div class="progress-fill animated" style="width: ${device.queue_size ? 50 : 0}%"></div>
                </div>
            </div>
        </div>
    `;
}

function updateActiveUploads(uploads) {
    const container = document.getElementById('live-uploads');
    if (!container) return;

    document.getElementById('uploads-subtitle').textContent =
        uploads.length > 0 ? `${uploads.length} videos uploading` : 'No active uploads';

    if (uploads.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <svg width="64" height="64" viewBox="0 0 64 64" fill="none">
                    <circle cx="32" cy="32" r="30" stroke="currentColor" stroke-width="2" opacity="0.3"/>
                    <path d="M32 20V44M20 32H44" stroke="currentColor" stroke-width="2"/>
                </svg>
                <p>No active uploads</p>
            </div>
        `;
    } else {
        container.innerHTML = uploads.map(upload => createUploadItem(upload)).join('');
    }
}

function createUploadItem(upload) {
    return `
        <div class="upload-item glass-card">
            <div class="upload-icon">
                <div class="spinner"></div>
            </div>
            <div class="upload-info">
                <p class="upload-title">${upload.video_name}</p>
                <p class="upload-meta">${upload.device_id} • ${upload.account_id}</p>
            </div>
            <div class="upload-time">
                <span>Uploading...</span>
            </div>
        </div>
    `;
}

function updateAccountsTable(accounts) {
    const tbody = document.getElementById('accounts-tbody');
    if (!tbody) return;

    if (accounts.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="7" style="text-align: center; padding: 40px;">
                    <span style="color: var(--color-text-secondary);">No accounts found</span>
                </td>
            </tr>
        `;
        return;
    }

    tbody.innerHTML = accounts.map(account => createAccountRow(account)).join('');
}

function createAccountRow(account) {
    const statusClass = account.status === 'active' ? 'success' : 'idle';
    const initials = account.username.substring(0, 2).toUpperCase();
    const lastUpload = account.last_upload
        ? formatTimeAgo(account.last_upload)
        : 'Never';

    return `
        <tr class="account-row">
            <td>
                <div class="account-cell">
                    <div class="account-avatar">${initials}</div>
                    <span>${account.username}</span>
                </div>
            </td>
            <td>${account.device_id}</td>
            <td><span class="status-badge ${statusClass}">${account.status}</span></td>
            <td><span class="badge">${account.today_uploads}/${account.daily_limit}</span></td>
            <td>${account.total_uploads || 0}</td>
            <td>${lastUpload}</td>
            <td><button class="icon-btn">→</button></td>
        </tr>
    `;
}

function updatePagination(currentPage, totalPages) {
    const container = document.getElementById('accounts-pagination');
    if (!container) return;

    let pages = [];

    // Always show first page
    pages.push(1);

    // Show pages around current page
    for (let i = Math.max(2, currentPage - 1); i <= Math.min(totalPages - 1, currentPage + 1); i++) {
        pages.push(i);
    }

    // Always show last page
    if (totalPages > 1) {
        pages.push(totalPages);
    }

    // Remove duplicates and sort
    pages = [...new Set(pages)].sort((a, b) => a - b);

    container.innerHTML = `
        <button class="page-btn" onclick="changePage(${currentPage - 1})" ${currentPage === 1 ? 'disabled' : ''}>←</button>
        ${pages.map(page => {
            const isActive = page === currentPage ? 'active' : '';
            return `<button class="page-btn ${isActive}" onclick="changePage(${page})">${page}</button>`;
        }).join('')}
        <button class="page-btn" onclick="changePage(${currentPage + 1})" ${currentPage === totalPages ? 'disabled' : ''}>→</button>
    `;
}

/* ═══════════════════════════════════════════════════════════════════════════
   CHARTS
   ═══════════════════════════════════════════════════════════════════════════ */

function initCharts() {
    const chartConfig = {
        responsive: true,
        maintainAspectRatio: true,
        plugins: {
            legend: {
                labels: {
                    color: '#98989D',
                    font: { family: 'Inter, sans-serif' }
                }
            }
        },
        scales: {
            y: {
                ticks: { color: '#98989D' },
                grid: { color: 'rgba(255, 255, 255, 0.05)' }
            },
            x: {
                ticks: { color: '#98989D' },
                grid: { color: 'rgba(255, 255, 255, 0.05)' }
            }
        }
    };

    // Upload Trends Chart
    const uploadCtx = document.getElementById('upload-chart')?.getContext('2d');
    if (uploadCtx) {
        state.charts.upload = new Chart(uploadCtx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Total Uploads',
                    data: [],
                    borderColor: '#0A84FF',
                    backgroundColor: 'rgba(10, 132, 255, 0.1)',
                    tension: 0.4,
                    fill: true
                }]
            },
            options: chartConfig
        });
    }

    // Success Rate Chart
    const successCtx = document.getElementById('success-chart')?.getContext('2d');
    if (successCtx) {
        state.charts.success = new Chart(successCtx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Success Rate (%)',
                    data: [],
                    borderColor: '#30D158',
                    backgroundColor: 'rgba(48, 209, 88, 0.1)',
                    tension: 0.4,
                    fill: true
                }]
            },
            options: chartConfig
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
                    label: 'Successful Uploads',
                    data: [],
                    backgroundColor: '#0A84FF'
                }]
            },
            options: chartConfig
        });
    }
}

function updateCharts(statistics) {
    if (!statistics || statistics.length === 0) return;

    // Sort by date
    statistics.sort((a, b) => new Date(a.date) - new Date(b.date));

    const dates = statistics.map(s => formatDate(s.date));
    const totals = statistics.map(s => s.total_uploads || 0);
    const successRates = statistics.map(s => s.success_rate || 0);

    // Update Upload Trends
    if (state.charts.upload) {
        state.charts.upload.data.labels = dates;
        state.charts.upload.data.datasets[0].data = totals;
        state.charts.upload.update('none');
    }

    // Update Success Rate
    if (state.charts.success) {
        state.charts.success.data.labels = dates;
        state.charts.success.data.datasets[0].data = successRates;
        state.charts.success.update('none');
    }
}

/* ═══════════════════════════════════════════════════════════════════════════
   CONTROL FUNCTIONS
   ═══════════════════════════════════════════════════════════════════════════ */

async function startAll() {
    try {
        const response = await fetch('/api/control/start', { method: 'POST' });
        const data = await response.json();

        if (data.success) {
            showToast('All devices started', 'success');
        } else {
            showToast(data.error || 'Failed to start', 'error');
        }
    } catch (error) {
        showToast('Failed to start devices', 'error');
    }
}

async function pauseAll() {
    try {
        const response = await fetch('/api/control/stop', { method: 'POST' });
        const data = await response.json();

        if (data.success) {
            showToast('All devices paused', 'warning');
        } else {
            showToast(data.error || 'Failed to pause', 'error');
        }
    } catch (error) {
        showToast('Failed to pause devices', 'error');
    }
}

async function exportStats() {
    try {
        window.location.href = '/api/export/csv';
        showToast('Exporting statistics...', 'info');
    } catch (error) {
        showToast('Failed to export', 'error');
    }
}

function changePage(page) {
    state.currentPage = page;
    loadAccounts();
}

/* ═══════════════════════════════════════════════════════════════════════════
   UTILITY FUNCTIONS
   ═══════════════════════════════════════════════════════════════════════════ */

function updateSystemStatus(status, isConnected) {
    const statusPill = document.getElementById('system-status');
    if (!statusPill) return;

    const dot = statusPill.querySelector('.status-dot');
    const text = statusPill.querySelector('.status-text');

    text.textContent = status;

    if (isConnected) {
        dot.classList.add('pulse');
        dot.style.background = 'var(--color-success)';
    } else {
        dot.classList.remove('pulse');
        dot.style.background = 'var(--color-error)';
    }
}

function animateNumber(elementId, targetValue, suffix = '') {
    const element = document.getElementById(elementId);
    if (!element) return;

    const startValue = parseFloat(element.textContent) || 0;
    const duration = 1000; // 1 second
    const startTime = performance.now();

    function update(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);

        // Easing function (ease-out-cubic)
        const easeProgress = 1 - Math.pow(1 - progress, 3);

        const currentValue = startValue + (targetValue - startValue) * easeProgress;
        element.textContent = Math.round(currentValue * 10) / 10 + suffix;

        if (progress < 1) {
            requestAnimationFrame(update);
        }
    }

    requestAnimationFrame(update);
}

function formatTimeAgo(timestamp) {
    const now = new Date();
    const past = new Date(timestamp);
    const seconds = Math.floor((now - past) / 1000);

    if (seconds < 60) return `${seconds}s ago`;
    if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`;
    if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`;
    return `${Math.floor(seconds / 86400)}d ago`;
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
}

function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;

    container.appendChild(toast);

    // Auto-remove after 3 seconds
    setTimeout(() => {
        toast.style.animation = 'slide-in 0.3s ease-out reverse';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

function showLoading(show) {
    const overlay = document.getElementById('loading-overlay');
    if (overlay) {
        overlay.classList.toggle('active', show);
    }
}

/* ═══════════════════════════════════════════════════════════════════════════
   AUTO-REFRESH (every 5 seconds)
   ═══════════════════════════════════════════════════════════════════════════ */

setInterval(() => {
    if (state.socket?.connected) {
        state.socket.emit('request_update');
    }
}, 5000);
