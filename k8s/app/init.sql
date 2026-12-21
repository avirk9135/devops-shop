CREATE TABLE products (
    id    SERIAL PRIMARY KEY,
    name  VARCHAR(100) NOT NULL,
    price INTEGER NOT NULL,
    stock INTEGER NOT NULL
);

CREATE TABLE orders (
    id       SERIAL PRIMARY KEY,
    product  VARCHAR(100) NOT NULL,
    quantity INTEGER NOT NULL,
    total    INTEGER NOT NULL
);

INSERT INTO products (name, price, stock) VALUES
    ('Laptop', 1000, 50000),
    ('Phone', 600, 50000),
    ('Headphones', 80, 50000);
