CREATE TABLE suppliers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL UNIQUE,
    reliability NUMERIC(3,2) NOT NULL DEFAULT 1.0,
    payment_terms VARCHAR(100) NOT NULL DEFAULT 'предоплата 100%'
);
CREATE TABLE items (
    id SERIAL PRIMARY KEY,
    sku VARCHAR(100) NOT NULL UNIQUE,
    name VARCHAR(300) NOT NULL,
    unit VARCHAR(20) NOT NULL DEFAULT 'шт'
);
CREATE TABLE offers (
    id SERIAL PRIMARY KEY,
    supplier_id INT NOT NULL REFERENCES suppliers(id),
    item_id INT NOT NULL REFERENCES items(id),
    price NUMERIC(12,4) NOT NULL CHECK (price > 0),
    lead_days INT NOT NULL DEFAULT 7 CHECK (lead_days >= 0),
    min_qty INT NOT NULL DEFAULT 1 CHECK (min_qty > 0),
    vat_rate NUMERIC(4,2) NOT NULL DEFAULT 0.20,
    created_at TIMESTAMP NOT NULL DEFAULT now()
);
CREATE INDEX idx_offers_item ON offers(item_id);
CREATE INDEX idx_offers_supplier ON offers(supplier_id);