import os
from dotenv import load_dotenv
import psycopg
from pathlib import Path
from getpass import getpass

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
load_dotenv(BASE_DIR / ".env")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "dbname": os.getenv("DB_NAME", "banking_analytics"),
    "user": os.getenv("DB_USER", "postgres")
}

TABLES = [
    "voivodeships",
    "cities",
    "customers",
    "accounts",
    "payment_methods",
    "sellers",
    "transactions"
]
def import_table(cursor, table_name):

    file_path = DATA_DIR / f"{table_name}.csv"

    with open(file_path, "r", encoding="utf-8") as file:

        with cursor.copy(
            f"COPY {table_name} FROM STDIN "
            "WITH (FORMAT CSV, HEADER TRUE)"
        ) as copy:

            while chunk := file.read(65536):
                copy.write(chunk)

    print(f"Imported: {table_name}")

def reset_sequences(cursor):

    identity_columns = {
        "voivodeships": "voivodeship_id",
        "cities": "city_id",
        "customers": "customer_id",
        "payment_methods": "payment_method_id",
        "sellers": "seller_id",
        "transactions": "transaction_id"
    }

    for table, column in identity_columns.items():

        cursor.execute(f"""
            SELECT setval(
                pg_get_serial_sequence('{table}', '{column}'),
                (SELECT MAX({column}) FROM {table})
            )
        """)

        print(f"Sequence updated: {table}")

def verify_import(cursor):

    print("\nDatabase row counts:")

    for table in TABLES:

        cursor.execute(
            f"SELECT COUNT(*) FROM {table}"
        )

        count = cursor.fetchone()[0]

        print(f"{table}: {count} records")

def main():

    password = getpass("PostgreSQL password: ")

    with psycopg.connect(
        **DB_CONFIG,
        password=password
    ) as connection:

        with connection.cursor() as cursor:

            print("Connected to PostgreSQL!\n")

            for table in TABLES:

                cursor.execute(
                    f"SELECT COUNT(*) FROM {table}"
                )

                if cursor.fetchone()[0] != 0:
                    raise ValueError(
                        f"Table {table} is not empty!"
                    )

            for table in TABLES:
                import_table(cursor, table)

            reset_sequences(cursor)
            verify_import(cursor)

        connection.commit()

    print("\nData import completed successfully!")


if __name__ == "__main__":
    main()