-- Sample catalog from SmartSupport_agent's exported product and category CSVs.
CREATE TABLE IF NOT EXISTS catalog_categories (
    id INT UNSIGNED PRIMARY KEY,
    name VARCHAR(150) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS catalog_products (
    id INT UNSIGNED PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    category_id INT UNSIGNED NOT NULL,
    FOREIGN KEY (category_id) REFERENCES catalog_categories (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

START TRANSACTION;

INSERT INTO catalog_categories (id, name) VALUES
    (1, 'Smart Speaker'),
    (2, 'Smart Display'),
    (3, 'Smart Thermostat')
ON DUPLICATE KEY UPDATE id = catalog_categories.id;

INSERT INTO catalog_products (id, name, category_id) VALUES
    (15, 'Eufy Smart Speaker Essential', 1),
    (27, 'Belkin Wemo Smart Speaker Outdoor', 1),
    (8, 'Arlo Smart Display Max', 2),
    (38, 'GE Appliances Smart Display Ultra', 2),
    (11, 'Samsung SmartThings Smart Thermostat Pro', 3),
    (33, 'Arlo Smart Thermostat Max', 3)
ON DUPLICATE KEY UPDATE id = catalog_products.id;

COMMIT;
