# ESPRESSO AI — Complete Website Project

A responsive, production-oriented website and enquiry-management starter built from the supplied 11-page Espresso AI pitch deck and the company brief shared in the conversation.

## What's included

- The complete ESPRESSO company brief: AI for Advertising; AI for Media & Content Creation; Workflow Automation; Content Intelligence; Media Technology Solutions; transcription; content drafting; media processing; and the principle that technology should empower creativity, not replace it.

- Complete responsive public website covering the pitch deck's 11 sections: positioning, vision, market need, service offerings, technology stack, film/VFX pipeline, corporate pipeline, revenue opportunity, founder/team, funding utilisation, growth roadmap and contact.
- The original supplied 11-page PDF in `docs/ESPRESSO_AI_Original_Pitch_Deck.pdf` for reference.
- `docs/ESPRESSO_AI_Source_Content_Register.md`: searchable register containing the complete company brief supplied in chat and extracted text from every pitch-deck page.
- A visible About ESPRESSO section reproducing the company brief and all five focus areas.
- Working enquiry form backed by Flask and SQLite.
- Private admin login, enquiry dashboard, status updates and CSV export.
- Privacy Policy, Terms of Use, robots.txt and sitemap.xml.
- Environment-based credentials, security headers, input validation, a honeypot field and deployment configuration.

## Important accuracy notes

The site deliberately preserves the distinctions in the supplied deck:

- ₹2.9 Cr is a Year 1 **pipeline opportunity/target**, not secured revenue.
- PSA for Velammal is labelled **under execution / in delivery**.
- MUSK, Terabyte, Swede (Sellingly), and the wider film/VFX slate are labelled as discussions or opportunities, not confirmed contracts.
- The funding amount and terms remain **TBC**.
- Market statistics are attributed as shown in the deck (FICCI-EY 2025, ORMAX and trade sources). They should be fact-checked and licensed/attributed as needed before investor or public use.

## Run locally (Windows — easiest method)

1. Install Python 3.11 or newer from https://www.python.org/downloads/windows/. During installation, enable **Add Python to PATH**.
2. Extract the ZIP file.
3. Open the extracted `ESPRESSO_AI_FINAL` folder.
4. Double-click `START_HERE_WINDOWS.bat`. It creates the virtual environment, installs the packages, asks you to create a private admin username/password, creates a local SQLite database and starts the website.
5. Open `http://127.0.0.1:5000` in your browser. Admin login: `http://127.0.0.1:5000/admin/login`.

The first-time setup needs an internet connection to install Python packages. Later starts can use the same script; it reuses the virtual environment and your `.env` settings.

## Manual Windows setup (alternative)

1. Install Python 3.11 or newer.
2. Extract this folder.
3. Open Command Prompt in the `ESPRESSO_AI_FINAL` folder.
4. Create and activate a virtual environment:

   ```bat
   py -m venv .venv
   .venv\Scripts\activate
   ```

5. Install dependencies:

   ```bat
   pip install -r requirements.txt
   ```

6. Run `python setup_local.py` to generate a random `SECRET_KEY` and create your private admin username/password. Never publish `.env`.
7. Start the app:

   ```bat
   python run.py
   ```

8. Open `http://127.0.0.1:5000`.
9. Admin: `http://127.0.0.1:5000/admin/login` using the credentials in `.env`.

The SQLite database is created automatically at `instance/espresso.db`. To run the included checks after installing dependencies, use `python -m unittest discover -s tests -v`. The source-content audit can also run without third-party packages: `python tests/content_completeness_check.py`.

## Run on macOS / Linux

From the extracted project folder, run `./START_HERE_MAC_LINUX.sh`. It creates the virtual environment, installs dependencies, creates private local credentials and starts the website.

## Deploy to Render

1. Push this project to a private Git repository.
2. In Render, create a **Web Service** connected to that repository.
3. Runtime: Python. Root directory: leave blank (project root).
4. Build command: `pip install -r requirements.txt`.
5. Start command: `gunicorn wsgi:app`.
6. Add environment variables:
   - `SECRET_KEY`: a long random secret (generate one; do not reuse a password).
   - `ADMIN_USERNAME`: your chosen admin username.
   - `ADMIN_PASSWORD`: a unique strong password.
   - `SITE_URL`: the final HTTPS website URL.
   - `COOKIE_SECURE`: `1` on HTTPS production.
   - `DATABASE_PATH`: `instance/espresso.db` only if using persistent disk.
7. **Persistence warning:** Render's ordinary ephemeral filesystem can lose SQLite data during redeploy/restart. For a live production enquiry system, attach a persistent disk mounted at `/var/data` and set `DATABASE_PATH=/var/data/espresso.db`, or migrate to managed PostgreSQL before accepting real enquiries.
8. Add the final custom domain and configure HTTPS in Render.

## Launch checklist — complete before sharing publicly

- [ ] Confirm the company-approved brand assets, logo, colour direction and any founder/team photos. The deck did not supply a usable approved photo/logo asset, so this version uses a typographic mark and CSS visual treatment rather than inventing a portrait.
- [ ] Confirm that the public phone number and email shown on the website are approved for publication.
- [ ] Confirm exact spelling/capitalisation of all project/client names (including “Cedanc” and “Swede (Sellingly)”) and whether they may be shown publicly.
- [ ] Confirm the market statistics, citations and permission to reproduce them.
- [ ] Confirm the PSA for Velammal wording and delivery status before launch.
- [ ] Confirm founder biography and the ₹70 Cr combined billing statement before investor-facing use.
- [ ] Add the funding amount and terms only when approved; currently shown as TBC.
- [ ] Set production secrets and persistent database storage.
- [ ] Test a real enquiry end-to-end and confirm it appears in `/admin` and CSV export.
- [ ] Confirm privacy retention/contact details and have the policy reviewed for the company's actual practices.
- [ ] Connect domain, verify HTTPS, test mobile/desktop and check all links.

## Project structure

```text
ESPRESSO_AI_FINAL/
├── app/
│   ├── __init__.py
│   ├── static/
│   │   ├── main.js
│   │   └── style.css
│   └── templates/
│       ├── admin.html
│       ├── index.html
│       ├── legal.html
│       └── login.html
├── docs/ESPRESSO_AI_Original_Pitch_Deck.pdf
├── docs/ESPRESSO_AI_Source_Content_Register.md
├── START_HERE_WINDOWS.bat
├── START_HERE_MAC_LINUX.sh
├── setup_local.py
├── tests/test_app.py
├── .env.example
├── .gitignore
├── render.yaml
├── requirements.txt
├── run.py
└── wsgi.py
```

## Scope and honest launch status

This archive is a complete source project that can be run and deployed. It is **not already hosted or connected to a domain**; live launch requires the owner's hosting account, domain and production secrets. The website does not claim that discussions are signed contracts. No payment, booking or SaaS customer portal was specified in the supplied deck, so those have not been fabricated.
