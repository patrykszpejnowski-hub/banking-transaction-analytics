import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_data():
    tables = {}

    table_names = [
        "voivodeships",
        "cities",
        "customers",
        "accounts",
        "payment_methods",
        "sellers",
        "transactions"
    ]

    for table in table_names:

        dtype = {}

        if table in ["accounts", "transactions"]:
            dtype["account_number"] = str

        tables[table] = pd.read_csv(
            DATA_DIR / f"{table}.csv",
            dtype=dtype
        )

    return tables

def validate_row_counts(tables):

    expected_counts = {
        "voivodeships": 16,
        "cities": 50,
        "customers": 1000,
        "accounts": 1500,
        "payment_methods": 4,
        "sellers": 100,
        "transactions": 100000
    }

    for table, expected in expected_counts.items():

        actual = len(tables[table])

        assert actual == expected, (
            f"{table}: expected {expected}, got {actual}"
        )

        print(f"PASS: {table} - {actual} records")

def validate_primary_keys(tables):

    primary_keys = {
        "voivodeships": "voivodeship_id",
        "cities": "city_id",
        "customers": "customer_id",
        "accounts": "account_number",
        "payment_methods": "payment_method_id",
        "sellers": "seller_id",
        "transactions": "transaction_id"
    }

    for table, key in primary_keys.items():

        assert tables[table][key].is_unique, (
            f"Duplicate primary key in {table}"
        )

        assert tables[table][key].notna().all(), (
            f"Missing primary key in {table}"
        )

        print(f"PASS: Primary key - {table}")

def validate_foreign_keys(tables):

    relationships = [
        ("cities", "voivodeship_id",
         "voivodeships", "voivodeship_id"),

        ("customers", "city_id",
         "cities", "city_id"),

        ("accounts", "customer_id",
         "customers", "customer_id"),

        ("transactions", "account_number",
         "accounts", "account_number"),

        ("transactions", "payment_method_id",
         "payment_methods", "payment_method_id"),

        ("transactions", "seller_id",
         "sellers", "seller_id"),

        ("transactions", "city_id",
         "cities", "city_id")
    ]

    for child, fk, parent, pk in relationships:

        values = tables[child][fk]

        if (child, fk) in [
            ("transactions", "seller_id"),
            ("transactions", "city_id")
        ]:
            values = values.dropna()
        else:
            assert values.notna().all(), (
                f"Missing foreign key: {child}.{fk}"
            )

        assert values.isin(tables[parent][pk]).all(), (
            f"Invalid foreign key: {child}.{fk}"
        )

        print(f"PASS: {child}.{fk} -> {parent}.{pk}")

def validate_business_rules(tables):

    customers = tables["customers"]
    accounts = tables["accounts"]
    transactions = tables["transactions"]

    assert transactions["amount"].gt(0).all()

    assert accounts["account_number"].str.fullmatch(
        r"[0-9]{26}"
    ).all()

    assert transactions["status"].isin(
        ["Completed", "Pending", "Failed"]
    ).all()

    assert transactions["direction"].isin(
        ["Incoming", "Outgoing"]
    ).all()

    assert accounts["type"].isin(
        ["Personal", "Savings", "Business"]
    ).all()

    assert accounts["account_status"].isin(
        ["Active", "Closed", "Blocked"]
    ).all()

    # Customer registration dates
    assert (
        pd.to_datetime(customers["registration_date"])
        >= pd.to_datetime(customers["birth_date"])
    ).all()

    # Account opening dates
    account_dates = accounts.merge(
        customers[["customer_id", "registration_date"]],
        on="customer_id"
    )

    assert (
        pd.to_datetime(account_dates["opening_date"])
        >= pd.to_datetime(account_dates["registration_date"])
    ).all()

    # Transaction dates
    transaction_dates = transactions.merge(
        accounts[["account_number", "opening_date"]],
        on="account_number"
    )

    assert (
        pd.to_datetime(transaction_dates["date"])
        >= pd.to_datetime(transaction_dates["opening_date"])
    ).all()

    # Every customer has at least one account
    assert customers["customer_id"].isin(
        accounts["customer_id"]
    ).all()

    print("PASS: All tested business rules")

def main():

    tables = load_data()

    validate_row_counts(tables)
    validate_primary_keys(tables)
    validate_foreign_keys(tables)
    validate_business_rules(tables)

    print("\nAll validation tests passed successfully!")


if __name__ == "__main__":
    main()