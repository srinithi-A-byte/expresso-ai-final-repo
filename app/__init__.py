import os, sqlite3, secrets, csv, io
from datetime import datetime, timezone
from functools import wraps
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, Response, abort
from werkzeug.security import check_password_hash, generate_password_hash
from dotenv import load_dotenv
from .company import COMPANY

load_dotenv()

def create_app():
    app = Flask(__name__, static_folder='static', template_folder='templates')
    app.config.update(
        SECRET_KEY=os.getenv('SECRET_KEY') or secrets.token_hex(32),
        SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax',
        SESSION_COOKIE_SECURE=os.getenv('COOKIE_SECURE', '0') == '1',
        MAX_CONTENT_LENGTH=64 * 1024,
    )
    db_path = os.getenv('DATABASE_PATH', 'instance/espresso.db')
    os.makedirs(os.path.dirname(db_path) or '.', exist_ok=True)

    def db():
        con = sqlite3.connect(db_path)
        con.row_factory = sqlite3.Row
        return con

    with db() as con:
        con.execute('''CREATE TABLE IF NOT EXISTS enquiries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, email TEXT NOT NULL, phone TEXT,
            company TEXT, service TEXT NOT NULL, budget TEXT,
            timeline TEXT, message TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'New',
            created_at TEXT NOT NULL
        )''')

    def admin_required(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if not session.get('admin'): return redirect(url_for('admin_login'))
            return fn(*args, **kwargs)
        return wrapper

    @app.context_processor
    def company_details(): return {'company': COMPANY}

    @app.after_request
    def headers(resp):
        resp.headers['X-Content-Type-Options'] = 'nosniff'
        resp.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        resp.headers['X-Frame-Options'] = 'DENY'
        resp.headers['Permissions-Policy'] = 'camera=(), microphone=(), geolocation=()'
        return resp

    @app.get('/')
    def home(): return render_template('index.html')

    @app.get('/investors')
    def investors(): return render_template('investors.html')

    @app.get('/privacy')
    def privacy(): return render_template('legal.html', page='privacy')

    @app.get('/terms')
    def terms(): return render_template('legal.html', page='terms')

    @app.get('/robots.txt')
    def robots():
        return Response('User-agent: *\nAllow: /\nDisallow: /admin\nDisallow: /api/\n', mimetype='text/plain')

    @app.get('/sitemap.xml')
    def sitemap():
        base = os.getenv('SITE_URL', request.url_root.rstrip('/')).rstrip('/')
        xml = ''.join(f'<url><loc>{base}{p}</loc></url>' for p in ['/', '/investors', '/privacy', '/terms'])
        return Response('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+xml+'</urlset>', mimetype='application/xml')

    @app.post('/api/enquiries')
    def create_enquiry():
        data = request.get_json(silent=True) or request.form
        # Honeypot: silently accept bots without storing.
        if data.get('website_url'): return jsonify(ok=True, message='Thank you. Your enquiry has been received.')
        name = str(data.get('name','')).strip()[:100]
        email = str(data.get('email','')).strip()[:150]
        phone = str(data.get('phone','')).strip()[:40]
        company = str(data.get('company','')).strip()[:150]
        service = str(data.get('service','')).strip()[:120]
        budget = str(data.get('budget','')).strip()[:80]
        timeline = str(data.get('timeline','')).strip()[:80]
        message = str(data.get('message','')).strip()[:5000]
        import re
        if len(name) < 2 or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', email) or not service or len(message) < 10:
            return jsonify(ok=False, message='Please check the required fields and try again.'), 400
        with db() as con:
            cur = con.execute('INSERT INTO enquiries(name,email,phone,company,service,budget,timeline,message,created_at) VALUES(?,?,?,?,?,?,?,?,?)',
                (name,email,phone,company,service,budget,timeline,message,datetime.now(timezone.utc).isoformat()))
            enquiry_id = cur.lastrowid
        return jsonify(ok=True, id=enquiry_id, message='Thank you. Your enquiry has been received. We will get back to you.'), 201

    @app.route('/admin/login', methods=['GET','POST'])
    def admin_login():
        error = None
        if request.method == 'POST':
            user = os.getenv('ADMIN_USERNAME','')
            password = os.getenv('ADMIN_PASSWORD','')
            if user and password and request.form.get('username') == user and secrets.compare_digest(request.form.get('password',''), password):
                session.clear(); session['admin'] = True
                return redirect(url_for('admin_dashboard'))
            error = 'Invalid credentials. Check the deployment environment variables.'
        return render_template('login.html', error=error)

    @app.get('/admin/logout')
    def admin_logout(): session.clear(); return redirect(url_for('admin_login'))

    @app.get('/admin')
    @admin_required
    def admin_dashboard():
        with db() as con:
            rows = con.execute('SELECT * FROM enquiries ORDER BY id DESC').fetchall()
        return render_template('admin.html', enquiries=rows, total=len(rows), new=sum(r['status']=='New' for r in rows))

    @app.post('/admin/status/<int:item_id>')
    @admin_required
    def update_status(item_id):
        status = request.form.get('status','New')
        if status not in ['New','Contacted','In progress','Closed']: abort(400)
        with db() as con: con.execute('UPDATE enquiries SET status=? WHERE id=?',(status,item_id))
        return redirect(url_for('admin_dashboard'))

    @app.get('/admin/export.csv')
    @admin_required
    def export_csv():
        with db() as con: rows = con.execute('SELECT id,name,email,phone,company,service,budget,timeline,message,status,created_at FROM enquiries ORDER BY id DESC').fetchall()
        out = io.StringIO(); writer = csv.writer(out)
        writer.writerow(['ID','Name','Email','Phone','Company','Service','Budget','Timeline','Message','Status','Created at'])
        writer.writerows([tuple(r) for r in rows])
        return Response('\ufeff'+out.getvalue(), mimetype='text/csv', headers={'Content-Disposition':'attachment; filename=espresso-enquiries.csv'})

    return app

app = create_app()
