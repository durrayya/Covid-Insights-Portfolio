# Database setup

1. In SQL Server Management Studio, create a database (the default application name is `CovidInsights`).
2. Execute `schema.sql` against that database. It creates the dimensions, fact tables, `Feedback`, and `ResearchRequests` used by Flask.
3. Configure the matching server and database variables in `.env`.
4. Install packages and run `python test_connection.py`.
5. Run `python import_data.py` **once** to import the CSV files under `data/`. It stops safely if records already exist, preventing duplicate data.

The app expects Windows integrated authentication by default. For another SQL Server arrangement, adapt the connection settings in `db_connection.py` without committing credentials.
