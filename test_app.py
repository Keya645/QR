from app import app, get_db
import json

with app.test_client() as c:
    
    c.post('/login', data={'username': 'testadmin', 'password': 'testpass123'})
    
    
    session_id = 1
    print('Using session ID:', session_id)
    
    with get_db() as conn:
        s = conn.execute('SELECT * FROM sessions WHERE id = ?', (session_id,)).fetchone()
        if s:
            token = s['token']
            print('  Token:', token[:20] + '...')
            print('  Expires at:', s['expires_at'])
            print('  Is active:', s['is_active'])
            
            
            c.post('/logout')
            c.post('/register', data={
                'username': 'student1', 'email': 'student@test.com',
                'password': 'student123', 'role': 'student'
            })
            c.post('/login', data={'username': 'student1', 'password': 'student123'})
            
            
            r = c.post('/verify-qr', json={'token': token})
            print('POST /verify-qr:', r.status_code, r.get_json())
            
            
            r = c.post('/verify-qr', json={'token': token})
            print('POST /verify-qr (duplicate):', r.status_code, r.get_json())
            
    
            r = c.post('/verify-qr', json={'token': 'invalid_token'})
            print('POST /verify-qr (invalid):', r.status_code, r.get_json())
    
    print()
    print('QR verification test complete')