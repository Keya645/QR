import os
BASE = "c:\\Users\\Keya Sen\\OneDrive\\Desktop\\270926\\QRR\\templates"
html = """{% extends 'base.html' %}

{% block scripts %}
<script src="https://unpkg.com/html5-qrcode" type="text/javascript"></script>
{% endblock %}

{% block content %}
<div class="scan-container">
    <div class="scan-card">
        <div class="scan-header">
            <h2>Scan QR Code</h2>
            <p class="scan-subtitle">Point your camera at the QR code to check in</p>
        </div>
        <div class="scan-video-wrapper" id="reader"></div>
        <div class="scan-controls">
            <button class="btn outline" id="startScan">Start Camera</button>
            <button class="btn primary" id="stopScan" style="display:none;">Stop Camera</button>
        </div>
        <div class="scan-result hidden" id="scanResult"></div>
    </div>
    <div class="manual-card">
        <h3>Manual Entry</h3>
        <p>Enter the QR token directly if scanning is not available.</p>
        <form id="manualForm" class="auth-form">
            <div class="input-group">
                <label for="manualToken">QR Token</label>
                <input type="text" id="manualToken" name="token" placeholder="Paste token here" required>
            </div>
            <button type="submit" class="btn primary btn-block">Verify Token</button>
        </form>
    </div>
</div>
{% endblock %}
"""
with open(os.path.join(BASE, "scan.html"), "w", encoding="utf-8") as f:
    f.write(html)
print("scan.html written")