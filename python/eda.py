import os
from dotenv import load_dotenv
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, URL
from getpass import getpass

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")
CHARTS_DIR = BASE_DIR / "outputs" / "charts"
REPORTS_DIR = BASE_DIR / "outputs" / "reports"

CHARTS_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid", palette="deep")

plt.rcParams["figure.figsize"] = (12, 6)
plt.rcParams["figure.dpi"] = 120
plt.rcParams["axes.titlesize"] = 16
plt.rcParams["axes.labelsize"] = 12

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

    try:
        df = pd.read_sql(
            "SELECT * FROM transaction_details",
            engine
        )
        return df
    finally:
        engine.dispose()

def explore_data(df):
    print("\n--- DATASET OVERVIEW ---")
    print(f"Number of rows: {df.shape[0]}")
    print(f"Number of columns: {df.shape[1]}")

    print("\n--- DATA TYPES ---")
    print(df.dtypes)

    print("\n--- MISSING VALUES ---")
    missing = pd.DataFrame({
        "missing_count": df.isna().sum(),
        "missing_percentage": (
            df.isna().mean() * 100
        ).round(2)
    })

    print(missing)

    print("\n--- DUPLICATE RECORDS ---")
    print(df.duplicated().sum())

    print("\n--- DUPLICATE TRANSACTION IDs ---")
    print(df["transaction_id"].duplicated().sum())

    print("\n--- DESCRIPTIVE STATISTICS ---")
    print(df["amount"].describe())

    print("\n--- TRANSACTION STATUSES ---")
    print(df["transaction_status"].value_counts())

    print("\n--- DATE RANGE ---")
    print(f"Start: {df['transaction_date'].min()}")
    print(f"End: {df['transaction_date'].max()}")
def prepare_data(df):
    df = df.copy()

    # Convert date columns
    date_columns = [
        "transaction_date",
        "opening_date",
        "birth_date",
        "registration_date"
    ]

    for column in date_columns:
        df[column] = pd.to_datetime(df[column])

    # Convert nullable seller ID
    df["seller_id"] = df["seller_id"].astype("Int64")

    # Create time-related features
    df["year"] = df["transaction_date"].dt.year
    df["month"] = df["transaction_date"].dt.month
    df["day"] = df["transaction_date"].dt.day
    df["hour"] = df["transaction_date"].dt.hour
    df["day_of_week"] = df["transaction_date"].dt.day_name()
    df["quarter"] = df["transaction_date"].dt.quarter

    df["year_month"] = (
        df["transaction_date"].dt.to_period("M")
    )

    df["is_weekend"] = (
            df["transaction_date"].dt.day_of_week >= 5
    )

    # Create customer age groups
    df["age_group"] = pd.cut(
        df["customer_age"],
        bins=[18, 30, 45, 60, np.inf],
        labels=["18-29", "30-44", "45-59", "60+"],
        right=False
    )

    # Create signed transaction amounts
    df["signed_amount"] = np.where(
        df["direction"] == "Incoming",
        df["amount"],
        -df["amount"]
    )

    print("\n--- DATA PREPARATION COMPLETED ---")
    print(f"Rows: {df.shape[0]}")
    print(f"Columns: {df.shape[1]}")

    return df
def save_chart(filename):
    plt.tight_layout()

    plt.savefig(
        CHARTS_DIR / filename,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print(f"Chart saved: {filename}")

def plot_basic_analysis(df):

    completed = df[
        df["transaction_status"] == "Completed"
    ].copy()

    # 1. Transaction amount distribution
    plt.figure()

    sns.histplot(
        data=completed,
        x="amount",
        bins=50
    )

    plt.title("Transaction Amount Distribution")
    plt.xlabel("Transaction Amount (PLN)")
    plt.ylabel("Number of Transactions")

    save_chart("01_amount_distribution.png")

    # 2. Logarithmic amount distribution
    plt.figure()

    sns.histplot(
        np.log10(completed["amount"]),
        bins=50,
        kde=True
    )

    plt.title("Logarithmic Transaction Amount Distribution")
    plt.xlabel("Log10 of Transaction Amount (PLN)")
    plt.ylabel("Number of Transactions")

    save_chart("02_log_amount_distribution.png")

    # 3. Transaction statuses
    plt.figure()

    status_counts = df[
        "transaction_status"
    ].value_counts()

    ax = sns.barplot(
        x=status_counts.index,
        y=status_counts.values
    )

    ax.bar_label(ax.containers[0], fmt="%d")

    plt.title("Transactions by Status")
    plt.xlabel("Transaction Status")
    plt.ylabel("Number of Transactions")

    save_chart("03_transaction_statuses.png")

    # 4. Payment method popularity
    plt.figure()

    payment_counts = completed[
        "payment_method"
    ].value_counts()

    ax = sns.barplot(
        x=payment_counts.index,
        y=payment_counts.values
    )

    ax.bar_label(ax.containers[0], fmt="%d")

    plt.title("Payment Method Popularity")
    plt.xlabel("Payment Method")
    plt.ylabel("Number of Transactions")

    save_chart("04_payment_method_popularity.png")

    # 5. Average amount by payment method
    plt.figure()

    avg_amount = (
        completed.groupby("payment_method")["amount"]
        .mean()
        .sort_values(ascending=False)
    )

    ax = sns.barplot(
        x=avg_amount.index,
        y=avg_amount.values
    )

    ax.bar_label(ax.containers[0], fmt="%.2f")

    plt.title("Average Transaction Amount by Payment Method")
    plt.xlabel("Payment Method")
    plt.ylabel("Average Amount (PLN)")

    save_chart("05_average_amount_by_payment.png")

def plot_time_analysis(df):

    completed = df[
        df["transaction_status"] == "Completed"
    ].copy()

    # Monthly aggregation
    monthly = (
        completed.groupby("year_month")
        .agg(
            transaction_count=("transaction_id", "count"),
            total_amount=("amount", "sum"),
            avg_amount=("amount", "mean")
        )
        .reset_index()
    )

    monthly["year_month"] = (
        monthly["year_month"].dt.to_timestamp()
    )

    monthly["moving_avg_3m"] = (
        monthly["total_amount"]
        .rolling(window=3, min_periods=1)
        .mean()
    )

    # 6. Monthly transaction count
    plt.figure()

    sns.lineplot(
        data=monthly,
        x="year_month",
        y="transaction_count",
        marker="o"
    )

    plt.title("Monthly Transaction Count")
    plt.xlabel("Month")
    plt.ylabel("Number of Transactions")
    plt.xticks(rotation=45)

    save_chart("06_monthly_transaction_count.png")

    # 7. Monthly amount and moving average
    plt.figure()

    plt.plot(
        monthly["year_month"],
        monthly["total_amount"],
        marker="o",
        label="Monthly Amount"
    )

    plt.plot(
        monthly["year_month"],
        monthly["moving_avg_3m"],
        linestyle="--",
        label="3-Month Moving Average"
    )

    plt.title("Monthly Transaction Amount")
    plt.xlabel("Month")
    plt.ylabel("Total Amount (PLN)")
    plt.xticks(rotation=45)
    plt.legend()

    save_chart("07_monthly_transaction_amount.png")

    # 8. Monthly cash flow
    cash_flow = (
        completed.groupby(["year_month", "direction"])
        ["amount"]
        .sum()
        .unstack(fill_value=0)
    )

    cash_flow.index = cash_flow.index.to_timestamp()

    plt.figure()

    plt.plot(
        cash_flow.index,
        cash_flow["Incoming"],
        label="Incoming"
    )

    plt.plot(
        cash_flow.index,
        cash_flow["Outgoing"],
        label="Outgoing"
    )

    plt.title("Monthly Incoming and Outgoing Transactions")
    plt.xlabel("Month")
    plt.ylabel("Total Amount (PLN)")
    plt.xticks(rotation=45)
    plt.legend()

    save_chart("08_monthly_cash_flow.png")

    # 9. Monthly seasonality
    # Use complete calendar years only
    full_years = completed[
        completed["year"].isin([2024, 2025])
    ]

    seasonality = (
        full_years.groupby(["year", "month"])["amount"]
        .mean()
        .groupby("month")
        .mean()
    )

    plt.figure()

    sns.barplot(
        x=seasonality.index,
        y=seasonality.values
    )

    plt.title("Monthly Seasonality - Average Transaction Amount")
    plt.xlabel("Month")
    plt.ylabel("Average Amount (PLN)")

    save_chart("09_monthly_seasonality.png")

    # 10. Transactions by day of week
    days = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday"
    ]

    day_counts = (
        completed["day_of_week"]
        .value_counts()
        .reindex(days, fill_value=0)
    )

    plt.figure()

    sns.barplot(
        x=day_counts.index,
        y=day_counts.values
    )

    plt.title("Transactions by Day of Week")
    plt.xlabel("Day of Week")
    plt.ylabel("Number of Transactions")

    save_chart("10_transactions_by_weekday.png")

    # 11. Transaction activity heatmap
    activity = pd.crosstab(
        completed["day_of_week"],
        completed["hour"]
    )

    activity = activity.reindex(
        index=days,
        columns=range(24),
        fill_value=0
    )

    plt.figure(figsize=(16, 7))

    sns.heatmap(
        activity,
        cmap="Blues",
        annot=True,
        fmt="d",
        linewidths=0.3
    )

    plt.title("Transaction Activity by Day and Hour")
    plt.xlabel("Hour of Day")
    plt.ylabel("Day of Week")

    save_chart("11_transaction_activity_heatmap.png")

    # Export monthly statistics
    monthly.to_csv(
        REPORTS_DIR / "monthly_statistics.csv",
        index=False
    )

    print("Report saved: monthly_statistics.csv")

def plot_customer_analysis(df):

    completed = df[
        df["transaction_status"] == "Completed"
    ].copy()

    spending = completed[
        (completed["direction"] == "Outgoing") &
        (completed["seller_id"].notna())
    ].copy()

    # 12. Customer age distribution
    customers = (
        df.sort_values("transaction_date")
        .drop_duplicates(subset="customer_id", keep="last")
        .copy()
    )

    reference_date = pd.Timestamp("2026-11-27")
    birth = customers["birth_date"]

    customers["age_at_reference_date"] = (
        reference_date.year - birth.dt.year
        - (
            (birth.dt.month > reference_date.month) |
            (
                (birth.dt.month == reference_date.month) &
                (birth.dt.day > reference_date.day)
            )
        ).astype(int)
    )

    plt.figure()

    sns.histplot(
        data=customers,
        x="age_at_reference_date",
        bins=20
    )

    plt.title("Age Distribution of Observed Customers")
    plt.xlabel("Customer Age")
    plt.ylabel("Number of Customers")

    save_chart("12_customer_age_distribution.png")

    # 13. Payment preferences by age group
    payment_preferences = pd.crosstab(
        completed["age_group"],
        completed["payment_method"],
        normalize="index"
    ) * 100

    payment_preferences.plot(
        kind="bar",
        stacked=True,
        figsize=(12, 6)
    )

    plt.title("Payment Preferences by Age Group")
    plt.xlabel("Age Group")
    plt.ylabel("Transaction Share (%)")
    plt.xticks(rotation=0)
    plt.legend(title="Payment Method")

    save_chart("13_payment_preferences_by_age.png")

    # 14. Average amount by age group
    age_amount = (
        completed.groupby("age_group", observed=True)
        ["amount"]
        .mean()
    )

    plt.figure()

    ax = sns.barplot(
        x=age_amount.index,
        y=age_amount.values
    )

    ax.bar_label(ax.containers[0], fmt="%.2f")

    plt.title("Average Transaction Amount by Age Group")
    plt.xlabel("Age Group")
    plt.ylabel("Average Amount (PLN)")

    save_chart("14_average_amount_by_age.png")

    # 15. Spending by merchant category
    category_spending = (
        spending.groupby("merchant_category")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    plt.figure(figsize=(12, 8))

    sns.barplot(
        x=category_spending.values,
        y=category_spending.index
    )

    plt.title("Total Spending by Merchant Category")
    plt.xlabel("Total Spending (PLN)")
    plt.ylabel("Merchant Category")

    save_chart("15_spending_by_category.png")

    # 16. Top 10 merchants
    top_merchants = (
        spending.groupby("seller_name")["amount"]
        .sum()
        .nlargest(10)
    )

    plt.figure()

    sns.barplot(
        x=top_merchants.values,
        y=top_merchants.index
    )

    plt.title("Top 10 Merchants by Total Spending")
    plt.xlabel("Total Spending (PLN)")
    plt.ylabel("Merchant")

    save_chart("16_top_10_merchants.png")

    # 17. Transaction activity by account type
    account_analysis = (
        completed.groupby("account_type")
        .agg(
            total_transactions=("transaction_id", "count"),
            observed_accounts=("account_number", "nunique"),
            total_amount=("amount", "sum"),
            avg_amount=("amount", "mean")
        )
    )

    account_analysis["transactions_per_account"] = (
        account_analysis["total_transactions"] /
        account_analysis["observed_accounts"]
    )

    plt.figure()

    ax = sns.barplot(
        x=account_analysis.index,
        y=account_analysis["transactions_per_account"]
    )

    ax.bar_label(ax.containers[0], fmt="%.2f")

    plt.title("Average Transaction Count per Observed Account")
    plt.xlabel("Account Type")
    plt.ylabel("Transactions per Account")

    save_chart("17_account_type_activity.png")

    # Export analytical reports
    payment_preferences.round(2).to_csv(
        REPORTS_DIR / "payment_preferences.csv"
    )

    category_spending.round(2).to_csv(
        REPORTS_DIR / "category_spending.csv"
    )

    top_merchants.round(2).to_csv(
        REPORTS_DIR / "top_merchants.csv"
    )

    account_analysis.round(2).to_csv(
        REPORTS_DIR / "account_analysis.csv"
    )

    print("Customer analysis completed.")

def detect_anomalies(df):

    completed = df[
        df["transaction_status"] == "Completed"
    ].copy()

    # Calculate quartiles by payment method and direction
    groups = completed.groupby(
        ["payment_method", "direction"]
    )["amount"]

    completed["q1"] = groups.transform(
        lambda x: x.quantile(0.25)
    )

    completed["q3"] = groups.transform(
        lambda x: x.quantile(0.75)
    )

    completed["iqr"] = (
        completed["q3"] - completed["q1"]
    )

    completed["upper_bound"] = (
        completed["q3"] + 1.5 * completed["iqr"]
    )

    completed["is_anomaly"] = (
        completed["amount"] > completed["upper_bound"]
    )

    anomalies = completed[
        completed["is_anomaly"]
    ].copy()

    print("\n--- ANOMALY DETECTION ---")
    print(f"Completed transactions: {len(completed)}")
    print(f"Detected anomalies: {len(anomalies)}")

    anomaly_rate = (
        len(anomalies) / len(completed) * 100
    )

    print(f"Anomaly rate: {anomaly_rate:.2f}%")

    # 18. Transaction amount boxplot
    plt.figure(figsize=(12, 7))

    sns.boxplot(
        data=completed,
        x="payment_method",
        y="amount"
    )

    plt.yscale("log")

    plt.title("Transaction Amount Distribution by Payment Method")
    plt.xlabel("Payment Method")
    plt.ylabel("Transaction Amount (PLN, Log Scale)")

    save_chart("18_transaction_boxplot.png")

    # 19. Anomaly rate by payment method
    anomaly_summary = (
        completed.groupby("payment_method")
        .agg(
            total_transactions=("transaction_id", "count"),
            anomaly_count=("is_anomaly", "sum")
        )
    )

    anomaly_summary["anomaly_rate"] = (
        anomaly_summary["anomaly_count"] /
        anomaly_summary["total_transactions"] * 100
    )

    anomaly_summary = anomaly_summary.sort_values(
        "anomaly_rate",
        ascending=False
    )

    plt.figure()

    ax = sns.barplot(
        x=anomaly_summary.index,
        y=anomaly_summary["anomaly_rate"]
    )

    ax.bar_label(ax.containers[0], fmt="%.2f%%")

    plt.title("IQR Anomaly Rate by Payment Method")
    plt.xlabel("Payment Method")
    plt.ylabel("Anomaly Rate (%)")

    save_chart("19_anomaly_rate.png")

    # 20. Anomaly distribution over time
    monthly_anomalies = (
        completed.groupby("year_month")["is_anomaly"]
        .mean() * 100
    )

    monthly_anomalies.index = (
        monthly_anomalies.index.to_timestamp()
    )

    plt.figure()

    plt.plot(
        monthly_anomalies.index,
        monthly_anomalies.values,
        marker="o"
    )

    plt.title("Monthly Transaction Anomaly Rate")
    plt.xlabel("Month")
    plt.ylabel("Anomaly Rate (%)")
    plt.xticks(rotation=45)

    save_chart("20_monthly_anomalies.png")

    # Export detected anomalies
    columns = [
        "transaction_id",
        "transaction_date",
        "payment_method",
        "direction",
        "amount",
        "q1",
        "q3",
        "iqr",
        "upper_bound"
    ]

    anomaly_report = anomalies[columns].sort_values(
        "amount",
        ascending=False
    ).copy()

    numeric_columns = [
        "amount",
        "q1",
        "q3",
        "iqr",
        "upper_bound"
    ]

    anomaly_report[numeric_columns] = (
        anomaly_report[numeric_columns].round(2)
    )

    anomaly_report.to_csv(
        REPORTS_DIR / "detected_anomalies.csv",
        index=False
    )

    anomaly_summary.round(2).to_csv(
        REPORTS_DIR / "anomaly_summary.csv"
    )

    print(anomaly_summary.round(2))

def plot_correlation_analysis(df):

    completed = df[
        df["transaction_status"] == "Completed"
    ].copy()

    completed["outgoing_amount"] = np.where(
        completed["direction"] == "Outgoing",
        completed["amount"],
        0
    )

    customer_metrics = (
        completed.groupby("customer_id")
        .agg(
            birth_date=("birth_date", "first"),
            transaction_count=("transaction_id", "count"),
            total_amount=("amount", "sum"),
            avg_amount=("amount", "mean"),
            total_outgoing=("outgoing_amount", "sum"),
            account_count=("account_number", "nunique")
        )
    )

    reference_date = pd.Timestamp("2026-11-27")
    birth = customer_metrics["birth_date"]

    customer_metrics["customer_age"] = (
        reference_date.year - birth.dt.year
        - (
            (birth.dt.month > reference_date.month) |
            (
                (birth.dt.month == reference_date.month) &
                (birth.dt.day > reference_date.day)
            )
        ).astype(int)
    )

    columns = [
        "customer_age",
        "transaction_count",
        "total_amount",
        "avg_amount",
        "total_outgoing",
        "account_count"
    ]

    # Pearson correlation
    pearson_corr = customer_metrics[columns].corr(
        method="pearson"
    )

    # 21. Pearson correlation heatmap
    plt.figure(figsize=(10, 8))

    sns.heatmap(
        pearson_corr,
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        vmin=-1,
        vmax=1,
        center=0
    )

    plt.title("Customer Metrics - Pearson Correlation")

    save_chart("21_pearson_correlation.png")

    # Spearman correlation
    spearman_corr = customer_metrics[columns].corr(
        method="spearman"
    )

    # 22. Spearman correlation heatmap
    plt.figure(figsize=(10, 8))

    sns.heatmap(
        spearman_corr,
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        vmin=-1,
        vmax=1,
        center=0
    )

    plt.title("Customer Metrics - Spearman Correlation")

    save_chart("22_spearman_correlation.png")

    # 23. Customer age vs average transaction amount
    plt.figure()

    sns.scatterplot(
        data=customer_metrics,
        x="customer_age",
        y="avg_amount",
        alpha=0.5
    )

    plt.title("Customer Age vs Average Transaction Amount")
    plt.xlabel("Customer Age")
    plt.ylabel("Average Transaction Amount (PLN)")

    save_chart("23_age_vs_average_amount.png")

    # Export correlation reports
    pearson_corr.round(4).to_csv(
        REPORTS_DIR / "pearson_correlation.csv"
    )

    spearman_corr.round(4).to_csv(
        REPORTS_DIR / "spearman_correlation.csv"
    )

    customer_metrics[columns].round(2).to_csv(
        REPORTS_DIR / "customer_metrics.csv"
    )

    print("\n--- PEARSON CORRELATION ---")
    print(pearson_corr.round(2))

    print("\n--- SPEARMAN CORRELATION ---")
    print(spearman_corr.round(2))

def generate_summary(df):

    completed = df[
        df["transaction_status"] == "Completed"
    ]

    incoming = completed[
        completed["direction"] == "Incoming"
    ]

    outgoing = completed[
        completed["direction"] == "Outgoing"
    ]

    summary = {
        "total_transactions": len(df),

        "completed_transactions": len(completed),

        "failed_transactions": (
            df["transaction_status"] == "Failed"
        ).sum(),

        "pending_transactions": (
            df["transaction_status"] == "Pending"
        ).sum(),

        "success_rate_pct": (
            len(completed) / len(df) * 100
        ),

        "total_transaction_amount": (
            completed["amount"].sum()
        ),

        "average_transaction_amount": (
            completed["amount"].mean()
        ),

        "median_transaction_amount": (
            completed["amount"].median()
        ),

        "total_incoming": incoming["amount"].sum(),

        "total_outgoing": outgoing["amount"].sum(),

        "net_cash_flow": (
            incoming["amount"].sum()
            - outgoing["amount"].sum()
        ),

        "observed_customers": (
            df["customer_id"].nunique()
        ),

        "observed_accounts": (
            df["account_number"].nunique()
        ),

        "most_popular_payment_method": (
            completed["payment_method"]
            .value_counts()
            .idxmax()
        ),

        "highest_transaction_amount": (
            completed["amount"].max()
        )
    }

    summary_df = pd.DataFrame(
        list(summary.items()),
        columns=["metric", "value"]
    )

    summary_df["value"] = summary_df["value"].map(
        lambda x: round(x, 2)
        if isinstance(x, (float, np.floating))
        else x
    )

    summary_df.to_csv(
        REPORTS_DIR / "executive_summary.csv",
        index=False
    )

    print("\n--- EXECUTIVE SUMMARY ---")
    print(summary_df.to_string(index=False))

    print("\nReport saved: executive_summary.csv")

def main():
    df = load_data()
    explore_data(df)
    df = prepare_data(df)

    plot_basic_analysis(df)
    plot_time_analysis(df)
    plot_customer_analysis(df)

    detect_anomalies(df)
    plot_correlation_analysis(df)

    generate_summary(df)


if __name__ == "__main__":
    main()