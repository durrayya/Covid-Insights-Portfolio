"""SQL Server connection factory. Configure values in .env; see .env.example."""
import os
import pyodbc
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    driver = os.getenv("SQL_DRIVER", "ODBC Driver 18 for SQL Server")
    server = os.getenv("SQL_SERVER", r"localhost\DBSQL88")
    database = os.getenv("SQL_DATABASE", "CovidInsights")
    connection_string = (
        f"DRIVER={{{driver}}};SERVER={server};DATABASE={database};"
        f"Trusted_Connection={os.getenv('SQL_TRUSTED_CONNECTION', 'yes')};"
        f"Encrypt={os.getenv('SQL_ENCRYPT', 'yes')};"
        f"TrustServerCertificate={os.getenv('SQL_TRUST_SERVER_CERTIFICATE', 'yes')};"
    )
    return pyodbc.connect(connection_string, timeout=10)
