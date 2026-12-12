document.addEventListener('DOMContentLoaded', function() {
    initSidebar();
    initFlashDismiss();
    initModals();
    initDeleteButtons();
    initToast();
    initScan();
    initQRTimer();
    initSessionClose();
    initSessionRegenerate();
});

function initSidebar() {
    const toggle = document.getElementById('menuToggle');
    const sidebar = document.querySelector('.sidebar');
    if (!toggle || !sidebar) return;
    toggle.addEventListener('click', function() {
        const isOpen = sidebar.classList.toggle('open');
        toggle.setAttribute('aria-expanded', isOpen);
    });
    document.querySelectorAll('.sidebar nav a').forEach(function(link) {
        link.addEventListener('click', function() {
            if (window.innerWidth <= 768) {
                sidebar.classList.remove('open');
                toggle.setAttribute('aria-expanded', 'false');
            }
        });
    });
}

function initFlashDismiss() {
    document.querySelectorAll('.flash').forEach(function(flash) {
        setTimeout(function() {
            flash.style.opacity = '0';
            flash.style.transform = 'translateY(-10px)';
            setTimeout(function() { flash.remove(); }, 300);
        }, 5000);
    });
}

function initToast() {
    window.showToast = function(message, type = 'success') {
        const toast = document.createElement('div');
        toast.className = 'flash flash-' + type + ' toast';
        toast.style.position = 'fixed';
        toast.style.top = '1rem';
        toast.style.right = '1rem';
        toast.style.zIndex = '1000';
        toast.style.minWidth = '300px';
        toast.style.boxShadow = 'var(--shadow-hover)';
        toast.textContent = message;
        document.body.appendChild(toast);
        setTimeout(function() {
            toast.style.opacity = '0';
            setTimeout(function() { toast.remove(); }, 300);
        }, 4000);
    };
}

function initModals() {
    document.querySelectorAll('.modal-overlay').forEach(function(overlay) {
        overlay.addEventListener('click', function(e) {
            if (e.target === overlay) { overlay.classList.add('hidden'); }
        });
    });
    document.querySelectorAll('.close-modal').forEach(function(btn) {
        btn.addEventListener('click', function() {
            btn.closest('.modal-overlay').classList.add('hidden');
        });
    });
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
            document.querySelectorAll('.modal-overlay').forEach(function(overlay) {
                overlay.classList.add('hidden');
            });
        }
    });
}

window.openModal = function(id) { document.getElementById(id).classList.remove('hidden'); };
window.closeModal = function(id) { document.getElementById(id).classList.add('hidden'); };

function initDeleteButtons() {
    document.querySelectorAll('.btn-delete-class').forEach(function(btn) {
        btn.addEventListener('click', function() {
            const classId = btn.dataset.classId;
            const className = btn.dataset.className;
            if (!confirm('Remove class "' + className + '"? This will delete all sessions and attendance records.')) return;
            fetch('/classes/' + classId + '/delete', { method: 'POST' })
                .then(function(res) { return res.json(); })
                .then(function(data) {
                    if (data.success) {
                        window.showToast('Class removed successfully.', 'success');
                        setTimeout(function() { location.reload(); }, 600);
                    } else {
                        window.showToast(data.error || 'Failed to remove class.', 'error');
                    }
                })
                .catch(function() { window.showToast('Error removing class.', 'error'); });
        });
    });

    document.querySelectorAll('.btn-close-session').forEach(function(btn) {
        btn.addEventListener('click', function() {
            const sessionId = btn.dataset.sessionId;
            fetch('/sessions/' + sessionId + '/close', { method: 'POST' })
                .then(function(res) { return res.json(); })
                .then(function(data) {
                    if (data.success) {
                        window.showToast('Session closed.', 'success');
                        setTimeout(function() { location.reload(); }, 600);
                    }
                });
        });
    });
}

function initScan() {
    if (!document.getElementById('reader')) return;
    const scanner = new Html5Qrcode('reader');
    const resultEl = document.getElementById('scanResult');
    Html5Qrcode.getCameras().then(function(cameras) {
        if (cameras && cameras.length) {
            return scanner.start(cameras[0].id, {
                fps: 10,
                qrbox: { width: 250, height: 250 }
            }, function(decodedText) {
                scanner.stop().then(function() {
                    handleQRScan(decodedText);
                });
            }, function(error) {});
        } else {
            window.showToast('No camera found. Please enter the token manually.', 'error');
        }
    }).catch(function(err) {
        window.showToast('Camera access denied or unavailable.', 'error');
    });
}

function handleQRScan(token) {
    const resultEl = document.getElementById('scanResult');
    resultEl.textContent = 'Verifying...';
    resultEl.className = 'scan-result';
    fetch('/verify-qr', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ token: token })
    })
    .then(function(res) { return res.json(); })
    .then(function(data) {
        if (data.success) {
            resultEl.textContent = data.message;
            resultEl.className = 'scan-result success';
            window.showToast(data.message, 'success');
        } else {
            resultEl.textContent = data.error || 'Verification failed.';
            resultEl.className = 'scan-result error';
            window.showToast(data.error || 'Verification failed.', 'error');
        }
    })
    .catch(function() {
        resultEl.textContent = 'Network error.';
        resultEl.className = 'scan-result error';
    });
}

const manualForm = document.getElementById('manualForm');
if (manualForm) {
    manualForm.addEventListener('submit', function(e) {
        e.preventDefault();
        const tokenInput = document.getElementById('manualToken');
        const token = tokenInput.value.trim();
        if (!token) return;
        tokenInput.disabled = true;
        handleQRScan(token);
        tokenInput.disabled = false;
    });
}

function initQRTimer() {
    const expiresEl = document.getElementById('expiresAt');
    if (!expiresEl) return;
    const endTime = new Date(expiresEl.dataset.expires).getTime();
    const timerEl = document.getElementById('qrTimer');
    const statusEl = document.getElementById('qrStatus');
    function update() {
        const now = new Date().getTime();
        const diff = endTime - now;
        if (diff <= 0) {
            if (timerEl) timerEl.textContent = 'Expired';
            if (statusEl) {
                statusEl.textContent = 'Expired';
                statusEl.className = 'badge inactive';
            }
            return;
        }
        const totalSeconds = Math.floor(diff / 1000);
        const m = Math.floor(totalSeconds / 60);
        const s = totalSeconds % 60;
        if (timerEl) timerEl.textContent = m.toString().padStart(2, '0') + ':' + s.toString().padStart(2, '0');
    }
    update();
    setInterval(update, 1000);
}

function initSessionClose() {
    document.querySelectorAll('.btn-close-session').forEach(function(btn) {
        btn.addEventListener('click', function() {
            const sessionId = btn.dataset.sessionId;
            fetch('/sessions/' + sessionId + '/close', { method: 'POST' })
                .then(function(res) { return res.json(); })
                .then(function(data) {
                    if (data.success) {
                        window.showToast('Session closed successfully.', 'success');
                        setTimeout(function() { location.reload(); }, 600);
                    }
                });
        });
    });
}

function initSessionRegenerate() {
    document.querySelectorAll('.btn-regen-qr').forEach(function(btn) {
        btn.addEventListener('click', function() {
            const sessionId = btn.dataset.sessionId;
            const img = document.getElementById('qrImage-' + sessionId);
            if (!img) return;
            btn.disabled = true;
            btn.textContent = 'Regenerating...';
            fetch('/sessions/' + sessionId + '/regenerate', { method: 'POST' })
                .then(function(res) { return res.json(); })
                .then(function(data) {
                    if (data.success && data.qr_url) {
                        img.src = data.qr_url + '?t=' + new Date().getTime();
                        window.showToast('QR code regenerated.', 'success');
                    } else {
                        window.showToast(data.error || 'Failed to regenerate.', 'error');
                    }
                    btn.disabled = false;
                    btn.textContent = 'Regenerate QR';
                })
                .catch(function() {
                    window.showToast('Error regenerating QR.', 'error');
                    btn.disabled = false;
                    btn.textContent = 'Regenerate QR';
                });
        });
    });
}
