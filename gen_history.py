import os
BASE = "c:\\Users\\Keya Sen\\OneDrive\\Desktop\\270926\\QRR\\templates"
html = """{% extends 'base.html' %}

{% block content %}
<h1 class="card-title">My Attendance History</h1>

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
<div class="history-summary">Total check-ins: {{ records|length }}</div>
{% else %}
<div class="empty-state">
    <h3>No attendance history</h3>
    <p>You haven't checked in to any sessions yet.</p>
</div>
{% endif %}
{% endblock %}
"""
with open(os.path.join(BASE, "history.html"), "w", encoding="utf-8") as f:
    f.write(html)
print("history.html written")