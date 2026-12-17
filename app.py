import csv
import io
from flask import Response
from flask import Flask, render_template, jsonify, request, session, redirect, url_for
import os
from db_connection import get_connection
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

app.secret_key = os.environ.get("FLASK_SECRET_KEY")
ADMIN_PASSWORD = os.environ.get("COVID_ADMIN_PASSWORD")

if not app.secret_key or not ADMIN_PASSWORD:
    raise RuntimeError("Please configure FLASK_SECRET_KEY and COVID_ADMIN_PASSWORD.")

# ==========================================
# HELPER FUNCTIONS
# ==========================================

def format_number(value):
    if value is None:
        return "N/A"
    return f"{value:,.0f}"


def safe_int(value):
    if value is None:
        return None
    return int(value)


def format_date(value):
    if value is None:
        return None
    return value.strftime("%Y-%m-%d")


# ==========================================
# HOMEPAGE
# ==========================================

@app.route("/")
def home():

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT TOP 1
                cd.TotalCases,
                cd.TotalDeaths
            FROM CovidCasesDeaths cd
            INNER JOIN Location l
                ON cd.LocationID = l.LocationID
            INNER JOIN DateDimension d
                ON cd.DateID = d.DateID
            WHERE l.LocationName = 'World'
              AND (
                    cd.TotalCases IS NOT NULL
                    OR cd.TotalDeaths IS NOT NULL
              )
            ORDER BY d.FullDate DESC
        """)

        covid_result = cursor.fetchone()

        total_cases = covid_result[0] if covid_result else None
        total_deaths = covid_result[1] if covid_result else None

        cursor.execute("""
            SELECT TOP 1
                v.TotalVaccinations
            FROM CovidVaccinations v
            INNER JOIN Location l
                ON v.LocationID = l.LocationID
            INNER JOIN DateDimension d
                ON v.DateID = d.DateID
            WHERE l.LocationName = 'World'
              AND v.TotalVaccinations IS NOT NULL
            ORDER BY d.FullDate DESC
        """)

        vaccination_result = cursor.fetchone()

        total_vaccinations = (
            vaccination_result[0] if vaccination_result else None
        )

        cursor.execute("""
            SELECT COUNT(*)
            FROM Location
            WHERE LocationName <> 'World'
        """)

        total_locations = cursor.fetchone()[0]

        stats = {
            "cases": format_number(total_cases),
            "deaths": format_number(total_deaths),
            "vaccinations": format_number(total_vaccinations),
            "locations": format_number(total_locations)
        }

        return render_template("index.html", stats=stats)

    finally:
        cursor.close()
        connection.close()


# ==========================================
# GLOBAL COVID TRENDS API
# ==========================================

@app.route("/api/global-trends")
def global_trends():

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT
                CONVERT(VARCHAR(7), d.FullDate, 120) AS Month,
                SUM(ISNULL(cd.NewCases, 0)) AS TotalNewCases,
                SUM(ISNULL(cd.NewDeaths, 0)) AS TotalNewDeaths
            FROM CovidCasesDeaths cd
            INNER JOIN Location l
                ON cd.LocationID = l.LocationID
            INNER JOIN DateDimension d
                ON cd.DateID = d.DateID
            WHERE l.LocationName = 'World'
            GROUP BY
                YEAR(d.FullDate),
                MONTH(d.FullDate),
                CONVERT(VARCHAR(7), d.FullDate, 120)
            ORDER BY
                YEAR(d.FullDate),
                MONTH(d.FullDate)
        """)

        rows = cursor.fetchall()

        data = []

        for row in rows:
            data.append({
                "month": row[0],
                "cases": safe_int(row[1]) or 0,
                "deaths": safe_int(row[2]) or 0
            })

        return jsonify(data)

    finally:
        cursor.close()
        connection.close()


# ==========================================
# COUNTRY ANALYSIS PAGE
# ==========================================

@app.route("/country-analysis")
def country_analysis():

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT LocationID, LocationName
            FROM Location
            WHERE LocationName <> 'World'
            ORDER BY LocationName
        """)

        countries = cursor.fetchall()

        return render_template(
            "country_analysis.html",
            countries=countries
        )

    finally:
        cursor.close()
        connection.close()


# ==========================================
# COUNTRY-SPECIFIC COVID TRENDS API
# ==========================================

@app.route("/api/country-trends/<int:location_id>")
def country_trends(location_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT LocationName
            FROM Location
            WHERE LocationID = ?
        """, (location_id,))

        country = cursor.fetchone()

        if country is None or country[0] == "World":
            return jsonify({"error": "Country not found"}), 404

        cursor.execute("""
            SELECT
                d.FullDate,
                cd.NewCases,
                cd.NewDeaths,
                cd.TotalCases,
                cd.TotalDeaths
            FROM CovidCasesDeaths cd
            INNER JOIN DateDimension d
                ON cd.DateID = d.DateID
            WHERE cd.LocationID = ?
            ORDER BY d.FullDate
        """, (location_id,))

        rows = cursor.fetchall()

        data = []

        for row in rows:
            data.append({
                "date": format_date(row[0]),
                "cases": safe_int(row[1]) or 0,
                "deaths": safe_int(row[2]) or 0,
                "total_cases": safe_int(row[3]) or 0,
                "total_deaths": safe_int(row[4]) or 0
            })

        return jsonify(data)

    finally:
        cursor.close()
        connection.close()


# ==========================================
# COUNTRY COMPARISON PAGE
# ==========================================

@app.route("/country-comparison")
def country_comparison():

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT LocationID, LocationName
            FROM Location
            WHERE LocationName <> 'World'
            ORDER BY LocationName
        """)

        countries = cursor.fetchall()

        return render_template(
            "country_comparison.html",
            countries=countries
        )

    finally:
        cursor.close()
        connection.close()


# ==========================================
# COUNTRY COMPARISON API
# ==========================================

@app.route("/api/compare/<int:country_a>/<int:country_b>")
def compare_countries(country_a, country_b):

    if country_a == country_b:
        return jsonify({
            "error": "Select two different countries"
        }), 400

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT
                l.LocationName,
                d.FullDate,
                cd.TotalCases,
                cd.TotalDeaths
            FROM CovidCasesDeaths cd
            INNER JOIN Location l
                ON cd.LocationID = l.LocationID
            INNER JOIN DateDimension d
                ON cd.DateID = d.DateID
            WHERE cd.LocationID IN (?, ?)
            ORDER BY d.FullDate, l.LocationName
        """, (country_a, country_b))

        rows = cursor.fetchall()

        data = []

        for row in rows:
            data.append({
                "country": row[0],
                "date": format_date(row[1]),
                "cases": safe_int(row[2]) or 0,
                "deaths": safe_int(row[3]) or 0
            })

        return jsonify(data)

    finally:
        cursor.close()
        connection.close()


# ==========================================
# VACCINATION ANALYSIS PAGE
# ==========================================

@app.route("/vaccination-analysis")
def vaccination_analysis():

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT LocationID, LocationName
            FROM Location
            WHERE LocationName <> 'World'
            ORDER BY LocationName
        """)

        countries = cursor.fetchall()

        return render_template(
            "vaccination_analysis.html",
            countries=countries
        )

    finally:
        cursor.close()
        connection.close()


# ==========================================
# VACCINATION DATA API
# ==========================================

@app.route("/api/vaccination-trends/<int:location_id>")
def vaccination_trends(location_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT LocationID
            FROM Location
            WHERE LocationID = ?
              AND LocationName <> 'World'
        """, (location_id,))

        if not cursor.fetchone():
            return jsonify({
                "error": "Country not found"
            }), 404

        cursor.execute("""
            SELECT
                d.FullDate,
                v.TotalVaccinations,
                v.PeopleVaccinated,
                v.PeopleFullyVaccinated,
                v.TotalBoosters,
                v.NewVaccinations
            FROM CovidVaccinations v
            INNER JOIN DateDimension d
                ON v.DateID = d.DateID
            WHERE v.LocationID = ?
            ORDER BY d.FullDate
        """, (location_id,))

        rows = cursor.fetchall()

        vaccination_data = []

        for row in rows:
            vaccination_data.append({
                "date": format_date(row[0]),
                "total_vaccinations": safe_int(row[1]),
                "people_vaccinated": safe_int(row[2]),
                "fully_vaccinated": safe_int(row[3]),
                "boosters": safe_int(row[4]),
                "new_vaccinations": safe_int(row[5])
            })

        return jsonify(vaccination_data)

    finally:
        cursor.close()
        connection.close()


# ==========================================
# GOVERNMENT POLICY ANALYSIS PAGE
# ==========================================

@app.route("/government-policy")
def government_policy():

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT LocationID, LocationName
            FROM Location
            WHERE LocationName <> 'World'
            ORDER BY LocationName
        """)

        countries = cursor.fetchall()

        return render_template(
            "government_policy.html",
            countries=countries
        )

    finally:
        cursor.close()
        connection.close()


# ==========================================
# GOVERNMENT POLICY DATA API
# ==========================================

@app.route("/api/government-policy/<int:location_id>")
def government_policy_data(location_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        # Validate selected country
        cursor.execute("""
            SELECT LocationName
            FROM Location
            WHERE LocationID = ?
              AND LocationName <> 'World'
        """, (location_id,))

        country = cursor.fetchone()

        if not country:
            return jsonify({
                "error": "Country not found"
            }), 404

        # Retrieve government policy history
        cursor.execute("""
            SELECT
                d.FullDate,
                gp.C1mSchoolClosing,
                gp.C2mWorkplaceClosing,
                gp.C3mCancelPublicEvents,
                gp.C4mRestrictionsOnGatherings,
                gp.C5mClosePublicTransport,
                gp.C6mStayAtHomeRequirements,
                gp.H2TestingPolicy,
                gp.H3ContactTracing,
                gp.H6mFacialCoverings,
                gp.H7VaccinationPolicy,
                gp.StringencyIndex,
                gp.ContainmentHealthIndex

            FROM GovernmentPolicy gp

            INNER JOIN DateDimension d
                ON gp.DateID = d.DateID

            WHERE gp.LocationID = ?

            ORDER BY d.FullDate
        """, (location_id,))

        rows = cursor.fetchall()

        data = []

        for row in rows:

            data.append({
                "date": format_date(row[0]),

                "school_closing": float(row[1]) if row[1] is not None else None,

                "workplace_closing": float(row[2]) if row[2] is not None else None,

                "public_events": float(row[3]) if row[3] is not None else None,

                "gathering_restrictions": float(row[4]) if row[4] is not None else None,

                "public_transport": float(row[5]) if row[5] is not None else None,

                "stay_home": float(row[6]) if row[6] is not None else None,

                "testing_policy": float(row[7]) if row[7] is not None else None,

                "contact_tracing": float(row[8]) if row[8] is not None else None,

                "facial_coverings": float(row[9]) if row[9] is not None else None,

                "vaccination_policy": float(row[10]) if row[10] is not None else None,

                "stringency_index": float(row[11]) if row[11] is not None else None,

                "containment_health_index": float(row[12]) if row[12] is not None else None
            })

        return jsonify(data)

    finally:
        cursor.close()
        connection.close()


# ==========================================
# RUN FLASK APPLICATION
# ==========================================

# ==========================================
# MOBILITY TRENDS PAGE
# ==========================================

@app.route("/mobility-trends")
def mobility_trends():

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT LocationID, LocationName
            FROM Location
            WHERE LocationName <> 'World'
            ORDER BY LocationName
        """)

        countries = cursor.fetchall()

        return render_template(
            "mobility_trends.html",
            countries=countries
        )

    finally:
        cursor.close()
        connection.close()


# ==========================================
# MOBILITY DATA API
# ==========================================

@app.route("/api/mobility-trends/<int:location_id>")
def mobility_trends_data(location_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        # Validate country
        cursor.execute("""
            SELECT LocationName
            FROM Location
            WHERE LocationID = ?
              AND LocationName <> 'World'
        """, (location_id,))

        country = cursor.fetchone()

        if not country:
            return jsonify({"error": "Country not found"}), 404

        # Retrieve mobility records
        cursor.execute("""
            SELECT
                d.FullDate,
                gm.RetailRecreation,
                gm.GroceryPharmacy,
                gm.Parks,
                gm.TransitStations,
                gm.Workplaces,
                gm.Residential

            FROM GoogleMobility gm

            INNER JOIN DateDimension d
                ON gm.DateID = d.DateID

            WHERE gm.LocationID = ?

            ORDER BY d.FullDate
        """, (location_id,))

        rows = cursor.fetchall()

        data = []

        for row in rows:

            data.append({
                "date": row[0].strftime("%Y-%m-%d") if row[0] else None,

                "retail_recreation": float(row[1]) if row[1] is not None else None,

                "grocery_pharmacy": float(row[2]) if row[2] is not None else None,

                "parks": float(row[3]) if row[3] is not None else None,

                "transit_stations": float(row[4]) if row[4] is not None else None,

                "workplaces": float(row[5]) if row[5] is not None else None,

                "residential": float(row[6]) if row[6] is not None else None
            })

        return jsonify(data)

    finally:
        cursor.close()
        connection.close()

# ==========================================
# DATA EXPLORER PAGE
# ==========================================

@app.route("/data-explorer")
def data_explorer():

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT LocationID, LocationName
            FROM Location
            WHERE LocationName <> 'World'
            ORDER BY LocationName
        """)

        countries = cursor.fetchall()

        return render_template(
            "data_explorer.html",
            countries=countries
        )

    finally:
        cursor.close()
        connection.close()


# ==========================================
# DATA EXPLORER API
# ==========================================

@app.route("/api/data-explorer")
def data_explorer_api():

    from flask import request

    # Only allow these datasets and columns
    datasets = {

        "cases": {
            "table": "CovidCasesDeaths",
            "columns": [
                "TotalCases",
                "NewCases",
                "TotalDeaths",
                "NewDeaths",
                "TotalCasesPerMillion",
                "TotalDeathsPerMillion"
            ]
        },

        "vaccinations": {
            "table": "CovidVaccinations",
            "columns": [
                "TotalVaccinations",
                "PeopleVaccinated",
                "PeopleFullyVaccinated",
                "TotalBoosters",
                "NewVaccinations"
            ]
        },

        "testing": {
            "table": "CovidTesting",
            "columns": [
                "TotalTests",
                "NewTests",
                "TotalTestsPerThousand",
                "NewTestsPerThousand",
                "PositiveRate",
                "TestsPerCase"
            ]
        },

        "hospitalizations": {
            "table": "CovidHospitalizations",
            "columns": [
                "HospitalPatients",
                "HospitalPatientsPerMillion",
                "WeeklyHospitalAdmissions",
                "ICUPatients",
                "ICUPatientsPerMillion",
                "WeeklyICUAdmissions"
            ]
        },

        "excess_mortality": {
            "table": "ExcessMortality",
            "columns": [
                "ExcessMortality",
                "ExcessMortalityCumulative"
            ]
        },

        "mobility": {
            "table": "GoogleMobility",
            "columns": [
                "RetailRecreation",
                "GroceryPharmacy",
                "Parks",
                "TransitStations",
                "Workplaces",
                "Residential"
            ]
        },

        "policies": {
            "table": "GovernmentPolicy",
            "columns": [
                "C1mSchoolClosing",
                "C2mWorkplaceClosing",
                "C3mCancelPublicEvents",
                "C4mRestrictionsOnGatherings",
                "C5mClosePublicTransport",
                "C6mStayAtHomeRequirements",
                "H2TestingPolicy",
                "H3ContactTracing",
                "H6mFacialCoverings",
                "H7VaccinationPolicy",
                "StringencyIndex",
                "ContainmentHealthIndex"
            ]
        }

    }

    dataset = request.args.get("dataset", "cases")

    if dataset not in datasets:
        return jsonify({"error": "Invalid dataset"}), 400

    location_id = request.args.get("country", "")
    start_date = request.args.get("start_date", "")
    end_date = request.args.get("end_date", "")

    try:
        page = max(1, int(request.args.get("page", 1)))
        page_size = min(100, max(1, int(request.args.get("page_size", 25))))
    except ValueError:
        return jsonify({"error": "Invalid pagination values"}), 400

    offset = (page - 1) * page_size

    selected = datasets[dataset]

    table = selected["table"]
    columns = selected["columns"]

    selected_columns = ", ".join(
        f"t.[{column}]" for column in columns
    )

    sql = f"""
        SELECT
            l.LocationName,
            d.FullDate,
            {selected_columns}
        FROM [{table}] t
        INNER JOIN Location l
            ON t.LocationID = l.LocationID
        INNER JOIN DateDimension d
            ON t.DateID = d.DateID
        WHERE 1 = 1
    """

    count_sql = f"""
        SELECT COUNT(*)
        FROM [{table}] t
        INNER JOIN Location l
            ON t.LocationID = l.LocationID
        INNER JOIN DateDimension d
            ON t.DateID = d.DateID
        WHERE 1 = 1
    """

    params = []

    if location_id:
        try:
            location_id = int(location_id)
        except ValueError:
            return jsonify({"error": "Invalid country"}), 400

        sql += " AND t.LocationID = ?"
        count_sql += " AND t.LocationID = ?"
        params.append(location_id)

    if start_date:
        sql += " AND d.FullDate >= ?"
        count_sql += " AND d.FullDate >= ?"
        params.append(start_date)

    if end_date:
        sql += " AND d.FullDate <= ?"
        count_sql += " AND d.FullDate <= ?"
        params.append(end_date)

    sql += """
        ORDER BY d.FullDate DESC
        OFFSET ? ROWS FETCH NEXT ? ROWS ONLY
    """

    try:

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(count_sql, params)
        total_records = cursor.fetchone()[0]

        cursor.execute(
            sql,
            params + [offset, page_size]
        )

        rows = cursor.fetchall()

        data = []

        for row in rows:

            record = {
                "country": row[0],
                "date": row[1].strftime("%Y-%m-%d") if row[1] else None
            }

            for index, column in enumerate(columns, start=2):

                value = row[index]

                if value is not None:
                    if hasattr(value, "item"):
                        value = value.item()
                    elif hasattr(value, "as_integer_ratio"):
                        pass
                    elif not isinstance(value, (int, float, str, bool)):
                        value = float(value)

                record[column] = value

            data.append(record)

        return jsonify({
            "data": data,
            "total_records": total_records,
            "page": page,
            "page_size": page_size,
            "total_pages": (total_records + page_size - 1) // page_size,
            "columns": ["country", "date"] + columns
        })

    finally:
        cursor.close()
        connection.close()
        
# ==========================================
# FEEDBACK PAGE
# ==========================================

@app.route("/feedback")
def feedback():
    return render_template("feedback.html")


# ==========================================
# SUBMIT FEEDBACK API
# ==========================================

@app.route("/api/submit-feedback", methods=["POST"])
def submit_feedback():
    data = request.get_json(silent=True) or {}

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip()
    category = str(data.get("category", "")).strip()
    message = str(data.get("message", "")).strip()
    rating_value = data.get("rating")

    allowed_categories = {
        "General Feedback",
        "Website Experience",
        "Data Accuracy",
        "Feature Suggestion",
        "Bug Report"
    }

    if not all([name, email, category, message, rating_value is not None]):
        return jsonify({
            "success": False,
            "message": "Please complete all fields."
        }), 400

    if len(name) > 100 or len(email) > 150 or len(message) > 1000:
        return jsonify({
            "success": False,
            "message": "One or more fields exceed the allowed length."
        }), 400

    # Basic email format validation; browser validation is not sufficient alone.
    import re
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return jsonify({
            "success": False,
            "message": "Please enter a valid email address."
        }), 400

    if category not in allowed_categories:
        return jsonify({
            "success": False,
            "message": "Please select a valid feedback category."
        }), 400

    try:
        rating = int(rating_value)
    except (TypeError, ValueError):
        rating = 0

    if rating not in (1, 2, 3, 4, 5):
        return jsonify({
            "success": False,
            "message": "Please select a rating from 1 to 5."
        }), 400

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(
            """
            INSERT INTO Feedback (Name, Email, Category, Rating, Message)
            VALUES (?, ?, ?, ?, ?)
            """,
            (name, email, category, rating, message)
        )
        connection.commit()

        return jsonify({
            "success": True,
            "message": "Thank you! Your feedback has been submitted successfully."
        })

    except Exception:
        if connection is not None:
            connection.rollback()
        app.logger.exception("Feedback submission failed")
        return jsonify({
            "success": False,
            "message": "Unable to save your feedback. Please try again."
        }), 500

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()

@app.route("/about")
def about():
    return render_template("about.html")

# ==========================================
# RESEARCH & DATA DOWNLOAD PORTAL
# ==========================================

@app.route("/research-request")
def research_request():
    return render_template("research_request.html")


@app.route("/api/research-request", methods=["POST"])
def submit_research_request():

    data = request.get_json(silent=True) or {}

    required_fields = [
        "full_name", "email", "research_topic",
        "dataset", "country", "start_date",
        "end_date", "purpose"
    ]

    for field in required_fields:
        if not str(data.get(field, "")).strip():
            return jsonify({
                "success": False,
                "message": f"Please provide {field.replace('_', ' ')}."
            }), 400

    try:
        from datetime import date

        start_date = date.fromisoformat(data["start_date"])
        end_date = date.fromisoformat(data["end_date"])

        if start_date > end_date:
            return jsonify({
                "success": False,
                "message": "Start date cannot be after end date."
            }), 400

        if len(data["full_name"]) > 100 or len(data["email"]) > 150:
            return jsonify({
                "success": False,
                "message": "Name or email is too long."
            }), 400

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO ResearchRequests
            (
                FullName, Email, Institution, ResearchTopic,
                Dataset, Country, StartDate, EndDate,
                Purpose, AdditionalDetails
            )
            OUTPUT INSERTED.RequestID
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data["full_name"].strip(),
            data["email"].strip(),
            data.get("institution", "").strip(),
            data["research_topic"].strip(),
            data["dataset"],
            data["country"],
            start_date,
            end_date,
            data["purpose"].strip(),
            data.get("additional_details", "").strip()
        ))

        request_id = cursor.fetchone()[0]

        connection.commit()
        cursor.close()
        connection.close()

        return jsonify({
            "success": True,
            "request_id": request_id,
            "message": "Your research request has been submitted successfully!"
        })

    except Exception as e:
        print("Research request error:", e)

        return jsonify({
            "success": False,
            "message": "Unable to submit your request. Please try again."
        }), 500


@app.route("/research-download")
def research_download():

    from datetime import date

    dataset_tables = {
        "cases": "CovidCasesDeaths",
        "vaccinations": "CovidVaccinations",
        "testing": "CovidTesting",
        "hospitalizations": "CovidHospitalizations",
        "excess_mortality": "ExcessMortality",
        "reproduction": "ReproductionRate",
        "policies": "GovernmentPolicy",
        "mobility": "GoogleMobility"
    }

    dataset = request.args.get("dataset")
    country = request.args.get("country")
    start = request.args.get("start_date")
    end = request.args.get("end_date")

    if dataset not in dataset_tables:
        return jsonify({"error": "Invalid dataset."}), 400

    try:
        start_date = date.fromisoformat(start)
        end_date = date.fromisoformat(end)

        if start_date > end_date:
            return jsonify({"error": "Invalid date range."}), 400

        table_name = dataset_tables[dataset]

        connection = get_connection()
        cursor = connection.cursor()

        sql = f"""
            SELECT d.FullDate, l.LocationName, t.*
            FROM {table_name} t
            INNER JOIN Location l
                ON t.LocationID = l.LocationID
            INNER JOIN DateDimension d
                ON t.DateID = d.DateID
            WHERE d.FullDate >= ?
              AND d.FullDate <= ?
        """

        params = [start_date, end_date]

        if country and country != "All":
            sql += " AND l.LocationName = ?"
            params.append(country)

        sql += " ORDER BY d.FullDate"

        cursor.execute(sql, params)

        columns = [column[0] for column in cursor.description]

        output = io.StringIO()
        writer = csv.writer(output)

        writer.writerow(columns)

        while True:
            rows = cursor.fetchmany(5000)

            if not rows:
                break

            writer.writerows(rows)

        cursor.close()
        connection.close()

        csv_data = output.getvalue()
        output.close()

        return Response(
            csv_data,
            mimetype="text/csv",
            headers={
                "Content-Disposition":
                    f"attachment; filename={dataset}_research_data.csv"
            }
        )

    except Exception as e:
        print("Research download error:", e)

        return jsonify({
            "error": "Unable to generate the requested dataset."
        }), 500

# ==========================================
# ADMIN RESEARCH DASHBOARD
# ==========================================

@app.route("/admin", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":
        password = request.form.get("password", "")

        if password == ADMIN_PASSWORD:
            session["admin_logged_in"] = True
            return redirect(url_for("admin_requests"))

        return render_template(
            "admin_login.html",
            error="Incorrect password. Please try again."
        )

    if session.get("admin_logged_in"):
        return redirect(url_for("admin_requests"))

    return render_template("admin_login.html")


@app.route("/admin/requests")
def admin_requests():

    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))

    search = request.args.get("search", "").strip()

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        query = """
            SELECT *
            FROM ResearchRequests
        """

        params = []

        if search:
            query += """
                WHERE FullName LIKE ?
                   OR Email LIKE ?
                   OR ResearchTopic LIKE ?
                   OR Institution LIKE ?
            """
            term = f"%{search}%"
            params = [term, term, term, term]

        query += " ORDER BY SubmittedAt DESC"

        cursor.execute(query, params)

        columns = [column[0] for column in cursor.description]
        requests_data = [
            dict(zip(columns, row))
            for row in cursor.fetchall()
        ]

        return render_template(
            "admin_requests.html",
            requests=requests_data,
            search=search
        )

    except Exception:
        app.logger.exception("Could not load research requests")
        return "Unable to load requests. Check the Flask terminal.", 500

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


@app.route("/admin/update-status/<int:request_id>", methods=["POST"])
def update_request_status(request_id):

    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))

    status = request.form.get("status")

    allowed_statuses = [
        "Pending",
        "Processing",
        "Completed"
    ]

    if status not in allowed_statuses:
        return "Invalid status", 400

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE ResearchRequests
            SET Status = ?
            WHERE RequestID = ?
        """, (status, request_id))

        connection.commit()

        return redirect(url_for("admin_requests"))

    except Exception:
        if connection:
            connection.rollback()
        app.logger.exception("Status update failed")
        return "Unable to update request status.", 500

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


@app.route("/admin/logout")
def admin_logout():

    session.pop("admin_logged_in", None)

    return redirect(url_for("admin_login"))

if __name__ == "__main__":

    print("\nCOVID INSIGHTS ROUTES:")
    print(app.url_map)

    app.run(debug=True)
