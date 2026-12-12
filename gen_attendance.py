import os
BASE = "c:\\Users\\Keya Sen\\OneDrive\\Desktop\\270926\\QRR\\templates"
html = """{% extends 'base.html' %}

{% block content %}
<div class="page-header-actions">
    <a href="{{ url_for('index') }}" class="btn outline">Back to Dashboard</a>
    <a href="{{ url_for('export_attendance') }}" class="btn secondary">Export CSV</a>
</div>

<h1 class="card-title">Attendance Records</h1>

<div class="filter-card">
    <form method="GET" class="filter-form">
        <div class="input-group" style="flex:1;">
            <label>Search students</label>
            <input type="text" name="search" value="{{ search or '' }}" placeholder="Student name...">
        </div>
        <div class="input-group" style="flex:1;">
            <label>Filter by class</label>
            <select name="class">
                <option value="">All classes</option>
                {% for c in classes %}
                <option value="{{ c['id'] }}" {% if class_filter|string == c['id']|string %}selected{% endif %}>{{ c['name'] }}</option>
                {% endfor %}
            </select>
        </div>
        <div class="input-group" style="flex:1;">
            <label>Filter by date</label>
            <input type="date" name="date" value="{{ date_filter or '' }}">
        </div>
        <button type="submit" class="btn primary">Filter</button>
        <a href="{{ url_for('attendance') }}" class="btn outline">Reset</a>
    </form>
</div>

{% if records %}
<div class="table-card">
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
    <div class="table-footer">{{ records|length }} record(s) found</div>
</div>
{% else %}
<div class="empty-state">
    <h3>No attendance records</h3>
    <p>No check-ins found matching your filters.</p>
</div>
{% endif %}
{% endblock %}
"""
with open(os.path.join(BASE, "attendance.html"), "w", encoding="utf-8") as f:
    f.write(html)
print("attendance.html written")