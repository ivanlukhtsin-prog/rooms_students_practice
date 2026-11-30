# Rooms & Students Practice

A command-line application that loads rooms and students from JSON files into MS SQL
Server, runs four analytical queries entirely at the database level, and exports the
results to JSON or XML.

## Task

The application implements the following requirements:

- a relational schema with a many-to-one relationship between students and rooms;
- loading of the two input JSON files into the database;
- four analytical queries:
  1. list of rooms and the number of students in each of them;
  2. five rooms with the smallest average age of students;
  3. five rooms with the largest difference in the age of students;
  4. list of rooms where students of different sexes live;
- an index optimization proposal implemented as a separate SQL script;
- report export to JSON or XML;
- a command-line interface with parameters for both input files and the output format;
- OOP and SOLID design without an ORM (raw SQL through `pyodbc`).

## Tech stack

- Python 3.10+
- MS SQL Server
- T-SQL
- `pyodbc`
- `python-dotenv`

## Project structure

```text
rooms_students_practice/
├── config/
│   ├── __init__.py
│   └── settings.py              # Environment-based database configuration
├── data/
│   ├── rooms.json               # Input rooms data
│   └── students.json            # Input students data
├── output/
│   ├── report.json              # Generated JSON report
│   └── report.xml               # Generated XML report
├── sql/
│   ├── schema.sql               # Table definitions
│   ├── indexes.sql              # Index optimization script
│   └── queries/
│       ├── rooms_with_student_count.sql
│       ├── smallest_avg_age_rooms.sql
│       ├── largest_age_diff_rooms.sql
│       └── mixed_sex_rooms.sql
├── src/
│   ├── __init__.py
│   └── rooms_practice/
│       ├── __init__.py
│       ├── main.py              # CLI entry point and application flow
│       ├── database.py          # Connection management and context manager
│       ├── loaders.py           # JSON input loading
│       ├── repository.py        # Schema management and analytical queries
│       └── exporters.py         # JSON/XML report export
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Prerequisites

- Python 3.10 or newer.
- MS SQL Server instance (the default configuration targets
  `localhost\SQLEXPRESS01`).
- ODBC Driver 18 for SQL Server installed on the machine.
- An existing database (the default name is `students_db`). The application creates
  and drops the tables inside this database, but it does not create the database
  itself.

To create the database once:

```sql
CREATE DATABASE students_db;
```

## Setup

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
Copy-Item .env.example .env
```

Update `.env` with the connection settings for your environment.

## Configuration

Database settings are read from environment variables (or from `.env`):

| Variable | Description | Default |
| --- | --- | --- |
| `DB_SERVER` | MS SQL Server instance | required |
| `DB_DATABASE` | Target database name | required |
| `DB_DRIVER` | ODBC driver name | `ODBC Driver 18 for SQL Server` |
| `DB_TRUSTED_CONNECTION` | Use Windows authentication (`yes`/`no`) | `yes` |
| `DB_TRUST_SERVER_CERTIFICATE` | Trust the server certificate (`yes`/`no`) | `yes` |
| `DB_USER` | SQL Server login (when trusted connection is disabled) | empty |
| `DB_PASSWORD` | SQL Server password (when trusted connection is disabled) | empty |

When `DB_TRUSTED_CONNECTION=no`, both `DB_USER` and `DB_PASSWORD` are required.

## Usage

Run the application from the project root so that the `config` and `src` packages
are importable:

```powershell
python -m src.rooms_practice.main --rooms data/rooms.json --students data/students.json --format json
```

```powershell
python -m src.rooms_practice.main --rooms data/rooms.json --students data/students.json --format xml
```

Arguments:

| Argument | Required | Description |
| --- | --- | --- |
| `--rooms` | yes | Path to the rooms JSON file |
| `--students` | yes | Path to the students JSON file |
| `--format` | yes | Output format: `json` or `xml` |

The report is written to `output/report.json` or `output/report.xml` depending on the
selected format.

## Input data

`data/rooms.json` is an array of rooms:

```json
{
    "id": 0,
    "name": "Room #0"
}
```

`data/students.json` is an array of students:

```json
{
    "id": 0,
    "name": "Peggy Ryan",
    "birthday": "2011-08-22T00:00:00.000000",
    "room": 473,
    "sex": "M"
}
```

## Database schema

The schema is defined in `sql/schema.sql`:

| Table | Column | Type | Constraints |
| --- | --- | --- | --- |
| `rooms` | `id` | `INT` | Primary key |
| `rooms` | `name` | `NVARCHAR(100)` | Not null |
| `students` | `id` | `INT` | Primary key |
| `students` | `name` | `NVARCHAR(100)` | Not null |
| `students` | `birthday` | `DATETIME2` | Not null |
| `students` | `room` | `INT` | Not null, foreign key to `rooms.id` |
| `students` | `sex` | `CHAR(1)` | Not null, `M` or `F` |

Relationship: one room has many students.

## Analytical queries

All calculations are performed by MS SQL Server. The report contains the following
sections:

| Report section | SQL file | Description |
| --- | --- | --- |
| `rooms_with_student_count` | `sql/queries/rooms_with_student_count.sql` | Every room and its number of students; a `LEFT JOIN` keeps empty rooms with a count of 0. |
| `top_smallest_avg_age_rooms` | `sql/queries/smallest_avg_age_rooms.sql` | Five rooms with the smallest average student age, calculated from `DATEDIFF` in days divided by 365.25. |
| `top_largest_age_diff_rooms` | `sql/queries/largest_age_diff_rooms.sql` | Five rooms with the largest difference between the oldest and the youngest student. |
| `mixed_sex_rooms` | `sql/queries/mixed_sex_rooms.sql` | Rooms where both male and female students live, detected with `COUNT(DISTINCT sex) > 1`. |

Example output structure:

```json
{
    "rooms_with_student_count": [],
    "top_smallest_avg_age_rooms": [],
    "top_largest_age_diff_rooms": [],
    "mixed_sex_rooms": []
}
```

## Index optimization

The index script is located in `sql/indexes.sql`:

```sql
CREATE INDEX IX_students_room_birthday ON dbo.students (room, birthday);
CREATE INDEX IX_students_room_sex ON dbo.students (room, sex);
```

The indexes are composite because every query joins `students` to `rooms` on
`students.room` and aggregates rows per room. `room` is the leading column in both
indexes, which allows SQL Server to access only the students of the current room.

- `(room, birthday)` covers the age calculations (`MIN`, `MAX`, `AVG` of `birthday`
  per room). The clustering key (`id`) is stored in the leaf level of the index, so
  the aggregate is evaluated without extra key lookups.
- `(room, sex)` covers `COUNT(DISTINCT sex)` per room used by the mixed-sex query.
- Separate single-column indexes on `birthday` and `sex` are not used by the
  optimizer for these queries: a `birthday` index does not order rows by room, and
  `sex` has only two distinct values (low selectivity), so the optimizer falls back
  to a clustered index scan when grouping by `rooms.id`.
- A standalone `room` index is redundant because `room` is the leading column of
  both composite indexes.

## Design notes

- `main.py` coordinates the application flow and depends on abstractions for
  loading, persistence, and export.
- `BaseLoader`, `BaseExporter`, `BaseDatabase`, `BaseStorage`, and `BaseAnalytics`
  define interfaces for the corresponding implementations.
- Database connection settings are loaded from environment variables in
  `config/settings.py`; credentials are not hardcoded in the application code.
- `MSSQLDatabase` implements `__enter__` and `__exit__`, so the connection is closed
  automatically when the `with` block exits.
- Inserts use parameterized queries.
- SQL schema, indexes, and analytical queries are stored as separate files under
  `sql/`.

## Docker 
docker build -t ivanlukhtsin/rooms-students:v1 .
docker run -it --rm --env-file .env -e DB_SERVER=host.docker.internal -v "${PWD}/output:/app/output" ivanlukhtsin/rooms-students:v1

## Author

ivanlukhtsin-prog
