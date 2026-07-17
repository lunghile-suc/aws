import sqlite3
import os
import random
from faker import Faker
from tqdm import tqdm
from datetime import datetime, timedelta

# =============================================
# SETUP
# =============================================
fake = Faker("en_GB")  # South African locale

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(ROOT_DIR, "data", "banking.db")

NUM_RECORDS = 10000

# =============================================
# HELPER FUNCTIONS
# =============================================
def random_date(start_year=2018, end_year=2024):
    """Generate a random date between two years."""
    start = datetime(start_year, 1, 1)
    end = datetime(end_year, 12, 31)
    delta = end - start
    random_days = random.randint(0, delta.days)
    return (start + timedelta(days=random_days)).strftime("%Y-%m-%d")


def random_datetime(start_year=2018, end_year=2024):
    """Generate a random datetime between two years."""
    start = datetime(start_year, 1, 1)
    end = datetime(end_year, 12, 31)
    delta = end - start
    random_seconds = random.randint(0, int(delta.total_seconds()))
    return (start + timedelta(seconds=random_seconds)).strftime("%Y-%m-%d %H:%M:%S")


# =============================================
# SEED FUNCTIONS
# =============================================
def seed_customers(cursor, num_records):
    """Generate and insert customer records."""
    print("\nSeeding customers...")

    provinces = [
        "Gauteng", "Western Cape", "KwaZulu-Natal", "Eastern Cape",
        "Limpopo", "Mpumalanga", "North West", "Free State", "Northern Cape"
    ]
    statuses = ["Active", "Active", "Active", "Inactive", "Suspended"]

    rows = []
    customer_ids = []

    for i in tqdm(range(1, num_records + 1)):
        customer_id = f"CUST-{i:05d}"
        customer_ids.append(customer_id)

        rows.append((
            customer_id,
            fake.first_name(),
            fake.last_name(),
            f"{random.randint(7000000000000, 9999999999999)}",                          # SA ID number
            fake.date_of_birth(minimum_age=18, maximum_age=70).strftime("%Y-%m-%d"),
            random.choice(["Male", "Female"]),
            f"{fake.user_name()}.{i}@{fake.free_email_domain()}",
            fake.phone_number(),
            fake.street_address(),
            fake.city(),
            random.choice(provinces),
            random_date(2010, 2022),
            random.choice(statuses)
        ))

    cursor.executemany("""
        INSERT INTO customer VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, rows)

    print(f"  {num_records} customers inserted.")
    return customer_ids


def seed_accounts(cursor, customer_ids, num_records):
    """Generate and insert account records."""
    print("\nSeeding accounts...")

    account_types = ["Cheque", "Savings", "Credit", "Business"]
    statuses = ["Active", "Active", "Active", "Closed", "Frozen"]
    currencies = ["ZAR", "ZAR", "ZAR", "USD", "EUR"]
    branch_codes = ["632005", "051001", "198765", "250655", "261251"]

    rows = []
    account_ids = []

    for i in tqdm(range(1, num_records + 1)):
        account_id = f"ACC-{i:05d}"
        account_ids.append(account_id)

        rows.append((
            account_id,
            random.choice(customer_ids),
            fake.bban(),                         # Bank account number
            random.choice(account_types),
            random.choice(statuses),
            random_date(2010, 2022),
            round(random.uniform(0, 500000), 2),
            random.choice(currencies),
            random.choice(branch_codes)
        ))

    cursor.executemany("""
        INSERT INTO accounts VALUES (?,?,?,?,?,?,?,?,?)
    """, rows)

    print(f"  {num_records} accounts inserted.")
    return account_ids


def seed_payment_master(cursor, customer_ids, account_ids, num_records):
    """Generate and insert payment records."""
    print("\nSeeding payment_master...")

    transaction_types = ["EFT", "Cash", "Card", "SWIFT"]
    debit_credit = ["DR", "CR"]
    statuses = ["Processed", "Processed", "Processed", "Pending", "Failed", "Reversed"]
    channels = ["Online", "Branch", "ATM", "Mobile"]
    currencies = ["ZAR", "ZAR", "ZAR", "USD", "EUR"]

    rows = []
    payment_ids = []

    for i in tqdm(range(1, num_records + 1)):
        payment_id = f"PAY-{i:05d}"
        payment_ids.append(payment_id)

        transaction_date = random_datetime(2020, 2024)
        value_date = transaction_date[:10]       # Same day settlement mostly

        rows.append((
            payment_id,
            random.choice(account_ids),
            random.choice(customer_ids),
            transaction_date,
            value_date,
            random.choice(transaction_types),
            random.choice(debit_credit),
            round(random.uniform(50, 250000), 2),
            random.choice(currencies),
            fake.name(),
            fake.bban(),
            fake.bothify(text="REF-########"),
            random.choice(statuses),
            random.choice(channels)
        ))

    cursor.executemany("""
        INSERT INTO payment_master VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, rows)

    print(f"  {num_records} payments inserted.")
    return payment_ids


def seed_trade(cursor, customer_ids, account_ids, num_records):
    """Generate and insert trade records."""
    print("\nSeeding trade...")

    trade_types = ["Letter of Credit", "Import", "Export", "Forex"]
    currencies = ["USD", "EUR", "GBP", "CNY", "AED"]
    countries = ["China", "USA", "Germany", "UAE", "United Kingdom", "India", "Japan"]
    statuses = ["Open", "Settled", "Settled", "Cancelled"]

    rows = []

    for i in tqdm(range(1, num_records + 1)):
        trade_id = f"TRD-{i:05d}"
        currency = random.choice(currencies)
        amount = round(random.uniform(10000, 5000000), 2)

        # Realistic exchange rates to ZAR
        exchange_rates = {
            "USD": round(random.uniform(17, 19), 4),
            "EUR": round(random.uniform(18, 21), 4),
            "GBP": round(random.uniform(21, 24), 4),
            "CNY": round(random.uniform(2.4, 2.8), 4),
            "AED": round(random.uniform(4.6, 5.0), 4)
        }

        exchange_rate = exchange_rates[currency]
        zar_equivalent = round(amount * exchange_rate, 2)
        trade_date = random_date(2020, 2024)

        rows.append((
            trade_id,
            random.choice(customer_ids),
            random.choice(account_ids),
            random.choice(trade_types),
            trade_date,
            trade_date,                          # value_date same as trade_date
            amount,
            currency,
            fake.company(),
            random.choice(countries),
            exchange_rate,
            zar_equivalent,
            random.choice(statuses),
            fake.bothify(text="TRF-########")
        ))

    cursor.executemany("""
        INSERT INTO trade VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, rows)

    print(f"  {num_records} trades inserted.")


def seed_reporting(cursor, payment_ids, customer_ids, num_records):
    """Generate and insert reporting records."""
    print("\nSeeding reporting...")

    report_types = ["SARB", "FIC", "SWIFT", "AML"]
    statuses = ["Submitted", "Submitted", "Pending", "Rejected"]
    currencies = ["ZAR", "ZAR", "ZAR", "USD", "EUR"]

    rows = []

    for i in tqdm(range(1, num_records + 1)):
        report_id = f"RPT-{i:05d}"
        amount = round(random.uniform(50000, 10000000), 2)  # Above threshold amounts

        rows.append((
            report_id,
            random.choice(payment_ids),
            random.choice(customer_ids),
            random_date(2020, 2024),
            random.choice(report_types),
            amount,
            random.choice(currencies),
            "Y",                                 # All reporting records are above threshold
            random.choice(statuses),
            fake.sentence(nb_words=6)
        ))

    cursor.executemany("""
        INSERT INTO reporting VALUES (?,?,?,?,?,?,?,?,?,?)
    """, rows)

    print(f"  {num_records} reporting records inserted.")


# =============================================
# MAIN
# =============================================
def main():
    print("Starting data seeding...")
    print(f"Target: {NUM_RECORDS} records per table")

    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        cursor = connection.cursor()

        customer_ids = seed_customers(cursor, NUM_RECORDS)
        account_ids = seed_accounts(cursor, customer_ids, NUM_RECORDS)
        payment_ids = seed_payment_master(cursor, customer_ids, account_ids, NUM_RECORDS)
        seed_trade(cursor, customer_ids, account_ids, NUM_RECORDS)
        seed_reporting(cursor, payment_ids, customer_ids, NUM_RECORDS)

        connection.commit()

    print("\nSeeding complete. All tables populated successfully.")


if __name__ == "__main__":
    main()