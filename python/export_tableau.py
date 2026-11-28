import os
from dotenv import load_dotenv
from pathlib import Path
from getpass import getpass

import pandas as pd
import numpy as np

from sqlalchemy import create_engine, URL


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")
TABLEAU_DIR = BASE_DIR / "tableau"

TABLEAU_DIR.mkdir(parents=True, exist_ok=True)


def load_data():
    password = getpass("Enter PostgreSQL password: ")

    url = URL.create(
        drivername="postgresql+psycopg",
        username=os.getenv("DB_USER", "postgres"),
        password=password,
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "banking_analytics")
    )

    engine = create_engine(url)

    query = """
        SELECT
            transaction_id,
            transaction_date,
            amount,
            transaction_status,
            direction,
            customer_id,
            account_type,
            account_status,
            gender,
            customer_age,
            home_city,
            home_voivodeship,
            payment_method,
            seller_name,
            merchant_category,
            transaction_city,
            transaction_voivodeship
        FROM transaction_details
        ORDER BY transaction_id
    """

    try:
        df = pd.read_sql(query, engine)
    finally:
        engine.dispose()

    return df


def prepare_data(df):
    df = df.copy()

    df["transaction_date"] = pd.to_datetime(
        df["transaction_date"]
    )

    df["year"] = df["transaction_date"].dt.year
    df["month"] = df["transaction_date"].dt.month
    df["quarter"] = df["transaction_date"].dt.quarter
    df["hour"] = df["transaction_date"].dt.hour

    df["day_of_week"] = (
        df["transaction_date"].dt.day_name()
    )

    df["day_of_week_number"] = (
        df["transaction_date"].dt.day_of_week + 1
    )

    df["age_group"] = pd.cut(
        df["customer_age"],
        bins=[18, 30, 45, 60, np.inf],
        labels=["18-29", "30-44", "45-59", "60+"],
        right=False
    )

    df["country"] = "Poland"

    return df


def add_transaction_metrics(df):
    df = df.copy()

    completed = df["transaction_status"] == "Completed"

    df["is_completed"] = completed.astype(int)

    df["is_failed"] = (
        df["transaction_status"] == "Failed"
    ).astype(int)

    df["is_pending"] = (
        df["transaction_status"] == "Pending"
    ).astype(int)

    df["completed_amount"] = np.where(
        completed,
        df["amount"],
        0
    )

    df["incoming_amount"] = np.where(
        completed & (df["direction"] == "Incoming"),
        df["amount"],
        0
    )

    df["outgoing_amount"] = np.where(
        completed & (df["direction"] == "Outgoing"),
        df["amount"],
        0
    )

    df["net_cash_flow"] = (
        df["incoming_amount"] -
        df["outgoing_amount"]
    )

    return df


def add_anomaly_flags(df):
    df = df.copy()

    completed = df[
        df["transaction_status"] == "Completed"
    ].copy()

    groups = completed.groupby(
        ["payment_method", "direction"]
    )["amount"]

    q1 = groups.transform(
        lambda x: x.quantile(0.25)
    )

    q3 = groups.transform(
        lambda x: x.quantile(0.75)
    )

    iqr = q3 - q1

    completed["anomaly_upper_bound"] = (
        q3 + 1.5 * iqr
    )

    completed["is_anomaly"] = (
        completed["amount"] >
        completed["anomaly_upper_bound"]
    ).astype(int)

    df = df.merge(
        completed[
            [
                "transaction_id",
                "anomaly_upper_bound",
                "is_anomaly"
            ]
        ],
        on="transaction_id",
        how="left",
        validate="one_to_one"
    )

    df["is_anomaly"] = (
        df["is_anomaly"].fillna(0).astype(int)
    )

    return df


def export_data(df):
    output_path = (
        TABLEAU_DIR / "tableau_transactions.csv"
    )

    df.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig"
    )

    print("\n--- TABLEAU DATA EXPORT ---")
    print(f"Rows: {len(df):,}")
    print(f"Columns: {len(df.columns)}")
    print(f"Completed: {df['is_completed'].sum():,}")
    print(f"Failed: {df['is_failed'].sum():,}")
    print(f"Pending: {df['is_pending'].sum():,}")
    print(f"Anomalies: {df['is_anomaly'].sum():,}")

    print(
        f"Completed volume: "
        f"{df['completed_amount'].sum():,.2f} PLN"
    )

    print(f"\nFile saved: {output_path}")


def main():
    df = load_data()
    df = prepare_data(df)
    df = add_transaction_metrics(df)
    df = add_anomaly_flags(df)

    export_data(df)


if __name__ == "__main__":
    main()