import os
BASE = "c:\\Users\\Keya Sen\\OneDrive\\Desktop\\270926\\QRR\\templates"
html = """{% extends 'base.html' %}

{% block content %}
<div class="page-header-actions">
    <a href="{{ url_for('classes') }}" class="btn outline">&#8592; Back to Classes</a>
    <a href="#" onclick="window.openModal('createSessionModal')" class="btn primary">+ New Session</a>
</div>

<h1 class="card-title">Sessions — {{ cls['name'] }}</h1>
<p style="color:var(--ink-soft); margin-bottom:1.5rem;">Class code: <strong>{{ cls['code'] }}</strong></p>

{% if sessions %}
<div class="session-list">
    {% for s in sessions %}
    <div class="session-card">
        <div class="session-qr">
            <img id="qrImage-{{ s['id'] }}" src="{{ url_for('serve_qr', filename=s['qr_file']) }}" alt="QR Code" onerror="this.src='https://api.qrserver.com/v1/create-qr-code/?size=150x150&data={{ s['token'] }}'">
        </div>
        <div class="session-info">
            <div>
                <h3>Session {{ loop.index }}</h3>
                <div class="session-meta">
                    <span>&#128337; {{ s['expires_at'][:16] }}</span>
                    <span>&#128197; {{ s['attendee_count'] or 0 }} checked in</span>
                </div>
            </div>
            <div class="session-actions">
                <span class="badge {% if s['is_active'] %}active{% else %}inactive{% endif %}">
                    {% if s['is_active'] %}Active{% else %}Closed{% endif %}
                </span>
                {% if s['is_active'] %}
                <button class="btn danger btn-sm btn-close-session" data-session-id="{{ s['id'] }}">Close Session</button>
                <button class="btn outline btn-sm btn-regen-qr" data-session-id="{{ s['id'] }}">Regenerate QR</button>
                {% endif %}
            </div>
        </div>
    </div>
    {% endfor %}
</div>
{% else %}
<div class="empty-state">
    <h3>No sessions yet</h3>
    <p>Create your first attendance session for this class.</p>
    <a href="#" onclick="window.openModal('createSessionModal')" class="btn primary" style="margin-top:1rem;">+ Create Session</a>
</div>
{% endif %}

<div class="modal-overlay" id="createSessionModal">
    <div class="modal">
        <div class="modal-header">
            <h2>Create Attendance Session</h2>
            <button class="close-modal" onclick="window.closeModal('createSessionModal')">&#215;</button>
        </div>
        <div class="modal-body">
            <form method="POST" class="auth-form">
                <div class="input-group">
                    <label for="expiry_minutes">QR Expiration (minutes)</label>
                    <input type="number" id="expiry_minutes" name="expiry_minutes" value="10" min="1" max="1440">
                    <div style="font-size:0.75rem;color:var(--ink-soft);">The QR code will expire after this time.</div>
                </div>
                <button type="submit" class="btn primary btn-block">Generate Session</button>
            </form>
        </div>
    </div>
</div>
{% endblock %}
"""
with open(os.path.join(BASE, "sessions.html"), "w", encoding="utf-8") as f:
    f.write(html)
print("sessions.html written")