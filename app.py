import os
import sqlite3
import secrets
import hashlib
import qrcode
import io
import csv
from datetime import datetime, date, timedelta
from flask import Flask, render_template, request, redirect, url_for, jsonify, send_from_directory, session, flash, make_response
from werkzeug.security import generate_password_hash, check_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'instance', 'attendance.db')
QR_DIR = os.path.join(BASE_DIR, 'static', 'qrcodes')

os.makedirs(os.path.join(BASE_DIR, 'instance'), exist_ok=True)
os.makedirs(QR_DIR, exist_ok=True)

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', secrets.token_hex(32))


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        
        conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT DEFAULT 'student' CHECK(role IN ('admin', 'student')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        
        conn.execute('''
            CREATE TABLE IF NOT EXISTS classes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                code TEXT UNIQUE NOT NULL,
                created_by INTEGER REFERENCES users(id),
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        
        try:
            conn.execute('ALTER TABLE classes ADD COLUMN created_by INTEGER REFERENCES users(id)')
        except sqlite3.OperationalError:
            pass
        try:
            conn.execute('ALTER TABLE classes ADD COLUMN is_active BOOLEAN DEFAULT 1')
        except sqlite3.OperationalError:
            pass

        
        conn.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                class_id INTEGER NOT NULL REFERENCES classes(id),
                token TEXT UNIQUE NOT NULL,
                token_hash TEXT NOT NULL,
                qr_filename TEXT,
                expires_at TIMESTAMP NOT NULL,
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        
        conn.execute('''
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL REFERENCES sessions(id),
                student_id INTEGER REFERENCES users(id),
                student_name TEXT NOT NULL,
                checked_in_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(session_id, student_id)
            )
        ''')

        
        try:
            conn.execute('ALTER TABLE sessions ADD COLUMN qr_filename TEXT')
        except sqlite3.OperationalError:
            pass

        
        
        with get_db() as migrate_conn:
            sessions_without_qr = migrate_conn.execute(
                'SELECT id, token, class_id FROM sessions WHERE qr_filename IS NULL'
            ).fetchall()
            for s in sessions_without_qr:
                qr_filename = f'session_{s["class_id"]}_{secrets.token_hex(8)}.png'
                migrate_conn.execute(
                    'UPDATE sessions SET qr_filename = ? WHERE id = ?',
                    (qr_filename, s["id"])
                )

        
        try:
            conn.execute('ALTER TABLE attendance ADD COLUMN session_id INTEGER REFERENCES sessions(id)')
        except sqlite3.OperationalError:
            pass
        try:
            conn.execute('ALTER TABLE attendance ADD COLUMN student_id INTEGER REFERENCES users(id)')
        except sqlite3.OperationalError:
            pass

        
        try:
            rows = conn.execute('SELECT id, class_code FROM attendance WHERE session_id IS NULL').fetchall()
        except sqlite3.OperationalError:
            rows = []
        for row in rows:
            cls = conn.execute('SELECT id FROM classes WHERE code = ?', (row['class_code'],)).fetchone()
            if cls:
                conn.execute('UPDATE attendance SET session_id = (SELECT id FROM sessions WHERE class_id = ? AND is_active = 1 ORDER BY created_at DESC LIMIT 1) WHERE id = ?', (cls['id'], row['id']))

        
        admin = conn.execute('SELECT id FROM users WHERE role = ?', ('admin',)).fetchone()
        if not admin:
            conn.execute(
                'INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, ?)',
                ('admin', 'admin@qr.attendance', generate_password_hash('admin123'), 'admin')
            )


init_db()


def login_required(role=None):
    def decorator(f):
        from functools import wraps
        @wraps(f)
        def wrapped(*args, **kwargs):
            if 'user_id' not in session:
                return redirect(url_for('login'))
            if role:
                if session.get('role') != role:
                    flash('Access denied.', 'error')
                    return redirect(url_for('index' if role == 'admin' else 'student_dashboard'))
            return f(*args, **kwargs)
        return wrapped
    return decorator


def make_qr_image(data, filename):
    img = qrcode.make(data)
    path = os.path.join(QR_DIR, filename)
    img.save(path)
    return path


@app.context_processor
def inject_user():
    return dict(current_user=session.get('username'), current_role=session.get('role'))



@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        role = request.form.get('role', 'student')

        if not username or not email or not password:
            flash('All fields are required.', 'error')
            return render_template('register.html')

        with get_db() as conn:
            if conn.execute('SELECT id FROM users WHERE username = ?', (username,)).fetchone():
                flash('Username already exists.', 'error')
                return render_template('register.html')
            if conn.execute('SELECT id FROM users WHERE email = ?', (email,)).fetchone():
                flash('Email already exists.', 'error')
                return render_template('register.html')

            conn.execute(
                'INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, ?)',
                (username, email, generate_password_hash(password), role)
            )
        flash('Account created successfully. Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        with get_db() as conn:
            user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()

        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash(f'Welcome back, {user["username"]}!', 'success')
            return redirect(url_for('index'))

        flash('Invalid username or password.', 'error')

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))



@app.route('/')
@login_required()
def index():
    with get_db() as conn:
        total_students = conn.execute("SELECT COUNT(*) FROM users WHERE role = 'student'").fetchone()[0]
        total_classes = conn.execute('SELECT COUNT(*) FROM classes').fetchone()[0]
        total_sessions = conn.execute('SELECT COUNT(*) FROM sessions').fetchone()[0]
        
        
        today = date.today().isoformat()
        today_attendance = conn.execute('SELECT COUNT(*) FROM attendance WHERE DATE(checked_in_at) = ?', (today,)).fetchone()[0]
        
        sessions_with_deadline = conn.execute('''
            SELECT id, expires_at FROM sessions 
            WHERE is_active = 1 AND expires_at IS NOT NULL
        ''').fetchall()
        
        
        eligible_attendance = 0
        total_students_present = 0
        
        if sessions_with_deadline:
            for s in sessions_with_deadline:
                expires_at = datetime.fromisoformat(s['expires_at'])
                if datetime.utcnow() <= expires_at:  
                    
                    result = conn.execute(
                        'SELECT COUNT(DISTINCT student_id) FROM attendance WHERE session_id = ? AND student_id IS NOT NULL',
                        (s['id'],)
                    ).fetchone()
                    if result and result[0]:
                        eligible_attendance += result[0]
                    else:
                        
                        count = conn.execute(
                            'SELECT COUNT(*) FROM attendance WHERE session_id = ?',
                            (s['id'],)
                        ).fetchone()[0]
                        eligible_attendance += count
        
        
        actual_students = conn.execute("SELECT COUNT(*) FROM users WHERE role = 'student'").fetchone()[0]
        
        
        total_present = conn.execute(
            'SELECT COUNT(DISTINCT student_id) FROM attendance WHERE student_id IS NOT NULL AND session_id IN (SELECT id FROM sessions WHERE is_active = 1)'
        ).fetchone()[0]
        
        total_opportunities = conn.execute(
            'SELECT COUNT(DISTINCT student_id) FROM attendance WHERE session_id IN (SELECT id FROM sessions WHERE is_active = 1)'
        ).fetchone()[0] * len([s for s in sessions_with_deadline if datetime.utcnow() <= datetime.fromisoformat(s['expires_at'])])
        
        avg_pct = round((total_present / total_opportunities) * 100, 1) if total_opportunities > 0 else 0.0

        
        recent = conn.execute('''
            SELECT a.checked_in_at, a.student_name, c.name as class_name
            FROM attendance a
            JOIN sessions s ON a.session_id = s.id
            JOIN classes c ON s.class_id = c.id
            WHERE s.is_active = 1
            ORDER BY a.checked_in_at DESC
            LIMIT 10
        ''').fetchall()

        
        classes = [dict(c) for c in conn.execute('''
            SELECT c.*, COUNT(s.id) as session_count
            FROM classes c
            LEFT JOIN sessions s ON c.id = s.class_id AND s.is_active = 1
            GROUP BY c.id
            ORDER BY c.created_at DESC
        ''').fetchall()]

    return render_template(
        'index.html',
        total_students=total_students,
        total_classes=total_classes,
        total_sessions=total_sessions,
        today_attendance=today_attendance,
        avg_pct=avg_pct,
        recent=recent,
        classes=classes,
    )


@app.route('/classes', methods=['GET', 'POST'])
@login_required('admin')
def classes():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        if not name:
            flash('Class name is required.', 'error')
            return redirect(url_for('classes'))

        code = name.lower().replace(' ', '-') + '-' + secrets.token_hex(4)
        with get_db() as conn:
            conn.execute(
                'INSERT INTO classes (name, code, created_by) VALUES (?, ?, ?)',
                (name, code, session['user_id'])
            )
        flash('Class created successfully.', 'success')
        return redirect(url_for('classes'))

    with get_db() as conn:
        classes = [dict(c) for c in conn.execute('''
            SELECT c.*, COUNT(s.id) as session_count
            FROM classes c
            LEFT JOIN sessions s ON c.id = s.class_id
            GROUP BY c.id
            ORDER BY c.created_at DESC
        ''').fetchall()]

    return render_template('classes.html', classes=classes)


@app.route('/classes/<int:class_id>/edit', methods=['POST'])
@login_required('admin')
def edit_class(class_id):
    name = request.form.get('name', '').strip()
    is_active = 1 if request.form.get('is_active') else 0
    if not name:
        flash('Class name is required.', 'error')
        return redirect(url_for('classes'))

    with get_db() as conn:
        conn.execute(
            'UPDATE classes SET name = ?, is_active = ? WHERE id = ?',
            (name, is_active, class_id)
        )
    flash('Class updated successfully.', 'success')
    return redirect(url_for('classes'))


@app.route('/classes/<int:class_id>/delete', methods=['POST'])
@login_required('admin')
def delete_class_route(class_id):
    with get_db() as conn:
        cls = conn.execute('SELECT * FROM classes WHERE id = ?', (class_id,)).fetchone()
        if not cls:
            return jsonify({'error': 'Class not found'}), 404
        sessions_rows = conn.execute('SELECT id FROM sessions WHERE class_id = ?', (class_id,)).fetchall()
        for s in sessions_rows:
            conn.execute('DELETE FROM attendance WHERE session_id = ?', (s['id'],))
            conn.execute('DELETE FROM sessions WHERE id = ?', (s['id'],))
        conn.execute('DELETE FROM classes WHERE id = ?', (class_id,))
    return jsonify({'success': True})



@app.route('/classes/<int:class_id>/sessions', methods=['GET', 'POST'])
@login_required('admin')
def sessions(class_id):
    with get_db() as conn:
        cls = conn.execute('SELECT * FROM classes WHERE id = ?', (class_id,)).fetchone()
        if not cls:
            flash('Class not found.', 'error')
            return redirect(url_for('classes'))

        if request.method == 'POST':
            expiry_minutes = int(request.form.get('expiry_minutes', 10))
            token = secrets.token_urlsafe(32)
            token_hash = hashlib.sha256(token.encode()).hexdigest()
            expires_at = (datetime.utcnow() + timedelta(minutes=expiry_minutes)).isoformat()

            qr_filename = f'session_{class_id}_{secrets.token_hex(8)}.png'
            make_qr_image(token, qr_filename)

            conn.execute(
                'INSERT INTO sessions (class_id, token, token_hash, expires_at, qr_filename) VALUES (?, ?, ?, ?, ?)',
                (class_id, token, token_hash, expires_at, qr_filename)
            )
            flash('Session created. QR code generated.', 'success')
            return redirect(url_for('sessions', class_id=class_id))

        sessions_list = [dict(s) for s in conn.execute('''
            SELECT s.*, COUNT(a.id) as attendee_count
            FROM sessions s
            LEFT JOIN attendance a ON s.id = a.session_id
            WHERE s.class_id = ?
            GROUP BY s.id
            ORDER BY s.created_at DESC
        ''', (class_id,))]

    
    for s in sessions_list:
        files = [f for f in os.listdir(QR_DIR) if f.startswith(f'session_{class_id}_')]
        s['qr_file'] = sorted(files)[-1] if files else None

    return render_template('sessions.html', cls=cls, sessions=sessions_list)


@app.route('/sessions/<int:session_id>/close', methods=['POST'])
@login_required('admin')
def close_session(session_id):
    with get_db() as conn:
        conn.execute('UPDATE sessions SET is_active = 0 WHERE id = ?', (session_id,))
    return jsonify({'success': True})


@app.route('/sessions/<int:session_id>/qr')
@login_required('admin')
def session_qr(session_id):
    with get_db() as conn:
        s = conn.execute('SELECT * FROM sessions WHERE id = ?', (session_id,)).fetchone()
        if not s:
            return jsonify({'error': 'Session not found'}), 404
    if s['qr_filename']:
        return send_from_directory(QR_DIR, s['qr_filename'])
    files = [f for f in os.listdir(QR_DIR) if f.startswith(f'session_{s["class_id"]}_')]
    if not files:
        return jsonify({'error': 'QR code not found'}), 404
    return send_from_directory(QR_DIR, sorted(files)[-1])


@app.route('/sessions/<int:session_id>/regenerate', methods=['POST'])
@login_required('admin')
def regenerate_session_qr(session_id):
    with get_db() as conn:
        s = conn.execute('SELECT * FROM sessions WHERE id = ?', (session_id,)).fetchone()
        if not s:
            return jsonify({'error': 'Session not found'}), 404
        
        expires_at = (datetime.utcnow() + timedelta(minutes=10)).isoformat()
        conn.execute(
            'UPDATE sessions SET expires_at = ? WHERE id = ?',
            (expires_at, session_id)
        )
        
        token = s['token']
        qr_filename = f'session_{s["class_id"]}_{secrets.token_hex(8)}.png'
        make_qr_image(token, qr_filename)
        conn.execute('UPDATE sessions SET qr_filename = ? WHERE id = ?', (qr_filename, session_id))

    return jsonify({'success': True, 'qr_url': url_for('serve_qr', filename=qr_filename)})



@app.route('/verify-qr', methods=['POST'])
@login_required()
def verify_qr():
    data = request.get_json()
    token = data.get('token', '').strip() if data else ''

    if not token:
        return jsonify({'error': 'No token provided'}), 400

    token_hash = hashlib.sha256(token.encode()).hexdigest()

    with get_db() as conn:
        s = conn.execute(
            'SELECT * FROM sessions WHERE token_hash = ? AND is_active = 1',
            (token_hash,)
        ).fetchone()

        if not s:
            return jsonify({'error': 'Invalid or inactive QR code'}), 404

        expires_at = datetime.fromisoformat(s['expires_at'])
        if datetime.utcnow() > expires_at:
            return jsonify({'error': 'QR code has expired'}), 410

        existing = conn.execute(
            'SELECT id FROM attendance WHERE session_id = ? AND student_id = ?',
            (s['id'], session['user_id'])
        ).fetchone()
        if existing:
            return jsonify({'error': 'You have already checked in to this session'}), 409

        cls = conn.execute('SELECT name FROM classes WHERE id = ?', (s['class_id'],)).fetchone()

        conn.execute(
            'INSERT INTO attendance (session_id, student_id, student_name) VALUES (?, ?, ?)',
            (s['id'], session['user_id'], session['username'])
        )

    return jsonify({
        'success': True,
        'message': f'Checked in to {cls["name"]} successfully!',
        'class_name': cls['name']
    })



@app.route('/scan')
@login_required()
def scan():
    return render_template('scan.html')



@app.route('/attendance')
@login_required('admin')
def attendance():
    with get_db() as conn:
        class_filter = request.args.get('class', '')
        date_filter = request.args.get('date', '')
        search = request.args.get('search', '')

        query = '''
            SELECT a.id, a.student_name, a.checked_in_at,
                   c.name as class_name, s.id as session_id
            FROM attendance a
            JOIN sessions s ON a.session_id = s.id
            JOIN classes c ON s.class_id = c.id
            WHERE 1=1
        '''
        params = []

        if class_filter:
            query += ' AND c.id = ?'
            params.append(class_filter)
        if date_filter:
            query += ' AND date(a.checked_in_at) = ?'
            params.append(date_filter)
        if search:
            query += ' AND a.student_name LIKE ?'
            params.append(f'%{search}%')

        query += ' ORDER BY a.checked_in_at DESC'

        records = [dict(r) for r in conn.execute(query, params).fetchall()]

        classes = [dict(c) for c in conn.execute('SELECT * FROM classes ORDER BY name').fetchall()]

    return render_template(
        'attendance.html',
        records=records,
        classes=classes,
        class_filter=class_filter,
        date_filter=date_filter,
        search=search,
    )


@app.route('/attendance/export')
@login_required('admin')
def export_attendance():
    with get_db() as conn:
        records = conn.execute('''
            SELECT a.student_name, a.checked_in_at, c.name as class_name
            FROM attendance a
            JOIN sessions s ON a.session_id = s.id
            JOIN classes c ON s.class_id = c.id
            ORDER BY a.checked_in_at DESC
        ''').fetchall()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Student Name', 'Class', 'Checked In At'])
    for r in records:
        writer.writerow([r['student_name'], r['class_name'], r['checked_in_at']])

    response = make_response(output.getvalue())
    response.headers['Content-Disposition'] = 'attachment; filename=attendance_export.csv'
    response.headers['Content-Type'] = 'text/csv'
    return response



@app.route('/history')
@login_required()
def history():
    with get_db() as conn:
        records = [dict(r) for r in conn.execute('''
            SELECT a.checked_in_at, c.name as class_name
            FROM attendance a
            JOIN sessions s ON a.session_id = s.id
            JOIN classes c ON s.class_id = c.id
            WHERE a.student_id = ?
            ORDER BY a.checked_in_at DESC
        ''', (session['user_id'],)).fetchall()]

    return render_template('history.html', records=records)



@app.route('/checkin/<code>', methods=['POST'])
def legacy_checkin(code):
    student_name = request.form.get('student_name', '').strip()
    if not student_name:
        return jsonify({'error': 'Student name is required'}), 400
    with get_db() as conn:
        cls = conn.execute('SELECT * FROM classes WHERE code = ?', (code,)).fetchone()
        if not cls:
            return jsonify({'error': 'Invalid class code'}), 404
        s = conn.execute(
            'SELECT * FROM sessions WHERE class_id = ? AND is_active = 1 ORDER BY created_at DESC LIMIT 1',
            (cls['id'],)
        ).fetchone()
        if not s:
            return jsonify({'error': 'No active session for this class'}), 404
        conn.execute(
            'INSERT INTO attendance (session_id, student_name) VALUES (?, ?)',
            (s['id'], student_name)
        )
    return jsonify({'success': True, 'student_name': student_name})


@app.route('/student/dashboard')
@login_required()
def student_dashboard():
    if session.get('role') != 'student':
        flash('Access denied. Students only.', 'error')
        return redirect(url_for('index'))
    
    with get_db() as conn:
        records = [dict(r) for r in conn.execute('''
            SELECT a.checked_in_at, c.name as class_name, s.token, s.expires_at
            FROM attendance a
            JOIN sessions s ON a.session_id = s.id
            JOIN classes c ON s.class_id = c.id
            WHERE a.student_id = ?
            ORDER BY a.checked_in_at DESC
        ''', (session['user_id'],)).fetchall()]
        
        total_sessions_enrolled = conn.execute('''
            SELECT COUNT(DISTINCT s.id) FROM sessions s
            JOIN attendance a ON s.id = a.session_id
            WHERE a.student_id = ?
        ''', (session['user_id'],)).fetchone()[0]
        
        attended_sessions = conn.execute('''
            SELECT COUNT(DISTINCT s.id) FROM sessions s
            JOIN attendance a ON s.id = a.session_id
            WHERE a.student_id = ? AND a.session_id IS NOT NULL
        ''', (session['user_id'],)).fetchone()[0]
        
        avg_pct = round((attended_sessions / total_sessions_enrolled) * 100, 1) if total_sessions_enrolled > 0 else 0.0
        
        enrolled_classes = [dict(c) for c in conn.execute('''
            SELECT DISTINCT c.* FROM classes c
            JOIN sessions s ON c.id = s.class_id
            WHERE s.id IN (SELECT session_id FROM attendance WHERE student_id = ?)
        ''', (session['user_id'],)).fetchall()]
        enrolled_classes = [dict(c) for c in rows]
    
    return render_template(
        'index.html',
        is_student=True,
        student_records=records,
        avg_pct=avg_pct,
        enrolled_classes=enrolled_classes,
    )


@app.route('/static/qrcodes/<filename>')
def serve_qr(filename):
    return send_from_directory(QR_DIR, filename)


if __name__ == '__main__':
    app.run(debug=True)