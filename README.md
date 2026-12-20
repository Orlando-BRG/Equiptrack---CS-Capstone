# EquipTrack

EquipTrack 2.0 is a web application for tracking commercial kitchen equipment projects for multi-location restaurant chains. A project manager can see every piece of equipment for every new store, update its status, spot late and at-risk items before a store opening is affected, and compare the quoted margin with the actual margin.

The idea comes from my work as a Project Manager in commercial kitchen equipment, where this information usually lives in spreadsheets and email threads.

Built by Orlando Boff Rodrigues Gomes for CS 499: Computer Science Capstone, Avila University (Fall 2026). **All client names, stores, and prices are fictional sample data.**

![Dashboard](docs/screenshots/dashboard.png)

## Features

- **Login and three roles:** Project Manager, Account Manager, and View Only. Every page checks permissions on the server, so a user who types a restricted address gets a 403 page, not just a hidden button.
- **Projects, locations, and equipment items:** clients, projects, store locations, and equipment with quantity, cost, sell price, and required delivery date.
- **Status tracking with history:** each item moves through Ordered → Shipped → Delivered → Installed. Every change is saved with who made it and when, and shown on the project page.
- **At-risk dashboard:** an item that is still *Ordered* is **late** if its required date has passed, and **at risk** if it is due in 14 days or less.
- **Margin report:** compares the quoted margin with the actual margin calculated from the equipment lines. A negative difference is shown in red.
- **Notes:** Project Managers and Account Managers can add notes to a project.
- **Health check:** `/health/` returns `{"status": "ok", "database": "ok"}` so a monitoring tool can check that the app and database respond.

## Roles and permissions

| Action | Project Manager | Account Manager | View Only |
|---|:---:|:---:|:---:|
| View dashboard and projects | ✓ | ✓ | ✓ |
| Add clients, projects, locations, items | ✓ | | |
| Change item status / edit items | ✓ | | |
| Add notes | ✓ | ✓ | |
| View margin report | ✓ | ✓ | |

## Tech stack

- Python 3.13 and Django 6.1 (layered monolith: templates → views/business rules → Django ORM)
- SQLite for development (PostgreSQL planned for production)
- Bootstrap 5.3 for the pages
- pytest and pytest-django for automated tests
- GitHub Actions runs the tests on every push and pull request

## How to run it on your computer (Mac or Windows)

You need Python 3.13 installed. Open a terminal in the project folder, then:

1. Create and turn on a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   ```

2. Install the requirements:

   ```bash
   pip install -r requirements.txt
   ```

3. Create the database tables:

   ```bash
   python manage.py migrate
   ```

4. Load the roles, three demo users, and fictional sample data:

   ```bash
   python manage.py load_sample_data
   ```

5. Start the server:

   ```bash
   python manage.py runserver
   ```

6. Open <http://127.0.0.1:8000> and log in with one of the demo users. The password for all three is `Demo-Pass-2026`.

   | Username | Role |
   |---|---|
   | `pm_demo` | Project Manager |
   | `am_demo` | Account Manager |
   | `viewer_demo` | View Only |

To start over with fresh sample data, delete `db.sqlite3` and repeat steps 3 and 4.

## Environment variables

For local development, nothing needs to be set. For a real server, set these before starting the app (following the Django deployment checklist):

| Variable | What it does | Development default |
|---|---|---|
| `DJANGO_SECRET_KEY` | Secret key used for sessions and security tokens. Use a long random value. | an insecure development key |
| `DJANGO_DEBUG` | Set to `False` in production so error pages never show code or settings. | `True` |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated host names the app will answer to. | `127.0.0.1,localhost` |

You can check production settings with:

```bash
DJANGO_DEBUG=False DJANGO_SECRET_KEY=change-me DJANGO_ALLOWED_HOSTS=example.com python manage.py check --deploy
```

The two warnings left (HTTPS redirect and HSTS) are handled by the HTTPS web server (Nginx) in the deployment plan.

## Running the tests

```bash
pytest -v
```

There are 24 automated tests. They cover:

- the at-risk rule, including the 14-day and 15-day boundary
- margin math, including a project with no items (no division by zero)
- page access for each role, including 403 responses
- status changes being saved in the history, from both the status button and the edit form
- the dashboard counts with the sample data
- the health check

## Quick demo walkthrough

1. Log in as `pm_demo`. The dashboard shows 1 late item and 4 at-risk items.
2. Open the project, edit an at-risk item, and change its required date to yesterday. It moves to the **Late** list.
3. Change an item's status to *Shipped* and click **Save**. It appears in **Status history** and leaves the dashboard.
4. Open **Margin report**: quoted 18.00%, actual 17.57%, difference −0.43 points in red.
5. Log out and log in as `viewer_demo`. There are no edit buttons, and opening `/reports/margins/` shows the 403 page.

## Screenshots

| Margin report | Status history |
|---|---|
| ![Margin report](docs/screenshots/margin-report.png) | ![Status history](docs/screenshots/status-history.png) |

![Access denied for the View Only role](docs/screenshots/access-denied.png)

## Project structure

```
equiptrack/
├── config/            Django settings and main URLs
├── tracker/
│   ├── models.py      Client, Project, Location, EquipmentItem, StatusChange, Note
│   ├── views.py       pages and permission checks
│   ├── forms.py
│   ├── templates/     Bootstrap pages
│   ├── management/commands/   setup_roles, load_sample_data
│   └── tests/         pytest tests
├── docs/screenshots/
└── .github/workflows/tests.yml
```

## Future work

- Deploy with PostgreSQL behind Nginx with HTTPS
- Vendor lateness report (which vendors ship late most often)
- Charts on the dashboard
- Import equipment lists from a spreadsheet

## AI use

AI tools (Claude) were used during this project for research, explaining error messages, and help with parts of the code and documentation. All code was reviewed, run, and tested before it was merged.
