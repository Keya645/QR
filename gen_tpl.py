import os

templates_dir = "templates"

# classes.html
with open(os.path.join(templates_dir, "classes.html"), "w", encoding="utf-8") as f:
    f.write("""{% extends 'base.html' %}

{% block content %}
<div class="page-header-actions">
    <a href="{{ url_for('index') }}" class="btn outline">&#8592; Back to Dashboard</a>
</div>

<div class="page-header">
    <h1>Classes</h1>
    <p>Manage your classes and attendance sessions</p>
</div>

{% if current_role == 'admin' %}
<div class="filter-card" style="margin-bottom:1.5rem;">
    <div class="filter-form">
        <form method="POST" style="display:flex;gap:0.75rem;flex-wrap:wrap;align-items:flex-end;">
            <div class="input-group" style="flex:1;min-width:240px;">
                <label>Class Name</label>
                <input type="text" name="name" placeholder="e.g. Mathematics 101" required>
            </div>
            <button type="submit" class="btn primary">Create Class</button>
        </form>
    </div>
</div>
{% endif %}

<div class="card-list">
    {% if classes %}
        {% for cls in classes %}
        <div class="class-card">
            <div class="session-info">
                <div>
                    <h3>{{ cls['name'] }}</h3>
                    <span class="badge {{ 'active' if cls['is_active'] else 'inactive' }}">
                        {{ 'Active' if cls['is_active'] else 'Inactive' }}
                    </span>
                </div>
                <div style="text-align:right; font-size:0.85rem; color:var(--ink-soft);">
                    {{ cls['session_count'] }} session{{ 's' if cls['session_count'] != 1 else '' }}
                </div>
            </div>
            <div class="class-actions">
                <a href="{{ url_for('sessions', class_id=cls['id']) }}" class="btn primary btn-sm">View Sessions</a>
                {% if current_role == 'admin' %}
                <form method="POST" action="{{ url_for('edit_class', class_id=cls['id']) }}" style="display:inline;" onsubmit="return confirm('Rename this class?')">
                    <input type="text" name="name" value="{{ cls['name'] }}" style="width:110px;padding:0.4rem;border:3px solid var(--border);border-radius:6px;">
                    <label style="margin-left:0.4rem;font-size:0.8rem;"><input type="checkbox" name="is_active" {% if cls['is_active'] %}checked{% endif %}> Active</label>
                    <button type="submit" class="btn outline btn-sm" style="margin-left:0.4rem;">Save</button>
                </form>
                <form method="POST" action="{{ url_for('delete_class_route', class_id=cls['id']) }}" style="display:inline;margin-left:0.4rem;" onsubmit="return confirm('Delete this class and all its sessions? This cannot be undone.');">
                    <button type="submit" class="btn danger btn-sm">Delete</button>
                </form>
                {% endif %}
            </div>
        </div>
        {% endfor %}
    {% else %}
        <div class="empty-state">
            <h3>No classes yet</h3>
            <p>{% if current_role == 'admin' %}Create your first class to get started.{% else %}No classes available.{% endif %}</p>
            {% if current_role == 'admin' %}
            <a href="{{ url_for('classes') }}" class="btn primary">Create Class</a>
            {% endif %}
        </div>
    {% endif %}
</div>
{% endblock %}
""")
print("classes.html written")

# sessions.html
with open(os.path.join(templates_dir, "sessions.html"), "w", encoding="utf-8") as f:
    f.write("""{% extends 'base.html' %}

{% block content %}
<div class="page-header-actions">
    <a href="{{ url_for('classes') }}" class="btn outline">&#8592; Back to Classes</a>
</div>

<div class="page-header">
    <h1>Sessions &#8226; {{ cls['name'] }}</h1>
    <p>Create and manage QR attendance sessions</p>
</div>

<div class="filter-card" style="margin-bottom:1.5rem;">
    <div class="filter-form">
        <form method="POST" style="display:flex;gap:0.75rem;flex-wrap:wrap;align-items:flex-end;">
            <div class="input-group" style="min-width:140px;">
                <label>Expiration (minutes)</label>
                <input type="number" name="expiry_minutes" value="10" min="1" max="1440" required>
            </div>
            <button type="submit" class="btn primary">Generate Session & QR</button>
        </form>
    </div>
</div>

<div class="page-header" style="margin-bottom:0.5rem;">
    <h2 style="font-size:1.1rem;">Session History</h2>
    <p style="font-size:0.9rem;color:var(--ink-soft);">View all QR sessions for this class</p>
</div>

<div class="session-list">
    {% if sessions %}
        {% for s in sessions %}
        <div class="session-card">
            <div class="session-qr">
                {% if s.get('qr_file') %}
                <img id="qrImage-{{ s['id'] }}" src="{{ url_for('serve_qr', filename=s['qr_file']) }}" alt="QR Code" style="width:100%;height:100%;object-fit:contain;">
                {% else %}
                <div style="width:100%;height:100%;display:flex;align-items:center;justify-content:center;color:var(--ink-soft);font-size:0.85rem;">QR not generated</div>
                {% endif %}
            </div>
            <div class="session-info">
                <div>
                    <h3>Session {{ loop.index }}</h3>
                    <div class="session-meta">
                        <span>&#128337; {{ s['created_at'][:16] }}</span>
                        <span>&#8986; {{ s['expires_at'][:16] }}</span>
                        <span>&#128197; {{ s['attendee_count'] }} checked in</span>
                    </div>
                </div>
                <div style="text-align:right;">
                    <span class="badge {{ 'active' if s['is_active'] else 'inactive' }}">
                        {{ 'Active' if s['is_active'] else 'Closed' }}
                    </span>
                    <div style="margin-top:0.5rem;">
                        {% if s['is_active'] %}
                        <form method="POST" action="{{ url_for('close_session', session_id=s['id']) }}" style="display:inline;" onsubmit="return confirm('Close this session? No more check-ins will be accepted.')">
                            <button type="submit" class="btn danger btn-sm btn-close-session" data-session-id="{{ s['id'] }}">Close Session</button>
                        </form>
                        {% endif %}
                        <button class="btn outline btn-sm btn-regen-qr" data-session-id="{{ s['id'] }}">Regenerate QR</button>
                    </div>
                </div>
            </div>
        </div>
        {% endfor %}
    {% else %}
        <div class="empty-state">
            <h3>No sessions yet</h3>
            <p>Create your first attendance session above.</p>
        </div>
    {% endif %}
</div>
{% endblock %}

{% block scripts %}
<script>
document.addEventListener('DOMContentLoaded', function() {
    initSessionClose();
    initSessionRegenerate();
});
</script>
{% endblock %}
""")
print("sessions.html written")

# scan.html
with open(os.path.join(templates_dir, "scan.html"), "w", encoding="utf-8") as f:
    f.write("""{% extends 'base.html' %}

{% block content %}
<div class="page-header">
    <h1>Scan QR Code</h1>
    <p>Scan a class QR code to record your attendance</p>
</div>

<div class="scan-container">
    <div class="scan-card">
        <div class="scan-header">
            <h2>Camera Scanner</h2>
            <p class="scan-subtitle">Point your camera at the QR code displayed by your instructor</p>
        </div>
        <div class="scan-video-wrapper">
            <div id="reader"></div>
        </div>
        <div class="scan-controls">
            <button class="btn primary" id="startScan">Start Camera</button>
            <button class="btn outline" id="stopScan" disabled>Stop Camera</button>
        </div>
        <div class="scan-result hidden" id="scanResult">
            <div id="scanResultMessage"></div>
        </div>
    </div>

    <div class="manual-card">
        <h3>Enter Token Manually</h3>
        <p>If camera scanning is not available, paste the QR token here:</p>
        <form id="manualForm">
            <div class="input-group">
                <label for="manualToken">QR Token</label>
                <input type="text" id="manualToken" name="token" placeholder="Paste token here&#8230;" required>
            </div>
            <button type="submit" class="btn primary">Verify & Check In</button>
        </form>
    </div>
</div>
{% endblock %}

{% block scripts %}
<script>
document.addEventListener('DOMContentLoaded', function() {
    let html5QrcodeScanner = null;
    const startBtn = document.getElementById('startScan');
    const stopBtn = document.getElementById('stopScan');
    const resultEl = document.getElementById('scanResult');
    const resultMsg = document.getElementById('scanResultMessage');

    function showResult(success, message) {
        resultEl.className = 'scan-result ' + (success ? 'success' : 'error');
        resultEl.classList.remove('hidden');
        resultMsg.textContent = message;
        setTimeout(function() { resultEl.classList.add('hidden'); }, 5000);
    }

    function handleQRScan(token) {
        fetch('/verify-qr', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ token: token })
        })
        .then(function(res) { return res.json(); })
        .then(function(data) {
            if (data.success) {
                showResult(true, data.message);
                if (html5QrcodeScanner) html5QrcodeScanner.clear();
            } else {
                showResult(false, data.error || 'Scan failed.');
            }
        })
        .catch(function() {
            showResult(false, 'Network error.');
        });
    }

    startBtn.addEventListener('click', function() {
        html5QrcodeScanner = new Html5QrcodeScanner("reader", { fps: 10, qrbox: 250 });
        html5QrcodeScanner.render(function(decodedText) {
            handleQRScan(decodedText);
        }, function(errorMessage) {
            // ignore scanning errors
        });
        startBtn.disabled = true;
        stopBtn.disabled = false;
    });

    stopBtn.addEventListener('click', function() {
        if (html5QrcodeScanner) {
            html5QrcodeScanner.clear();
        }
        startBtn.disabled = false;
        stopBtn.disabled = true;
    });

    document.getElementById('manualForm').addEventListener('submit', function(e) {
        e.preventDefault();
        const tokenInput = document.getElementById('manualToken');
        const token = tokenInput.value.trim();
        if (!token) return;
        tokenInput.disabled = true;
        handleQRScan(token);
        tokenInput.disabled = false;
    });
});
</script>
{% endblock %}
""")
print("scan.html written")

# attendance.html
with open(os.path.join(templates_dir, "attendance.html"), "w", encoding="utf-8") as f:
    f.write("""{% extends 'base.html' %}

{% block content %}
<div class="page-header">
    <h1>Attendance Management</h1>
    <p>View, search, and export attendance records</p>
</div>

<div class="filter-card" style="margin-bottom:1.5rem;">
    <form method="GET" class="filter-row">
        <div class="input-group" style="min-width:180px;">
            <label>Class</label>
            <select name="class">
                <option value="">All Classes</option>
                {% for c in classes %}
                <option value="{{ c['id'] }}" {% if class_filter|string == c['id']|string %}selected{% endif %}>{{ c['name'] }}</option>
                {% endfor %}
            </select>
        </div>
        <div class="input-group" style="min-width:160px;">
            <label>Date</label>
            <input type="date" name="date" value="{{ date_filter }}">
        </div>
        <div class="input-group" style="min-width:200px;flex:1;">
            <label>Search Student</label>
            <input type="text" name="search" placeholder="Search by name..." value="{{ search }}">
        </div>
        <button type="submit" class="btn primary">Filter</button>
        <a href="{{ url_for('attendance') }}" class="btn outline">Reset</a>
        {% if records %}
        <a href="{{ url_for('export_attendance') }}" class="btn secondary">Export CSV</a>
        {% endif %}
    </form>
</div>

{% if records %}
<div class="table-card">
    <div style="overflow-x:auto;">
        <table class="data-table">
            <thead>
                <tr>
                    <th>Student</th>
                    <th>Class</th>
                    <th>Checked In At</th>
                </tr>
            </thead>
            <tbody>
                {% for r in records %}
                <tr>
                    <td>{{ r['student_name'] }}</td>
                    <td>{{ r['class_name'] }}</td>
                    <td>{{ r['checked_in_at'] }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    </div>
    <div class="table-footer">{{ records|length }} record{{ 's' if records|length != 1 else '' }} found</div>
</div>
{% else %}
<div class="empty-state">
    <h3>No attendance records</h3>
    <p>No records match your filters.</p>
</div>
{% endif %}
{% endblock %}
""")
print("attendance.html written")

# history.html
with open(os.path.join(templates_dir, "history.html"), "w", encoding="utf-8") as f:
    f.write("""{% extends 'base.html' %}

{% block content %}
<div class="page-header">
    <h1>My Attendance History</h1>
    <p>Your personal check-in records</p>
</div>

<div class="history-summary">
    Total check-ins: <strong>{{ records|length }}</strong>
</div>

{% if records %}
<div class="history-list">
    {% for r in records %}
    <div class="history-item">
        <div class="history-info">
            <div class="history-class">{{ r['class_name'] }}</div>
            <div class="history-time">{{ r['checked_in_at'] }}</div>
        </div>
        <span class="badge active">Present</span>
    </div>
    {% endfor %}
</div>
{% else %}
<div class="empty-state">
    <h3>No attendance history</h3>
    <p>Scan a QR code to record your first attendance.</p>
</div>
{% endif %}
{% endblock %}
""")
print("history.html written")

print("All templates written successfully")
