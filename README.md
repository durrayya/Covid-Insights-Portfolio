# COVID Insights

A portfolio-ready Flask and Microsoft SQL Server analytics application for exploring historical COVID-19 cases, mortality, vaccinations, policy measures, mobility, testing, and related datasets.

## Highlights

- Premium responsive dark analytics interface with teal/cyan data accents.
- Global overview KPIs and monthly COVID trend chart sourced from SQL Server.
- Interactive country analysis, comparison, vaccination, government policy, and mobility charts.
- Filterable, paginated Data Explorer backed by allow-listed parameterized queries.
- Database-backed feedback and research-request workflows, protected admin request management, and CSV research downloads.
- SQL Server connection settings and credentials kept out of code.

## Stack

Python, Flask, SQL Server, pyodbc, pandas, Chart.js, HTML, CSS, and JavaScript.

## Quick start

1. Install Microsoft ODBC Driver 18 for SQL Server and create a SQL Server database named `CovidInsights` (or choose another name).
2. Execute SQLQuery_covid.sql in SQL Server Management Studio to create the database and tables.
3. Create a virtual environment, activate it, then run `pip install -r requirements.txt`.
4. Copy `.env.example` to `.env` and set `FLASK_SECRET_KEY`, `COVID_ADMIN_PASSWORD`, and your SQL Server values.
5. Run `python test_connection.py`, then start the website with `python app.py`.
6. Open `http://127.0.0.1:5000`.

See [database/SETUP.md](database/SETUP.md) for database details and [TESTING_REPORT.md](TESTING_REPORT.md) for verification status.

## Data attribution

This project uses historical COVID-19 sources represented in the included data files, including Our World in Data, Oxford COVID-19 Government Response Tracker, and Google Community Mobility Reports. Review each source's terms before redistributing data.

## Credits

Original COVID Insights database project supplied by the project owner. UI redesign and portfolio packaging prepared for local GitHub presentation.

## Screenshots

### Main Dashboard
![Main Dashboard](screenshots/main_page.png)

### Data Explorer
![Data Explorer](screenshots/data_explorer.png)

### Country Analysis
![Country Analysis](screenshots/country_analysis.png)

### Country Comparison
![Country Comparison](screenshots/country_comparison.png)

### Vaccination Analysis
![Vaccination Analysis](screenshots/vaccination_analysis.png)

### New Vaccination Analysis
![New Vaccination Analysis](screenshots/new_vaccination_analysis.png)

### Government Policies
![Government Policies](screenshots/gov_policies.png)

### Government Response
![Government Response](screenshots/gov_response.png)

### Public Health Over Time
![Public Health Over Time](screenshots/public_health_over_time.png)

## Project Structure

- `app.py` – Flask application.
- `db_connection.py` – SQL Server connection.
- `import_data.py` – Imports COVID datasets.
- `SQLQuery_covid.sql` – Database and table creation script.
- `data/` – Source CSV datasets.
- `templates/` – HTML pages.
- `static/` – CSS, JavaScript and images.
- `screenshots/` – Website screenshots.