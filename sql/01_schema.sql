USE foodpulse;

create TABLE customers(
    customer_id int primary key,
    name varchar(100) not null,
    city varchar(100) not null,
    area varchar(50) not null,
    signup_date date not null
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE restaurants(
    restaurant_id int primary key,
    name varchar(100) not null,
    city varchar(100) not null,
    area varchar(100) not null,
    cuisine varchar(100) not null,
    avg_rating decimal(3,2) not null,
    join_date date not null
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE delivery_partners(
    partner_id int primary key,
    name varchar(100) not null,
    city varchar(100) not null,
    join_date date not null
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE menu_items(
    item_id INT PRIMARY KEY,
    restaurant_id INT NOT NULL,
    item_name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,
    price DECIMAL(8,2) NOT NULL,
    CONSTRAINT fk_menu_items_restaurant
        FOREIGN KEY (restaurant_id)
        REFERENCES restaurants (restaurant_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE orders (
    order_id INT PRIMARY KEY,
    customer_id INT NOT NULL,
    restaurant_id INT NOT NULL,
    partner_id INT NOT NULL,
    order_time DATETIME NOT NULL,
    status VARCHAR(20) NOT NULL,
    total_amount DECIMAL(10,2) NOT NULL,
    discount DECIMAL(8,2) NOT NULL,
    payment_method VARCHAR(30) NOT NULL,

    CONSTRAINT fk_orders_customer
        FOREIGN KEY (customer_id)
        REFERENCES customers (customer_id),

    CONSTRAINT fk_orders_restaurant
        FOREIGN KEY (restaurant_id)
        REFERENCES restaurants (restaurant_id),

    CONSTRAINT fk_orders_partner
        FOREIGN KEY (partner_id)
        REFERENCES delivery_partners (partner_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE order_items(
    order_item_id int  primary key,
    order_id int NOT NULL,
    item_id int NOT NULL,
    quantity int NOT NULL,
    price DECIMAL(8,2) NOT NULL,

    constraint fk_order_items_orders
        foreign key (order_id)
        references orders(order_id),

    constraint fk_order_items_menu_items
        foreign key (item_id)
        references menu_items(item_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE deliveries(
    delivery_id int primary key,
    order_id int not null unique,
    pickup_time datetime not null,
    delivered_time datetime not null, 
    distance_km DECIMAL(5,2) not null,
    delivery_minutes int not null,

    constraint fk_deliveries_orders
        foreign key (order_id)
        references orders(order_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE reviews(
    review_id int primary key,
    order_id int not null,
    rating tinyint not null,
    review_text text not null,
    review_date date not null,

    constraint fk_reviews_orders
        foreign key (order_id)
        references orders(order_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

SHOW TABLES;

SELECT
    TABLE_NAME,
    COLUMN_NAME,
    REFERENCED_TABLE_NAME,
    REFERENCED_COLUMN_NAME
FROM information_schema.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = 'foodpulse'
  AND REFERENCED_TABLE_NAME IS NOT NULL
ORDER BY TABLE_NAME, COLUMN_NAME;

