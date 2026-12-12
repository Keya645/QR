import os
BASE = "c:\\Users\\Keya Sen\\OneDrive\\Desktop\\270926\\QRR\\templates"
html = """{% extends 'base.html' %}

{% block content %}
<div class="page-header-actions">
    <a href="#" onclick="window.openModal('createClassModal')" class="btn primary">+ Create Class</a>
    <a href="{{ url_for('index') }}" class="btn outline">Back to Dashboard</a>
</div>

<h1 class="card-title">Class Management</h1>

{% if classes %}
<div class="card-list">
    {% for cls in classes %}
    <div class="class-card">
        <div>
            <h3>{{ cls['name'] }}</h3>
            <div class="meta-row">
                <span class="badge {% if cls['is_active'] %}active{% else %}inactive{% endif %}">
                    {% if cls['is_active'] %}Active{% else %}Closed{% endif %}
                </span>
                <span class="badge">{{ cls['session_count'] or 0 }} sessions</span>
                <span class="badge">{{ cls['code'] }}</span>
            </div>
        </div>
        <div class="class-actions">
            <a href="{{ url_for('sessions', class_id=cls['id']) }}" class="btn primary btn-sm">Manage Sessions</a>
            <form method="POST" action="{{ url_for('edit_class', class_id=cls['id']) }}" style="display:inline;" onsubmit="return confirm('Rename this class?')">
                <input name="name" value="{{ cls['name'] }}" placeholder="New name" style="padding:0.5rem;border:3px solid var(--border);border-radius:var(--radius);">
                <label style="font-size:0.75rem;color:var(--ink-soft);"><input type="checkbox" name="is_active" {% if cls['is_active'] %}checked{% endif %} style="margin-right:0.25rem;"> Active</label>
                <button type="submit" class="btn outline btn-sm">Save</button>
            </form>
            <button class="btn danger btn-sm btn-delete-class" data-class-id="{{ cls['id'] }}" data-class-name="{{ cls['name'] }}">Delete</button>
        </div>
    </div>
    {% endfor %}
</div>
{% else %}
<div class="empty-state">
    <h3>No classes yet</h3>
    <p>Create your first class to get started.</p>
    <a href="#" onclick="window.openModal('createClassModal')" class="btn primary" style="margin-top:1rem;">+ Create Class</a>
</div>
{% endif %}

<div class="modal-overlay" id="createClassModal">
    <div class="modal">
        <div class="modal-header">
            <h2>Create New Class</h2>
            <button class="close-modal" onclick="window.closeModal('createClassModal')">&#215;</button>
        </div>
        <div class="modal-body">
            <form method="POST" class="auth-form">
                <div class="input-group">
                    <label for="name">Class Name</label>
                    <input type="text" id="name" name="name" placeholder="e.g. Mathematics 101" required>
                </div>
                <div class="input-group">
                    <label>Status</label>
                    <select name="is_active">
                        <option value="1">Active</option>
                        <option value="0">Closed</option>
                    </select>
                </div>
                <button type="submit" class="btn primary btn-block">Create Class</button>
            </form>
        </div>
    </div>
</div>
{% endblock %}
"""
with open(os.path.join(BASE, "classes.html"), "w", encoding="utf-8") as f:
    f.write(html)
print("classes.html written")