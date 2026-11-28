CREATE TABLE voivodeships (
    voivodeship_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    voivodeship VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE cities (
    city_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    voivodeship_id INTEGER NOT NULL,
    city VARCHAR(100) NOT NULL,
    FOREIGN KEY (voivodeship_id)
        REFERENCES voivodeships(voivodeship_id)
);

CREATE TABLE customers (
    customer_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    city_id INTEGER NOT NULL,
    first_name VARCHAR(100) NOT NULL,
	last_name VARCHAR(100) NOT NULL,
	gender VARCHAR(20) NOT NULL,
	birth_date DATE NOT NULL,
	registration_date DATE NOT NULL, 
    FOREIGN KEY (city_id)
        REFERENCES cities(city_id),
		
	CHECK (registration_date >= birth_date)
);

CREATE TABLE payment_methods (
    payment_method_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    method_name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE sellers (
    seller_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    merchant_category VARCHAR(100) NOT NULL
);

CREATE TABLE accounts (
    account_number CHAR(26) PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    type VARCHAR(30) NOT NULL,
    opening_date DATE NOT NULL,
    account_status VARCHAR(20) NOT NULL,

    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id),

	CHECK (account_number ~ '^[0-9]{26}$'),
	CHECK (type IN ('Personal', 'Savings', 'Business')),
	CHECK (account_status IN ('Active', 'Closed', 'Blocked'))
);

CREATE TABLE transactions (
    transaction_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    account_number CHAR(26) NOT NULL,
    payment_method_id INTEGER NOT NULL,
    seller_id INTEGER,
    city_id INTEGER,
    date TIMESTAMP NOT NULL,
    amount NUMERIC(12,2) NOT NULL,
    status VARCHAR(30) NOT NULL,
    direction VARCHAR(20) NOT NULL,

    FOREIGN KEY (account_number)
        REFERENCES accounts(account_number),

    FOREIGN KEY (payment_method_id)
        REFERENCES payment_methods(payment_method_id),

    FOREIGN KEY (seller_id)
        REFERENCES sellers(seller_id),

    FOREIGN KEY (city_id)
        REFERENCES cities(city_id),

    CHECK (amount > 0),
    CHECK (status IN ('Completed', 'Pending', 'Failed')),
    CHECK (direction IN ('Incoming', 'Outgoing'))
);

CREATE INDEX idx_customers_city
ON customers(city_id);

CREATE INDEX idx_accounts_customer
ON accounts(customer_id);

CREATE INDEX idx_transactions_account
ON transactions(account_number);

CREATE INDEX idx_transactions_payment
ON transactions(payment_method_id);

CREATE INDEX idx_transactions_seller
ON transactions(seller_id);

CREATE INDEX idx_transactions_city
ON transactions(city_id);

CREATE INDEX idx_transactions_date
ON transactions(date);