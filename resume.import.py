import pandas as pd
import pyodbc
from pathlib import Path

# DATABASE CONNECTION
connection_string = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=localhost\\DBSQL88;"
    "DATABASE=CovidInsights;"
    "Trusted_Connection=yes;"
    "Encrypt=yes;"
    "TrustServerCertificate=yes;"
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

conn = pyodbc.connect(connection_string)
cursor = conn.cursor()

print("Connected to CovidInsights!")


def clean_value(value, column=None):

    if value is None or pd.isna(value):
        return None

    # These two columns contain age-group text
    text_columns = [
        "v2b_vaccine_age_eligibility_availability_age_floor__general_population_summary",
        "v2c_vaccine_age_eligibility_availability_age_floor__at_risk_summary"
    ]

    if column in text_columns:
        return str(value)

    return float(value)


# LOAD CSV FILES
policy = pd.read_csv(DATA_DIR / "government_policy.csv")
mobility = pd.read_csv(DATA_DIR / "google_mobility.csv")

for df in [policy, mobility]:
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df.dropna(subset=["country", "date"], inplace=True)
    df["date"] = df["date"].dt.date


# CREATE LOOKUPS
cursor.execute("SELECT LocationID, LocationName FROM Location")

location_lookup = {
    name: location_id
    for location_id, name in cursor.fetchall()
}

cursor.execute("SELECT DateID, FullDate FROM DateDimension")

date_lookup = {
    date: date_id
    for date_id, date in cursor.fetchall()
}


# GOVERNMENT POLICY MAPPING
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

source_columns = list(policy_mapping.keys())
# Find policy columns containing text values
for col in source_columns:
    if col in policy.columns:
        converted = pd.to_numeric(policy[col], errors="coerce")
        invalid = policy[col].notna() & converted.isna()

        if invalid.any():
            print("\nText values found in:", col)
            print(policy.loc[invalid, col].unique()[:10])
sql_columns = ["LocationID", "DateID"] + list(policy_mapping.values())

# Get already imported country/date combinations
cursor.execute("""
    SELECT LocationID, DateID
    FROM GovernmentPolicy
""")

existing = {
    (row[0], row[1])
    for row in cursor.fetchall()
}
policy_records = []

for _, row in policy.iterrows():

    values = [row[col] for col in source_columns]

    if all(pd.isna(v) for v in values):
        continue

    location_id = location_lookup.get(row["country"])
    date_id = date_lookup.get(row["date"])

    if location_id is None or date_id is None:
        continue

    if (location_id, date_id) in existing:
        continue

    record = [location_id, date_id]
record.extend(
    clean_value(v, col)
    for col, v in zip(source_columns, values)
)

record = [location_id, date_id]

record.extend(
    clean_value(v, col)
    for col, v in zip(source_columns, values)
)

policy_records.append(tuple(record))

# INSERT REMAINING POLICY DATA
placeholders = ", ".join(["?"] * len(sql_columns))
columns_sql = ", ".join(f"[{c}]" for c in sql_columns)

sql = f"""
    INSERT INTO GovernmentPolicy ({columns_sql})
    VALUES ({placeholders})
"""

print(f"Remaining policy records: {len(policy_records):,}")

for i, record in enumerate(policy_records, start=1):

    try:
        cursor.execute(sql, record)

    except Exception as error:
        conn.rollback()
        print("Policy import failed at record:", i)
        print("Values:", record)
        raise error

    if i % 500 == 0:
        conn.commit()
        print(f"Policy records processed: {i:,}")

conn.commit()

print("Government policy import completed!")


# GOOGLE MOBILITY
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

mobility_columns = list(mobility_mapping.values())

for col in mobility_columns:
    if col not in mobility_wide.columns:
        mobility_wide[col] = None

cursor.execute("""
    SELECT LocationID, DateID
    FROM GoogleMobility
""")

existing_mobility = {
    (row[0], row[1])
    for row in cursor.fetchall()
}
mobility_records = []

for _, row in mobility_wide.iterrows():

    values = [row[col] for col in mobility_columns]

    if all(pd.isna(v) for v in values):
        continue

    location_id = location_lookup.get(row["country"])
    date_id = date_lookup.get(row["date"])

    if location_id is None or date_id is None:
        continue

    if (location_id, date_id) in existing_mobility:
        continue

    record = [location_id, date_id]
    record.extend(clean_value(v) for v in values)

    mobility_records.append(tuple(record))


mobility_sql_columns = [
    "LocationID", "DateID"
] + mobility_columns

placeholders = ", ".join(["?"] * len(mobility_sql_columns))
columns_sql = ", ".join(f"[{c}]" for c in mobility_sql_columns)

sql = f"""
    INSERT INTO GoogleMobility ({columns_sql})
    VALUES ({placeholders})
"""

print(f"Mobility records to insert: {len(mobility_records):,}")

for i, record in enumerate(mobility_records, start=1):

    try:
        cursor.execute(sql, record)

    except Exception as error:
        conn.rollback()
        print("Mobility import failed at record:", i)
        print("Values:", record)
        raise error

    if i % 500 == 0:
        conn.commit()
        print(f"Mobility records processed: {i:,}")

conn.commit()

print("Google Mobility import completed!")


# FINAL COUNTS
print("\n========== FINAL DATABASE SUMMARY ==========")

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
    cursor.execute(f"SELECT COUNT(*) FROM [{table}]")
    print(f"{table}: {cursor.fetchone()[0]:,}")

cursor.close()
conn.close()

print("\nAll remaining imports completed!")

