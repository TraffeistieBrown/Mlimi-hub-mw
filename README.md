# Mlimi Hub

**Smart farming platform for Malawi** — crop & livestock health awareness, farm records, marketplace and trusted knowledge in one place.

**Requirements baseline:** Mlimi Hub Requirements v2.4 Final (29 Nov 2026), with v2.5 Final (12 Dec 2026) amendments applied.  
This repository is an extensible **Release 1** implementation foundation. It does not claim that external payment providers or a trained diagnostic model are already operational in production.

## UI polish (this package)
- Cleaner navigation, sticky header and multi-column footer
- Stronger visual hierarchy on home, dashboard and packages
- Improved empty states, auth screens and accessibility (skip link, focus styles, ARIA labels)
- Refined design tokens (forest / harvest palette) and mobile-friendly layout
- Bootstrap Icons for clearer actions

## Included modules
- Responsive Bootstrap 5 website, forest-green/harvest visual identity, dashboard and guest marketplace browsing.
- Custom phone-number account model, optional email, server-side 18+ validation, password policy, phone/email login, OTP logs and hard maximum of 10 OTP requests per phone number per Africa/Blantyre calendar day.
- v2.5 login progressive lockout, password-strength meter, post-login full name and package badge, English/Chichewa selector.
- Admin-managed Mlimi Sell, Mlimi Scan and Mlimi Complete package catalogue and weekly/monthly prices (starter prices are editable examples, not final commercial decisions).
- Trial subscription workflow (7 days; 3 scans/1 listing are stated in UI; scan allowance accounting should be finalised before production).
- Crop and livestock catalogue seeded with 34 crop entries and 16 animal categories, including all crop and livestock names proposed in v2.4 plus additional common farm categories.
- Farm record models: crop, livestock, expenses/income, harvest stock, disease event and diary.
- Marketplace listings and mini sale-history model; community posts; expert request workflow; searchable knowledge library.
- AI scanner upload/history with safe default “Unable to determine”; no fabricated diagnoses or medicine/pesticide dosages.
- PWA shell with service worker and web manifest for static shell caching.
- Django admin registration for operational data management, including AuditLog and OtpRequestLog.

## Important scope and production notes
The specification includes several integrations and high-assurance functions that require provider accounts, credentials, domain review or validated data. They are not falsely represented as live in this starter:

1. **AI diagnosis:** `scanner/services.py` deliberately returns `Unable to determine` until a real model is trained, independently evaluated on held-out Malawi-relevant data, calibrated to a confidence threshold, reviewed by agricultural/veterinary experts and configured with `AI_MODEL_PATH`. Catalogue entries are not AI-supported by default. Never turn on `is_ai_supported` without evidence.
2. **OTP:** development console adapter prints codes in the server terminal. Email adapter uses Django email. Production SMS and WhatsApp Business API adapters must be implemented with approved providers. The daily cap and logs are enforced in the service.
3. **Payments:** package purchase is intentionally not activated from a link or screenshot. Implement PayChangu checkout + signed webhook verification + idempotency before accepting money. Add provider credentials to `.env` only on the server.
4. **Weather, maps, crop-calendar recommendations and district early-warning aggregation:** models / extension points are present or outlined, but live weather and district maps need selected data providers, consent, privacy review and Malawi expert validation.
5. **Guest OTP interactions:** GuestSession and OtpRequestLog models are included. Guest OTP like/comment/contact flow is a next implementation milestone; do not expose seller phone numbers publicly.
6. **Exports:** record models are included. XLSX/DOCX/PDF export endpoints are a next milestone; install packages are listed.
7. **Offline sync:** service worker caches the application shell only. Full IndexedDB queue, conflict resolution and safe background sync must be added before claiming offline record creation/synchronisation is complete.
8. **Chichewa:** language selection and Django i18n configuration are included. Critical translations must be supplied and reviewed by a native Chichewa speaker before launch; English fallback is used until then.

## Quick start (Windows)
1. Install Python 3.11+ and PostgreSQL 15+.
2. Create a database and user, e.g. `mlimi_hub` and `mlimi_user`.
3. Open this folder in VS Code. Create a virtual environment:
   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   copy .env.example .env
   ```
4. Edit `.env` and set `DATABASE_URL` to your PostgreSQL credentials. Keep `DEBUG=True` only for local development.
5. Run:
   ```powershell
   python manage.py makemigrations accounts agriculture subscriptions scanner marketplace community knowledge
   python manage.py migrate
   python manage.py seed_data
   python manage.py createsuperuser
   python manage.py runserver
   ```
6. Visit `http://127.0.0.1:8000/` and admin at `/admin/`.

### Quick local SQLite alternative
For a quick demonstration without PostgreSQL, remove or comment out `DATABASE_URL` in `.env`; settings fall back to local SQLite. PostgreSQL is the specified production database.

## Default seed catalogue
`python manage.py seed_data` inserts:
- **Crops:** maize, tomato, Irish potato, onion, carrot, common bean, groundnut, cassava, sweet potato, rice, soybean, cabbage, banana, sorghum, millet, pigeon pea, cowpea, sunflower, sesame, pumpkin, watermelon, chilli pepper, eggplant, okra, mango, papaya, pineapple, avocado, lemon, tea, coffee, tobacco, sugarcane and cassava leaves.
- **Animals:** cattle, goat, chicken, sheep, pig, rabbit, duck, turkey, fish, guinea fowl, donkey, pigeon, quail, bee, dog and cat.
- **Knowledge starter entries:** maize fall armyworm, tomato early blight, cassava mosaic disease, chicken Newcastle disease, cattle lumpy skin disease and goat internal parasites. These are marked **Pending expert review**; they are educational starter text, not medical prescriptions.

All catalogues are editable through Django admin. The project PDF's initial AI proposal lists 13 crops and 9 livestock categories as catalogue candidates and explicitly says that categories must only be enabled for AI after labelled data, expert review and held-out evaluation.

## Core routes
- `/` public landing page
- `/accounts/register/`, `/accounts/login/`, `/accounts/verify/`
- `/dashboard/`
- `/marketplace/`
- `/farm/catalogue/`, `/farm/records/`
- `/scanner/`
- `/community/`
- `/library/` (Mlimi Complete entitlement)
- `/plans/`
- `/admin/`

## Security checklist before deployment
- Generate a strong `DJANGO_SECRET_KEY`; set `DEBUG=False`, correct `ALLOWED_HOSTS`, HTTPS and secure cookie settings.
- Configure production email, SMS, WhatsApp, PayChangu and weather providers; test signatures and webhook replay/idempotency.
- Add CAPTCHA/device abuse controls and a real IP throttle at proxy/application level; OTP cap is per phone in this starter.
- Add consent/retention workflows, privacy notice, data export/deletion, guest moderation, audit all admin mutations, and encrypt backups off-site.
- Add automated migrations to source control, CI tests, monitoring, error reporting, backup restore drills, and least-privilege staff roles.
- Add CSRF-safe guest actions and seller contact reveal only after successful guest phone verification.
- Build and evaluate AI model with documented dataset source, class counts, labelling, train/validation/test split, confusion matrix and per-class metrics.
- Validate Chichewa copy and all farming/veterinary guidance with qualified local reviewers.

## Notes about requirements mapping
The system follows the three-package model and the access boundaries in the PDFs. The v2.5 amendments supersede earlier wording for the password meter, 10-OTP daily cap, stronger login, full-name/package header, and initial audit/OTP log tables. Some functions remain integration or next-phase work as itemised above; the README is deliberately transparent so a demonstration cannot be mistaken for a production-ready payment/AI service.
