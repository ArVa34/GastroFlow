# GastroFlow

**Your menu, on every table.** GastroFlow is an online shop for restaurant owners. They buy QR print products (table cards, stands, stickers, posters), digital menu templates and setup services. Buying a menu template unlocks GastroFlow Studio.

Student project for ITC4214 Internet Programming, built with Django 5.2.

**Live site:** https://gastroflow.pythonanywhere.com

## Features

- **Shop** with categories and sub-categories, product pages and product photos
- **Search** by name or description, with filters for price range and product type, sorting and pagination
- **Accounts**: sign-up with validation, login, logout (POST), profile editing
- **Personal dashboard** ("My GastroFlow"): orders, total spent, recently viewed products, ratings
- **Recommender**: products from the categories you view most that you haven't opened yet; visitors see the top-rated products
- **Star ratings** saved with `fetch`, no page reload
- **Cart and checkout** (cart in the session, order saved in one database transaction) and **order history**
- **Roles**: visitor, customer, Studio member (granted automatically when a menu template is bought), staff
- **Back-office** for staff: create, edit and delete products (with image upload), categories and users; read contact messages
- **Analytics** for staff: revenue per day, best sellers, top rated, views per category, with date and category filters (ORM aggregation, JSON endpoint, Chart.js)
- **Contact form** saved to the database
- **Dark mode**, remembered in the browser
- Custom **403, 404 and 500** pages

## Demo accounts

| Role          | Username           | Password       |
| ------------- | ------------------ | -------------- |
| Staff (admin) | `arva`             | [arva2027]     |
| Studio member | `test_studio_user` | [qwerty2027!!] |
| Customer      | `testuser`         | [qwerty2027!!] |

## Tech stack

Python 3.13 (server) / 3.14 (development) · Django 5.2 · SQLite · Bootstrap 5.3 · Chart.js 4 · vanilla JavaScript (`fetch`) · Pillow · python-dotenv · PythonAnywhere

## Project structure

| App          | What it does                                      | Models                           |
| ------------ | ------------------------------------------------- | -------------------------------- |
| `core`       | Home, privacy, contact page, shared layout        | ContactMessage                   |
| `accounts`   | Sign-up, login, profile, dashboard, roles         | (Django's User)                  |
| `catalog`    | Shop, search, ratings, view tracking, recommender | Category, Item, Rating, ItemView |
| `orders`     | Cart, checkout, order history                     | Order, OrderItem                 |
| `backoffice` | Staff management pages                            | –                                |
| `analytics`  | Staff charts and JSON endpoint                    | –                                |
| `studio`     | Studio entry page for template owners             | –                                |

Shared templates (`base.html`, partials, error pages) are in `templates/`; CSS and JavaScript are in `static/`.

## Run it locally

```bash
git clone https://github.com/ArVa34/GastroFlow.git
cd GastroFlow
python3 -m venv venv
source venv/bin/activate            # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                # then edit .env (see below)
python manage.py migrate
python manage.py loaddata demo_products
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000.

### Settings in `.env`

| Name                   | Example (local)         | Meaning                        |
| ---------------------- | ----------------------- | ------------------------------ |
| `SECRET_KEY`           | a long random string    | Django's secret key            |
| `DEBUG`                | `True`                  | `False` on the live server     |
| `ALLOWED_HOSTS`        | `127.0.0.1,localhost`   | Comma-separated host names     |
| `CSRF_TRUSTED_ORIGINS` | `http://127.0.0.1:8000` | Full origins, comma-separated  |
| `ADMIN_URL`            | `qwerty2027/`           | Secret path for Django's admin |

Generate a key with:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

## Tests

```bash
python manage.py test
```

14 tests cover sign-up validation, login redirects, role access (403), checkout and Studio access, other users' orders (404), search, the rating endpoint, the analytics JSON and the contact form.

## Deployment (PythonAnywhere)

1. Clone the repository, create a Python 3.13 virtualenv and run `pip install -r requirements.txt`.
2. Create `.env` with `DEBUG=False`, a new `SECRET_KEY`, the site's host name and a secret `ADMIN_URL`.
3. Run `migrate`, `loaddata demo_products` and `collectstatic`.
4. Web tab: manual configuration, WSGI file pointing to `config.settings`, static mappings `/static/` → `staticfiles/` and `/media/` → `media/`, **Force HTTPS** on.
5. To update: `git pull`, `pip install -r requirements.txt`, `migrate`, `collectstatic`, then Reload.

## Credits

- Product images were generated with Claude (Anthropic) from HTML/CSS mock-ups and screenshots of GastroFlow's own menu templates.
- [Django](https://www.djangoproject.com/), [Bootstrap](https://getbootstrap.com/), [Chart.js](https://www.chartjs.org/), [Pillow](https://python-pillow.org/), [python-dotenv](https://pypi.org/project/python-dotenv/)
- Fonts: Inter and Playfair Display from [Google Fonts](https://fonts.google.com/)
- AI tools were used during development; see the project report for the AI declaration.
