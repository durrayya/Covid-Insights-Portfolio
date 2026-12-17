import pandas as pd
import os
import sys
from pathlib import Path
from decimal import Decimal, InvalidOperation
from db_connection import get_connection

# ==========================================
# 1. DATABASE CONNECTION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

conn = get_connection()
cursor = conn.cursor()
cursor.fast_executemany = False

cursor.execute("SELECT COUNT(*) FROM Location")
if cursor.fetchone()[0] > 0 and os.getenv("COVID_IMPORT_FORCE") != "1":
    cursor.close()
    conn.close()
    sys.exit(
        "Import stopped: Location already contains records. "
        "Do not rerun the importer against an existing database."
    )

print("Connected to configured COVID Insights database!")


# ==========================================
# 2. HELPER FUNCTIONS
# ==========================================

def clean_value(value, integer=False):
    """Convert values safely for SQL Server."""

    if value is None or pd.isna(value):
        return None

    try:
        number = float(value)

        if not pd.notna(number):
            return None

        if integer:
            return int(number)

        # SQL columns use DECIMAL(18,6)
        return round(number, 6)

    except (ValueError, TypeError, OverflowError):
        return None
    
def insert_records(table, columns, records, batch_size=500):

    if not records:
        print(f"No records to insert into {table}.")
        return

    placeholders = ", ".join(["?"] * len(columns))
    column_names = ", ".join(f"[{c}]" for c in columns)

    sql = (
        f"INSERT INTO [{table}] "
        f"({column_names}) "
        f"VALUES ({placeholders})"
    )

    inserted = 0

    for index, record in enumerate(records, start=1):

        try:
            cursor.execute(sql, record)
            inserted += 1

        except Exception as error:
            conn.rollback()

            print(f"\nERROR in table: {table}")
            print(f"Record number: {index}")
            print(f"Record values: {record}")
            print(f"Error: {error}")

            raise

        if inserted % batch_size == 0:
            conn.commit()
            print(f"{table}: {inserted:,} records processed")

    conn.commit()

    print(f"{table}: {inserted:,} records inserted successfully.")
def load_csv(filename):
    path = DATA_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    return pd.read_csv(path)


def prepare_dates(data):

    data["date"] = pd.to_datetime(
        data["date"],
        errors="coerce"
    )

    data = data.dropna(
        subset=["country", "date"]
    )

    data["date"] = data["date"].dt.date

    return data

def numeric_columns(data, columns):
    for col in columns:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors="coerce")


# ==========================================
# 3. LOAD ALL THREE CSV FILES
# ==========================================

print("\nReading CSV files...")

compact = prepare_dates(load_csv("compact.csv"))
policy = prepare_dates(load_csv("government_policy.csv"))
mobility = prepare_dates(load_csv("google_mobility.csv"))

print("All CSV files loaded.")


# ==========================================
# 4. POPULATE LOCATION TABLE
# ==========================================

print("\nPopulating Location...")

location_columns = [
    "population",
    "population_density",
    "median_age",
    "life_expectancy",
    "gdp_per_capita",
    "extreme_poverty",
    "diabetes_prevalence",
    "handwashing_facilities",
    "hospital_beds_per_thousand",
    "human_development_index"
]

location_data = compact[
    ["country", "code", "continent"] + location_columns
].drop_duplicates("country").copy()

# Include countries found in the other two files.
all_countries = set(compact["country"])
all_countries.update(policy["country"])
all_countries.update(mobility["country"])

existing_countries = set(location_data["country"])

missing_countries = all_countries - existing_countries

extra_locations = pd.DataFrame({
    "country": list(missing_countries)
})

for col in ["code", "continent"] + location_columns:
    extra_locations[col] = None

location_data = pd.concat(
    [location_data, extra_locations],
    ignore_index=True
)

location_data = location_data.drop_duplicates("country")

location_sql_columns = [
    "LocationName", "ISOCode", "Continent",
    "Population", "PopulationDensity", "MedianAge",
    "LifeExpectancy", "GDPPerCapita", "ExtremePoverty",
    "DiabetesPrevalence", "HandwashingFacilities",
    "HospitalBedsPerThousand", "HumanDevelopmentIndex"
]

location_records = []

for _, row in location_data.iterrows():

    values = [
        row["country"],
        None if pd.isna(row["code"]) else str(row["code"]),
        None if pd.isna(row["continent"]) else str(row["continent"])
    ]

    values += [
        clean_value(
            row[col],
            integer=(col == "population")
        )
        for col in location_columns
    ]

    location_records.append(tuple(values))


insert_records(
    "Location",
    location_sql_columns,
    location_records
)


# ==========================================
# 5. POPULATE DATE DIMENSION
# ==========================================

print("\nPopulating DateDimension...")

all_dates = set(compact["date"])
all_dates.update(policy["date"])
all_dates.update(mobility["date"])

date_records = []

for date in sorted(all_dates):

    date_records.append((
        date,
        date.year,
        date.month,
        date.day
    ))

insert_records(
    "DateDimension",
    ["FullDate", "Year", "Month", "Day"],
    date_records
)


# ==========================================
# 6. CREATE LOCATION AND DATE LOOKUP
# ==========================================

cursor.execute("""
    SELECT LocationID, LocationName
    FROM Location
""")

location_lookup = {
    name: location_id
    for location_id, name in cursor.fetchall()
}

cursor.execute("""
    SELECT DateID, FullDate
    FROM DateDimension
""")

date_lookup = {
    date: date_id
    for date_id, date in cursor.fetchall()
}


# ==========================================
# 7. HELPER FOR FACT TABLE INSERTION
# ==========================================

def import_fact(data, table, source_columns,
                sql_columns, integer_columns=None):

    integer_columns = integer_columns or []

    numeric_columns(data, source_columns)

    records = []

    for _, row in data.iterrows():

        values = [
            row[col] for col in source_columns
        ]

        # Skip records with no actual indicator values.
        if all(pd.isna(value) for value in values):
            continue

        location_id = location_lookup[row["country"]]
        date_id = date_lookup[row["date"]]

        record = [location_id, date_id]

        for col, value in zip(source_columns, values):
            record.append(
                clean_value(
                    value,
                    integer=(col in integer_columns)
                )
            )

        records.append(tuple(record))

    insert_records(
        table,
        sql_columns,
        records
    )


# ==========================================
# 8. COVID CASES AND DEATHS
# ==========================================

print("\nImporting COVID cases and deaths...")

cases_columns = [
    "total_cases",
    "new_cases",
    "new_cases_smoothed",
    "total_cases_per_million",
    "new_cases_per_million",
    "new_cases_smoothed_per_million",
    "total_deaths",
    "new_deaths",
    "new_deaths_smoothed",
    "total_deaths_per_million",
    "new_deaths_per_million",
    "new_deaths_smoothed_per_million"
]

cases_sql_columns = [
    "LocationID", "DateID",
    "TotalCases", "NewCases", "NewCasesSmoothed",
    "TotalCasesPerMillion", "NewCasesPerMillion",
    "NewCasesSmoothedPerMillion",
    "TotalDeaths", "NewDeaths", "NewDeathsSmoothed",
    "TotalDeathsPerMillion", "NewDeathsPerMillion",
    "NewDeathsSmoothedPerMillion"
]

import_fact(
    compact,
    "CovidCasesDeaths",
    cases_columns,
    cases_sql_columns,
    [
        "total_cases", "new_cases",
        "total_deaths", "new_deaths"
    ]
)


# ==========================================
# 9. COVID VACCINATIONS
# ==========================================

print("\nImporting vaccinations...")

vaccination_columns = [
    "total_vaccinations",
    "people_vaccinated",
    "people_fully_vaccinated",
    "total_boosters",
    "new_vaccinations",
    "new_vaccinations_smoothed",
    "total_vaccinations_per_hundred",
    "people_vaccinated_per_hundred",
    "people_fully_vaccinated_per_hundred",
    "total_boosters_per_hundred",
    "new_vaccinations_smoothed_per_million",
    "new_people_vaccinated_smoothed",
    "new_people_vaccinated_smoothed_per_hundred"
]

vaccination_sql_columns = [
    "LocationID", "DateID",
    "TotalVaccinations", "PeopleVaccinated",
    "PeopleFullyVaccinated", "TotalBoosters",
    "NewVaccinations", "NewVaccinationsSmoothed",
    "TotalVaccinationsPerHundred",
    "PeopleVaccinatedPerHundred",
    "PeopleFullyVaccinatedPerHundred",
    "TotalBoostersPerHundred",
    "NewVaccinationsSmoothedPerMillion",
    "NewPeopleVaccinatedSmoothed",
    "NewPeopleVaccinatedSmoothedPerHundred"
]

import_fact(
    compact,
    "CovidVaccinations",
    vaccination_columns,
    vaccination_sql_columns,
    [
        "total_vaccinations",
        "people_vaccinated",
        "people_fully_vaccinated",
        "total_boosters",
        "new_vaccinations",
        "new_people_vaccinated_smoothed"
    ]
)


# ==========================================
# 10. COVID TESTING
# ==========================================

print("\nImporting testing data...")

testing_columns = [
    "total_tests",
    "new_tests",
    "total_tests_per_thousand",
    "new_tests_per_thousand",
    "new_tests_smoothed",
    "new_tests_smoothed_per_thousand",
    "positive_rate",
    "tests_per_case"
]

testing_sql_columns = [
    "LocationID", "DateID",
    "TotalTests", "NewTests",
    "TotalTestsPerThousand", "NewTestsPerThousand",
    "NewTestsSmoothed", "NewTestsSmoothedPerThousand",
    "PositiveRate", "TestsPerCase"
]

import_fact(
    compact,
    "CovidTesting",
    testing_columns,
    testing_sql_columns,
    ["total_tests", "new_tests"]
)


# ==========================================
# 11. COVID HOSPITALIZATIONS
# ==========================================

print("\nImporting hospitalization data...")

hospital_columns = [
    "hosp_patients",
    "hosp_patients_per_million",
    "weekly_hosp_admissions",
    "weekly_hosp_admissions_per_million",
    "icu_patients",
    "icu_patients_per_million",
    "weekly_icu_admissions",
    "weekly_icu_admissions_per_million"
]

hospital_sql_columns = [
    "LocationID", "DateID",
    "HospitalPatients",
    "HospitalPatientsPerMillion",
    "WeeklyHospitalAdmissions",
    "WeeklyHospitalAdmissionsPerMillion",
    "ICUPatients",
    "ICUPatientsPerMillion",
    "WeeklyICUAdmissions",
    "WeeklyICUAdmissionsPerMillion"
]

import_fact(
    compact,
    "CovidHospitalizations",
    hospital_columns,
    hospital_sql_columns,
    [
        "hosp_patients",
        "weekly_hosp_admissions",
        "icu_patients",
        "weekly_icu_admissions"
    ]
)


# ==========================================
# 12. EXCESS MORTALITY
# ==========================================

print("\nImporting excess mortality...")

mortality_columns = [
    "excess_mortality",
    "excess_mortality_cumulative",
    "excess_mortality_cumulative_absolute",
    "excess_mortality_cumulative_per_million"
]

mortality_sql_columns = [
    "LocationID", "DateID",
    "ExcessMortality",
    "ExcessMortalityCumulative",
    "ExcessMortalityCumulativeAbsolute",
    "ExcessMortalityCumulativePerMillion"
]

import_fact(
    compact,
    "ExcessMortality",
    mortality_columns,
    mortality_sql_columns
)


# ==========================================
# 13. REPRODUCTION RATE
# ==========================================

print("\nImporting reproduction rate...")

import_fact(
    compact,
    "ReproductionRate",
    ["reproduction_rate"],
    ["LocationID", "DateID", "ReproductionRate"]
)


# ==========================================
# 14. GOVERNMENT POLICY
# ==========================================

print("\nImporting government policy...")

policy_mapping = {
    "c1m_school_closing": "C1mSchoolClosing",
    "c2m_workplace_closing": "C2mWorkplaceClosing",
    "c3m_cancel_public_events": "C3mCancelPublicEvents",
    "c4m_restrictions_on_gatherings": "C4mRestrictionsOnGatherings",
    "c5m_close_public_transport": "C5mClosePublicTransport",
    "c6m_stay_at_home_requirements": "C6mStayAtHomeRequirements",
    "c7m_restrictions_on_internal_movement": "C7mRestrictionsOnInternalMovement",
    "c8ev_international_travel_controls": "C8evInternationalTravelControls",
    "e1_income_support": "E1IncomeSupport",
    "e2_debt_contract_relief": "E2DebtContractRelief",
    "e3_fiscal_measures": "E3FiscalMeasures",
    "e4_international_support": "E4InternationalSupport",
    "h1_public_information_campaigns": "H1PublicInformationCampaigns",
    "h2_testing_policy": "H2TestingPolicy",
    "h3_contact_tracing": "H3ContactTracing",
    "h4_emergency_investment_in_healthcare": "H4EmergencyInvestmentInHealthcare",
    "h5_investment_in_vaccines": "H5InvestmentInVaccines",
    "h6m_facial_coverings": "H6mFacialCoverings",
    "h7_vaccination_policy": "H7VaccinationPolicy",
    "v2a_vaccine_availability__summary": "V2aVaccineAvailabilitySummary",
    "v2b_vaccine_age_eligibility_availability_age_floor__general_population_summary": "V2bVaccineAgeEligibilityGeneral",
    "v2c_vaccine_age_eligibility_availability_age_floor__at_risk_summary": "V2cVaccineAgeEligibilityAtRisk",
    "stringency_index": "StringencyIndex",
    "containment_health_index": "ContainmentHealthIndex",
    "v2_vaccine_availability__summary": "V2VaccineAvailabilitySummary",
    "v2_pregnant_people": "V2PregnantPeople",
    "stringency_index_nonvax": "StringencyIndexNonVax",
    "stringency_index_vax": "StringencyIndexVax",
    "stringency_index_weighted_average": "StringencyIndexWeightedAverage"
}

policy_source_columns = list(policy_mapping.keys())

numeric_columns(policy, policy_source_columns)

policy_sql_columns = [
    "LocationID", "DateID"
] + list(policy_mapping.values())

policy_records = []

for _, row in policy.iterrows():

    values = [row[col] for col in policy_source_columns]

    if all(pd.isna(value) for value in values):
        continue

    record = [
        location_lookup[row["country"]],
        date_lookup[row["date"]]
    ]

    record.extend(
        clean_value(value)
        for value in values
    )

    policy_records.append(tuple(record))

insert_records(
    "GovernmentPolicy",
    policy_sql_columns,
    policy_records
)


# ==========================================
# 15. GOOGLE MOBILITY
# ==========================================

print("\nImporting Google Mobility...")

mobility["trend"] = pd.to_numeric(
    mobility["trend"],
    errors="coerce"
)

mobility_mapping = {
    "Retail and recreation": "RetailRecreation",
    "Grocery and pharmacy": "GroceryPharmacy",
    "Parks": "Parks",
    "Transit stations": "TransitStations",
    "Workplaces": "Workplaces",
    "Residential": "Residential"
}

mobility["place"] = mobility["place"].map(mobility_mapping)

mobility = mobility.dropna(subset=["place"])

mobility_wide = mobility.pivot(
    index=["country", "date"],
    columns="place",
    values="trend"
).reset_index()

mobility_columns = [
    "RetailRecreation",
    "GroceryPharmacy",
    "Parks",
    "TransitStations",
    "Workplaces",
    "Residential"
]

for col in mobility_columns:
    if col not in mobility_wide.columns:
        mobility_wide[col] = None

mobility_records = []

for _, row in mobility_wide.iterrows():

    values = [row[col] for col in mobility_columns]

    if all(pd.isna(value) for value in values):
        continue

    record = [
        location_lookup[row["country"]],
        date_lookup[row["date"]]
    ]

    record.extend(clean_value(value) for value in values)

    mobility_records.append(tuple(record))

insert_records(
    "GoogleMobility",
    [
        "LocationID",
        "DateID"
    ] + mobility_columns,
    mobility_records
)


# ==========================================
# 16. FINAL SUMMARY
# ==========================================

print("\n====================================")
print("COVID INSIGHTS IMPORT COMPLETED")
print("====================================")

tables = [
    "Location",
    "DateDimension",
    "CovidCasesDeaths",
    "CovidVaccinations",
    "CovidTesting",
    "CovidHospitalizations",
    "ExcessMortality",
    "ReproductionRate",
    "GovernmentPolicy",
    "GoogleMobility"
]

for table in tables:

    cursor.execute(
        f"SELECT COUNT(*) FROM [{table}]"
    )

    count = cursor.fetchone()[0]

    print(f"{table}: {count:,} rows")

cursor.close()
conn.close()

print("\nDatabase connection closed.")
print("All available CSV data has been imported!")
