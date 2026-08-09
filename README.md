# Studio Verve Interiors — Web Platform

A production-oriented Django web application for an interior design studio:
a premium public marketing site plus a role-gated admin panel for running
the site's content, media, blog, and enquiries without touching code.

Full pre-build architecture notes (schema, module structure, URL design,
auth design, theming strategy) were agreed before implementation and are
reflected below.

---

## 1. Features

**Public site**
- Home, About, Services, Projects/Portfolio, Gallery (images + videos), Blog, Contact
- Enquiry form with server-side validation and honeypot anti-spam
- Testimonial submission with moderation before publishing
- SEO: per-page meta tags, sitemap.xml, robots.txt, semantic HTML

**Admin panel** (`/panel/`)
- Dashboard: totals, recent enquiries, most-viewed pages, 30-day enquiry trend
- Content Management (`/panel/content/`): company info, contact details,
  social links, theme colors, logo/favicon, and homepage section
  on/off + display-limit + ordering — all without a deploy
- Enquiries: filter/search, status workflow, internal notes, Excel export
- Testimonial moderation: approve / hide / feature / delete
- Full content CRUD (projects, services, media, blog) via Django's built-in
  admin at `/django-admin/`, restricted to Content Manager / Super Admin roles

**Roles** (Django Groups + real permission checks, enforced server-side)
- Super Admin — full access
- Content Manager — blogs, projects, services, media, company info, testimonials
- Enquiry Manager — enquiries, statuses, notes, Excel export

---

## 2. Architecture

```
config/
  settings/ (base.py, local.py, production.py)
  urls.py, api_urls.py, sitemaps.py
apps/
  accounts/       custom User model, roles, auth views
  core/            SiteSettings (singleton), SectionToggle, PublishableModel
                    base class, context processor, audit-log middleware
  services/
  projects/        + ProjectImage, ProjectVideo
  media_manager/    gallery images/videos
  blog/             CKEditor + django-taggit
  enquiries/        form, status workflow, notes, Excel export
  testimonials/
  analytics/        lightweight, privacy-conscious pageview logging
  dashboard/        admin dashboard + content management views + DRF API
templates/
  base.html, partials/ (navbar, footer, pagination)
  public/, accounts/, admin_panel/, errors/
static/
  css/tokens.css   — every color/spacing/radius as a CSS variable
  js/main.js       — mobile menu + lazy video loading, no framework needed
```

Company info, contact details, social links, and theme colors live in a
single `SiteSettings` singleton row, exposed to every template via a
context processor (`apps.core.context_processors.site_settings`) as `site`.
Nothing is hard-coded in HTML/CSS — see `static/css/tokens.css` for the
design tokens and `templates/base.html` for how `SiteSettings` colors
override the CSS variables live, per request.

---

## 3. Technology Stack

- Django 6.1, Django REST Framework (admin-panel search/stats API)
- PostgreSQL in production, SQLite for local dev (auto-selected via `DATABASE_URL`)
- Tailwind CSS (CDN) + hand-written design-token CSS
- Pillow, django-ckeditor (blog rich text), django-taggit (blog tags), openpyxl (Excel export)
- WhiteNoise for static file serving

---

## 4. Installation

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # then fill in real values
```

## 5. Environment Setup

Edit `.env`. At minimum for local dev you only need a `SECRET_KEY`
(generate one with the command below) — leave `DATABASE_URL` empty to use
SQLite automatically.

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

## 6. Database Setup

```bash
python manage.py migrate
```

For PostgreSQL in production, set `DATABASE_URL` in `.env`, e.g.:
```
DATABASE_URL=postgres://user:password@host:5432/dbname
```

## 7. Running Locally

```bash
python manage.py runserver
```
Visit http://127.0.0.1:8000/

## 8. Creating an Admin User

```bash
python manage.py createsuperuser
```
Then, in `/django-admin/accounts/user/`, set that user's **role** to
`Super Admin` so it can also access `/panel/`.

## 9. Demo Content

```bash
python manage.py seed_demo_data
```
Populates realistic (non-lorem-ipsum) services, projects, blog posts,
testimonials, and gallery images with generated placeholder photography —
swap these for real assets before launch.

## 10. Managing Content

- `/panel/` — dashboard
- `/panel/content/` — company info, contact details, socials, theme colors,
  homepage section toggles and display limits
- `/panel/enquiries/` — enquiry inbox, status workflow, notes, Excel export
- `/panel/testimonials/` — moderation queue
- `/django-admin/` — full CRUD for projects, services, media, blog posts
  (raw Django admin, restricted to staff/Content Manager roles)

## 11. Media Configuration

Local dev stores uploads under `media/`. For production, point
`DEFAULT_FILE_STORAGE` (in `.env`) at a cloud backend — the app uses
Django's storage abstraction throughout, so switching to S3/Cloudinary/Azure
Blob is a settings change, not a code change. Example for S3 (requires
`django-storages`, not installed by default):
```
DEFAULT_FILE_STORAGE=storages.backends.s3.S3Storage
```

## 12. Production Deployment

- Set `DJANGO_SETTINGS_MODULE=config.settings.production`
- Set `DEBUG=False`, a real `SECRET_KEY`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`
- Run `python manage.py collectstatic --noinput`
- Serve with `gunicorn config.wsgi:application` behind a reverse proxy (Nginx/Caddy) with HTTPS
- Production settings enable HSTS, secure cookies, and clickjacking protection by default

## 13. Security Considerations

- CSRF, XSS, and SQL-injection protection via Django's built-ins/ORM
- Passwords hashed via Django's default hasher, never stored in plaintext
- Role checks enforced server-side (views + DRF permission classes), not just hidden in templates
- Honeypot anti-spam on public enquiry/testimonial forms
- Custom 400/403/404/500 pages — no stack traces shown to visitors; errors are logged server-side instead
- Admin-panel write actions are audit-logged (`apps.core.models.AdminAuditLog`)
- **Known follow-up:** `django-ckeditor` bundles CKEditor 4, which upstream
  no longer patches for security issues (Django surfaces this as a
  `ckeditor.W001` warning on every management command). Acceptable for a
  first release with trusted admin users only; before a public launch with
  many editors, migrate to `django-ckeditor-5` or another actively
  maintained rich-text editor.
- File upload validation (extension/size) should be hardened further with
  a dedicated validator (e.g. `django-magic` or a custom MIME-type check)
  before accepting uploads from untrusted users — currently only Django's
  built-in `ImageField`/`FileField` validation is in place.

## 14. Future Improvements

- Swap CKEditor 4 for a maintained CKEditor 5 / Quill integration
- Add Redis-backed caching for the homepage and blog list views
- Add rate limiting (e.g. `django-ratelimit`) on the enquiry/testimonial endpoints
- Wire up `django-storages` for S3/Cloudinary out of the box
- Add a proper analytics opt-in banner if pageview logging is extended beyond path/referrer
- Expand automated tests (currently 25 tests covering auth, RBAC, content visibility, enquiries, and basic security)

---

## Test Suite

```bash
python manage.py test
```
Covers: signup/login/logout, password hashing, role-based access control,
enquiry submission + spam/validation rules, enquiry status workflow +
Excel export authorization, draft/hidden content visibility, testimonial
moderation, and basic CSRF/admin-access security checks.
