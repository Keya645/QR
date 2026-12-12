import os

templates = {}

templates['classes.html'] = """{% extends 'base.html' %}

{% block content %}
<div class="page-header-actions">
    <a href="{{ url_for('index') }}" class="btn outline">&#8592; Back to Dashboard</a>
</div>

<div class="page-header">
    <h1>Classes</h1>
    <p>Manage your classes and attendance sessions.</p>
</div>

{% if current_role == 'admin' %}
<div class="page-header-actions" style="margin-top:0;">
    <button class="btn primary" id="openCreateClass">+ Create Class</button>
</div>
{% endif %}

<div class="modal-overlay hidden" id="createClassModal">
    <div class="modal">
        <div class="modal-header">
            <h2>Create New Class</h2>
            <button class="close-modal" id="closeCreateClass">&times;</button>
        </div>
        <div class="modal-body">
            <form method="POST" action="{{ url_for('classes') }}">
                <div class="input-group">
                    <label for="name">Class Name</label>
                    <input type="text" id="name" name="name" placeholder="e.g. Mathematics 101" required>
                </div>
                <div style="margin-top:1.5rem; display:flex; gap:0.75rem;">
                    <button type="button" class="btn outline" id="closeCreateClass2">Cancel</button>
                    <button type="submit" class="btn primary">Create Class</button>
                </div>
            </form>
        </div>
    </div>
</div>

<div class="card-list">
    {% if classes %}
    {% for cls in classes %}
    <div class="class-card">
        <div class="class-header">
            <div>
                <h3>{{ cls['name'] }}</h3>
                <p class="class-code">{{ cls['code'] }}</p>
            </div>
            <span class="badge {% if cls['is_active'] %}active{% else %}inactive{% endif %}">
                {% if cls['is_active'] %}Active{% else %}Inactive{% endif %}
            </span>
        </div>
        <div class="meta-row">
            <span>&#128203; {{ cls['session_count'] }} session(s)</span>
            <span>&#128337; {{ cls['created_at'][:10] }}</span>
        </div>
        <div class="class-actions">
            <a href="{{ url_for('sessions', class_id=cls['id']) }}" class="btn primary btn-sm">Manage Sessions</a>
            {% if current_role == 'admin' %}
            <button class="btn outline btn-sm btn-edit-class" data-class-id="{{ cls['id'] }}" data-class-name="{{ cls['name'] }}" data-is-active="{{ cls['is_active'] }}">&#9998;</button>
            <button class="btn danger btn-sm btn-delete-class" data-class-id="{{ cls['id'] }}" data-class-name="{{ cls['name'] }}">&#128465;</button>
            {% endif %}
        </div>
    </div>
    {% endfor %}
    {% else %}
    <div class="empty-state">
        <h3>No classes yet</h3>
        <p>Create your first class to get started.</p>
        {% if current_role == 'admin' %}
        <button class="btn primary" id="openCreateClass" style="margin-top:1rem;">+ Create Class</button>
        {% endif %}
    </div>
    {% endif %}
</div>

{% block scripts %}
<script>
document.getElementById('openCreateClass').addEventListener('click', function() {
    document.getElementById('createClassModal').classList.remove('hidden');
});
document.getElementById('closeCreateClass').addEventListener('click', function() {
    document.getElementById('createClassModal').classList.add('hidden');
});
document.getElementById('closeCreateClass2').addEventListener('click', function() {
    document.getElementById('createClassModal').classList.add('hidden');
});

// Edit class
document.querySelectorAll('.btn-edit-class').forEach(function(btn) {
    btn.addEventListener('click', function() {
        const classId = btn.dataset.classId;
        const className = btn.dataset.className;
        const isActive = btn.dataset.isActive === '1';
        const newName = prompt('Enter new class name:', className);
        if (newName === null || !newName.trim()) return;
        const newActive = confirm('Keep class active?\\nClick OK for Active, Cancel for Inactive.') ? 1 : 0;
        const form = document.createElement('form');
        form.method = 'POST';
        form.action = '/classes/' + classId + '/edit';
        form.innerHTML = '<input type="hidden" name="name" value="' + newName.trim() + '"><input type="hidden" name="is_active" value="' + newActive + '">';
        document.body.appendChild(form);
        form.submit();
    });
});
</script>
{% endblock %}
{% endblock %}
"""

templates['sessions.html'] = """{% extends 'base.html' %}

{% block content %}
<div class="page-header-actions">
    <a href="{{ url_for('classes') }}" class="btn outline">&#8592; Back to Classes</a>
</div>

<div class="page-header">
    <h1>Sessions — {{ cls['name'] }}</h1>
    <p>Manage attendance sessions and QR codes for this class.</p>
</div>

{% if current_role == 'admin' %}
<div class="page-header-actions" style="margin-top:0;">
    <button class="btn primary" id="openCreateSession">+ Create Session</button>
</div>
{% endif %}

<div class="modal-overlay hidden" id="createSessionModal">
    <div class="modal">
        <div class="modal-header">
            <h2>Create New Session</h2>
            <button class="close-modal" id="closeCreateSession">&times;</button>
        </div>
        <div class="modal-body">
            <form method="POST" action="{{ url_for('sessions', class_id=cls['id']) }}">
                <div class="input-group">
                    <label for="expiry_minutes">QR Expiration (minutes)</label>
                    <input type="number" id="expiry_minutes" name="expiry_minutes" value="10" min="1" required>
                </div>
                <div class="footer-note" style="margin-top:0.5rem; font-size:0.85rem; color:var(--ink-soft);">
                    Students scan the QR code to check in. The code expires after the set time.
                </div>
                <div style="margin-top:1.5rem; display:flex; gap:0.75rem;">
                    <button type="button" class="btn outline" id="closeCreateSession2">Cancel</button>
                    <button type="submit" class="btn primary">Create Session</button>
                </div>
            </form>
        </div>
    </div>
</div>

<div class="session-list">
    {% if sessions %}
    {% for s in sessions %}
    <div class="session-card">
        <div class="session-qr">
            <img id="qrImage-{{ s['id'] }}" src="" alt="QR Code" style="width:100%;height:100%;object-fit:cover;">
        </div>
        <div class="session-info">
            <div>
                <h3>Session {{ loop.index }}</h3>
                <div class="session-meta">
                    <span class="badge {% if s['is_active'] %}active{% else %}inactive{% endif %}">
                        {% if s['is_active'] %}Active{% else %}Closed{% endif %}
                    </span>
                    <span>&#128197; {{ s['attendee_count'] }} checked in</span>
                </div>
            </div>
            <div style="text-align:right;">
                <div style="font-size:0.8rem; color:var(--ink-soft);">Expires</div>
                <div style="font-weight:700; font-size:0.9rem;" id="expiresAt-{{ s['id'] }}" data-expires="{{ s['expires_at'] }}"><span id="qrTimer-{{ s['id'] }}">--:--</span></div>
            </div>
        </div>
        <div class="session-actions">
            {% if current_role == 'admin' and s['is_active'] %}
            <button class="btn danger btn-sm btn-close-session" data-session-id="{{ s['id'] }}">Close Session</button>
            <button class="btn outline btn-sm btn-regen-qr" data-session-id="{{ s['id'] }}">Regenerate QR</button>
            {% elif current_role == 'admin' %}
            <span class="badge inactive">Closed</span>
            {% endif %}
        </div>
    </div>
    {% endfor %}
    {% else %}
    <div class="empty-state">
        <h3>No sessions yet</h3>
        <p>Create your first session to generate a QR code.</p>
        {% if current_role == 'admin' %}
        <button class="btn primary" id="openCreateSession" style="margin-top:1rem;">+ Create Session</button>
        {% endif %}
    </div>
    {% endif %}
</div>

{% block scripts %}
<script>
document.getElementById('openCreateSession').addEventListener('click', function() {
    document.getElementById('createSessionModal').classList.remove('hidden');
});
document.getElementById('closeCreateSession').addEventListener('click', function() {
    document.getElementById('createSessionModal').classList.add('hidden');
});
document.getElementById('closeCreateSession2').addEventListener('click', function() {
    document.getElementById('createSessionModal').classList.add('hidden');
});

// Set QR image src for each session
document.querySelectorAll('.session-card').forEach(function(card) {
    const sessionId = card.querySelector('[data-session-id]').dataset.sessionId;
    const img = card.querySelector('img');
    fetch('/sessions/' + sessionId + '/qr')
        .then(function(res) {
            if (res.ok) return res.url;
            throw new Error('No QR');
        })
        .then(function(url) {
            img.src = url;
        })
        .catch(function() {
            img.style.display = 'none';
            card.querySelector('.session-qr').textContent = 'QR not generated';
        });
});

// Initialize timers for each session
document.querySelectorAll('[id^="expiresAt-"]').forEach(function(el) {
    const sessionId = el.id.replace('expiresAt-', '');
    const endTime = new Date(el.dataset.expires).getTime();
    const timerEl = document.getElementById('qrTimer-' + sessionId);
    function update() {
        const now = new Date().getTime();
        const diff = endTime - now;
        if (diff <= 0) {
            if (timerEl) timerEl.textContent = 'Expired';
            return;
        }
        const totalSeconds = Math.floor(diff / 1000);
        const m = Math.floor(totalSeconds / 60);
        const s = totalSeconds % 60;
        if (timerEl) timerEl.textContent = m.toString().padStart(2, '0') + ':' + s.toString().padStart(2, '0');
    }
    update();
    setInterval(update, 1000);
});
</script>
{% endblock %}
{% endblock %}
"""

for name, content in templates.items():
    path = os.path.join('templates', name)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f'Created {path}')