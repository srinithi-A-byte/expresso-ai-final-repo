"""Create a local .env file with fresh secrets and admin credentials."""
from getpass import getpass
from pathlib import Path
import secrets

root = Path(__file__).resolve().parent
env_path = root / '.env'
if env_path.exists():
    print('.env already exists; keeping your current settings.')
    raise SystemExit(0)
username = input('Choose an admin username [espressoadmin]: ').strip() or 'espressoadmin'
while True:
    password = getpass('Choose a strong admin password (minimum 12 characters): ')
    if len(password) >= 12 and not any(ch.isspace() for ch in password):
        break
    print('Use at least 12 characters and do not include spaces.')
secret = secrets.token_urlsafe(48)
safe_user = username.replace('\\', '\\\\').replace('"', '\\"')
safe_password = password.replace('\\', '\\\\').replace('"', '\\"')
content = f'''# Generated locally by setup_local.py. Do not commit this file.
SECRET_KEY={secret}
ADMIN_USERNAME="{safe_user}"
ADMIN_PASSWORD="{safe_password}"
DATABASE_PATH=instance/espresso.db
SITE_URL=http://127.0.0.1:5000
COOKIE_SECURE=0
'''
env_path.write_text(content, encoding='utf-8')
print('\nLocal settings created in .env. Keep your admin credentials private.')
