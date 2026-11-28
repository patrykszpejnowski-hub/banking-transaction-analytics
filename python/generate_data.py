import pandas as pd
import numpy as np
import random

from faker import Faker
from datetime import datetime, timedelta, date
from pathlib import Path

fake = Faker("pl_PL")

# Reproducibility
random.seed(42)
np.random.seed(42)
Faker.seed(42)

# Dataset configuration
NUM_CUSTOMERS = 1000
NUM_ACCOUNTS = 1500
NUM_TRANSACTIONS = 100000

START_DATE = datetime(2024, 1, 1)
END_DATE = datetime(2026, 11, 27, 23, 59, 59)

# Output directory
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

def generate_voivodeships():
    voivodeships = [
        "Dolnośląskie",
        "Kujawsko-pomorskie",
        "Lubelskie",
        "Lubuskie",
        "Łódzkie",
        "Małopolskie",
        "Mazowieckie",
        "Opolskie",
        "Podkarpackie",
        "Podlaskie",
        "Pomorskie",
        "Śląskie",
        "Świętokrzyskie",
        "Warmińsko-mazurskie",
        "Wielkopolskie",
        "Zachodniopomorskie"
    ]

    df = pd.DataFrame({
        "voivodeship_id": range(1, len(voivodeships) + 1),
        "voivodeship": voivodeships
    })

    return df

def generate_cities(voivodeships):
    cities = {
        "Dolnośląskie": [
            "Wrocław", "Legnica", "Wałbrzych"
        ],
        "Kujawsko-pomorskie": [
            "Bydgoszcz", "Toruń", "Włocławek"
        ],
        "Lubelskie": [
            "Lublin", "Chełm", "Zamość"
        ],
        "Lubuskie": [
            "Zielona Góra", "Gorzów Wielkopolski"
        ],
        "Łódzkie": [
            "Łódź", "Piotrków Trybunalski", "Pabianice"
        ],
        "Małopolskie": [
            "Kraków", "Tarnów", "Nowy Sącz"
        ],
        "Mazowieckie": [
            "Warszawa", "Radom", "Płock", "Gostynin"
        ],
        "Opolskie": [
            "Opole", "Nysa"
        ],
        "Podkarpackie": [
            "Rzeszów", "Przemyśl", "Krosno"
        ],
        "Podlaskie": [
            "Białystok", "Suwałki", "Łomża"
        ],
        "Pomorskie": [
            "Gdańsk", "Gdynia", "Sopot", "Słupsk"
        ],
        "Śląskie": [
            "Katowice", "Gliwice", "Częstochowa",
            "Sosnowiec", "Bielsko-Biała"
        ],
        "Świętokrzyskie": [
            "Kielce", "Ostrowiec Świętokrzyski"
        ],
        "Warmińsko-mazurskie": [
            "Olsztyn", "Elbląg", "Ełk"
        ],
        "Wielkopolskie": [
            "Poznań", "Kalisz", "Konin"
        ],
        "Zachodniopomorskie": [
            "Szczecin", "Koszalin", "Kołobrzeg", "Świnoujście"
        ]
    }

    records = []
    city_id = 1

    for voivodeship, city_list in cities.items():

        voivodeship_id = voivodeships.loc[
            voivodeships["voivodeship"] == voivodeship,
            "voivodeship_id"
        ].iloc[0]

        for city in city_list:
            records.append({
                "city_id": city_id,
                "voivodeship_id": voivodeship_id,
                "city": city
            })

            city_id += 1

    return pd.DataFrame(records)

def generate_customers(cities):
    records = []

    for customer_id in range(1, NUM_CUSTOMERS + 1):

        gender = random.choice(["Male", "Female"])

        if gender == "Male":
            first_name = fake.first_name_male()
            last_name = fake.last_name_male()
        else:
            first_name = fake.first_name_female()
            last_name = fake.last_name_female()

        birth_date = fake.date_of_birth(
            minimum_age=18,
            maximum_age=85
        )

        earliest_registration = max(
            date(2010, 1, 1),
            birth_date + timedelta(days=18 * 366)
        )

        registration_date = fake.date_between_dates(
            date_start=earliest_registration,
            date_end=END_DATE.date()
        )

        city_id = random.choice(cities["city_id"].tolist())

        records.append({
            "customer_id": customer_id,
            "city_id": city_id,
            "first_name": first_name,
            "last_name": last_name,
            "gender": gender,
            "birth_date": birth_date,
            "registration_date": registration_date
        })

    return pd.DataFrame(records)

def generate_accounts(customers):
    records = []
    used_account_numbers = set()

    customer_ids = customers["customer_id"].tolist()

    # Every customer has at least one account
    account_owners = customer_ids.copy()

    # Assign additional accounts
    account_owners += random.choices(
        customer_ids,
        k=NUM_ACCOUNTS - NUM_CUSTOMERS
    )

    for customer_id in account_owners:

        account_number = fake.numerify("#" * 26)

        while account_number in used_account_numbers:
            account_number = fake.numerify("#" * 26)

        used_account_numbers.add(account_number)

        registration_date = customers.loc[
            customers["customer_id"] == customer_id,
            "registration_date"
        ].iloc[0]

        opening_date = fake.date_between_dates(
            date_start=registration_date,
            date_end=END_DATE.date()
        )

        account_type = random.choices(
            ["Personal", "Savings", "Business"],
            weights=[70, 25, 5],
            k=1
        )[0]

        account_status = random.choices(
            ["Active", "Closed", "Blocked"],
            weights=[95, 4, 1],
            k=1
        )[0]

        records.append({
            "account_number": account_number,
            "customer_id": customer_id,
            "type": account_type,
            "opening_date": opening_date,
            "account_status": account_status
        })

    return pd.DataFrame(records)

def generate_payment_methods():
    methods = [
        "BLIK",
        "Card",
        "Bank Transfer",
        "ATM"
    ]

    return pd.DataFrame({
        "payment_method_id": range(1, len(methods) + 1),
        "method_name": methods
    })

def generate_sellers():
    sellers = {
        "Groceries": [
            "Biedronka", "Lidl", "Aldi", "Dino",
            "Kaufland", "Carrefour", "Auchan",
            "Żabka", "Netto", "Stokrotka"
        ],
        "Restaurants": [
            "McDonald's", "KFC", "Burger King",
            "Pizza Hut", "Subway", "North Fish",
            "Starbucks", "Costa Coffee",
            "Sphinx", "Domino's Pizza"
        ],
        "Fuel": [
            "Orlen", "BP", "Shell", "Circle K",
            "Moya", "Amic Energy", "Avia"
        ],
        "Electronics": [
            "Media Expert", "RTV Euro AGD",
            "Media Markt", "x-kom", "Morele",
            "Komputronik", "iSpot"
        ],
        "Fashion": [
            "Zara", "H&M", "Reserved", "Cropp",
            "House", "Sinsay", "Mohito", "CCC",
            "HalfPrice", "New Yorker"
        ],
        "Online Shopping": [
            "Allegro", "Amazon", "Temu",
            "AliExpress", "Zalando", "Shein",
            "eBay", "Vinted"
        ],
        "Entertainment": [
            "Netflix", "Spotify", "Disney+",
            "Max", "Cinema City", "Multikino",
            "Steam", "PlayStation Store",
            "Xbox Store", "YouTube Premium"
        ],
        "Health and Beauty": [
            "Rossmann", "Hebe", "Super-Pharm",
            "Douglas", "Sephora", "DOZ",
            "Dr.Max", "Ziko"
        ],
        "Transport": [
            "Uber", "Bolt", "Free Now",
            "PKP Intercity", "Polregio",
            "FlixBus", "Ryanair", "Wizz Air",
            "LOT", "Jakdojade"
        ],
        "Home and Garden": [
            "IKEA", "Castorama", "Leroy Merlin",
            "OBI", "Jysk", "Agata",
            "Black Red White", "Action",
            "Pepco", "Dealz"
        ],
        "Sports": [
            "Decathlon", "Nike", "Adidas",
            "4F", "Martes Sport", "Intersport"
        ],
        "Telecommunications": [
            "Orange", "Play", "Plus", "T-Mobile"
        ]
    }

    records = []
    seller_id = 1

    for category, seller_list in sellers.items():

        for seller in seller_list:
            records.append({
                "seller_id": seller_id,
                "name": seller,
                "merchant_category": category
            })

            seller_id += 1

    return pd.DataFrame(records)

def generate_transactions(
        accounts, customers, cities,
        payment_methods, sellers):

    records = []

    # Average transaction amounts by category (PLN)
    category_amounts = {
        "Groceries": 120,
        "Restaurants": 85,
        "Fuel": 220,
        "Electronics": 650,
        "Fashion": 180,
        "Online Shopping": 150,
        "Entertainment": 65,
        "Health and Beauty": 90,
        "Transport": 70,
        "Home and Garden": 350,
        "Sports": 200,
        "Telecommunications": 80
    }

    # Prepare lookup dictionaries
    customer_lookup = customers.set_index(
        "customer_id"
    ).to_dict("index")

    method_lookup = dict(zip(
        payment_methods["method_name"],
        payment_methods["payment_method_id"]
    ))

    account_list = accounts[
        accounts["account_status"] == "Active"
    ].to_dict("records")

    seller_list = sellers.to_dict("records")
    city_ids = cities["city_id"].tolist()

    # Different customer activity levels
    account_weights = np.random.lognormal(
        mean=0,
        sigma=0.8,
        size=len(account_list)
    )

    selected_accounts = random.choices(
        account_list,
        weights=account_weights,
        k=NUM_TRANSACTIONS
    )

    for transaction_id, account in enumerate(
            selected_accounts, start=1):

        customer = customer_lookup[
            account["customer_id"]
        ]

        # Transaction date
        earliest_date = max(
            START_DATE,
            datetime.combine(
                account["opening_date"],
                datetime.min.time()
            )
        )

        available_seconds = int(
            (END_DATE - earliest_date).total_seconds()
        )

        transaction_date = earliest_date + timedelta(
            seconds=random.randint(0, available_seconds)
        )

        # Customer age at transaction date
        birth_date = customer["birth_date"]

        age = transaction_date.year - birth_date.year

        age -= (
            (transaction_date.month, transaction_date.day)
            < (birth_date.month, birth_date.day)
        )

        # Payment method preferences by age
        if age < 30:
            method_weights = [45, 35, 15, 5]
        elif age < 60:
            method_weights = [30, 45, 20, 5]
        else:
            method_weights = [10, 50, 25, 15]

        method = random.choices(
            ["BLIK", "Card", "Bank Transfer", "ATM"],
            weights=method_weights,
            k=1
        )[0]

        payment_method_id = method_lookup[method]

        # Transaction status
        status = random.choices(
            ["Completed", "Pending", "Failed"],
            weights=[97, 1, 2],
            k=1
        )[0]

        direction = "Outgoing"
        seller_id = None
        city_id = None

        # Bank transfers
        if method == "Bank Transfer":

            direction = random.choices(
                ["Incoming", "Outgoing"],
                weights=[55, 45],
                k=1
            )[0]

            if direction == "Incoming":
                amount = np.random.lognormal(
                    mean=np.log(2500),
                    sigma=0.8
                )
            else:
                amount = np.random.lognormal(
                    mean=np.log(500),
                    sigma=1.0
                )

        # ATM withdrawals
        elif method == "ATM":

            amount = random.choices(
                [50, 100, 200, 300, 500, 1000, 2000],
                weights=[5, 20, 30, 10, 20, 10, 5],
                k=1
            )[0]

            city_id = customer["city_id"]

        # Card and BLIK payments
        else:

            seller = random.choice(seller_list)

            seller_id = seller["seller_id"]
            category = seller["merchant_category"]

            average_amount = category_amounts[category]

            amount = np.random.lognormal(
                mean=np.log(average_amount) - 0.8**2 / 2,
                sigma=0.8
            )

            # Online transactions have no physical location
            if category != "Online Shopping":

                if random.random() < 0.85:
                    city_id = customer["city_id"]
                else:
                    city_id = random.choice(city_ids)

            # Holiday spending
            if transaction_date.month in [11, 12]:
                amount *= 1.3

        # Unusually high transactions
        if method != "ATM" and random.random() < 0.005:
            amount *= random.uniform(5, 15)

        # Ensure positive and valid amounts
        amount = round(
            min(max(float(amount), 0.01), 100000),
            2
        )

        records.append({
            "transaction_id": transaction_id,
            "account_number": account["account_number"],
            "payment_method_id": payment_method_id,
            "seller_id": seller_id,
            "city_id": city_id,
            "date": transaction_date,
            "amount": amount,
            "status": status,
            "direction": direction
        })

    df = pd.DataFrame(records)

    # Preserve integer foreign keys with missing values
    df["seller_id"] = df["seller_id"].astype("Int64")
    df["city_id"] = df["city_id"].astype("Int64")

    return df

def save_data(df, table_name):
    file_path = DATA_DIR / f"{table_name}.csv"

    df.to_csv(file_path, index=False, encoding="utf-8")

    print(f"{table_name}: {len(df)} records generated")

def main():
    voivodeships = generate_voivodeships()
    cities = generate_cities(voivodeships)
    customers = generate_customers(cities)
    accounts = generate_accounts(customers)
    payment_methods = generate_payment_methods()
    sellers = generate_sellers()

    transactions = generate_transactions(
        accounts,
        customers,
        cities,
        payment_methods,
        sellers
    )

    save_data(voivodeships, "voivodeships")
    save_data(cities, "cities")
    save_data(customers, "customers")
    save_data(accounts, "accounts")
    save_data(payment_methods, "payment_methods")
    save_data(sellers, "sellers")
    save_data(transactions, "transactions")


if __name__ == "__main__":
    main()