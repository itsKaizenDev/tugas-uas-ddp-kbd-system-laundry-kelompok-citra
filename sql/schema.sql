-- ============================================================
-- Sistem Manajemen Laundry - UAS DDP & KBD
-- File   : schema.sql (DDL - struktur tabel)
-- Cara   : mysql -u root -p < database_v2/schema.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS sistem_manajemen_laundry_uas_ddp_kbd;
USE sistem_manajemen_laundry_uas_ddp_kbd;

CREATE TABLE customers (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(100) NOT NULL,
    phone_number  VARCHAR(20),
    address       VARCHAR(255)
);

CREATE TABLE services (
    id               INT AUTO_INCREMENT PRIMARY KEY,
    code             VARCHAR(50)  NOT NULL,
    name             VARCHAR(100) NOT NULL,
    unit             VARCHAR(30)  NOT NULL,
    price_per_unit   INT          NOT NULL DEFAULT 0,
    estimated_hours  INT,
    type             VARCHAR(10)  NOT NULL,
    CONSTRAINT uq_service_code UNIQUE (code)
);

CREATE TABLE orders (
    id                 INT AUTO_INCREMENT PRIMARY KEY,
    customer_id        INT         NOT NULL,
    code               VARCHAR(50) NOT NULL,
    datetime           DATETIME    NOT NULL,
    subtotal_amount    INT         NOT NULL DEFAULT 0,
    discount           INT         NOT NULL DEFAULT 0,
    grand_total        INT         NOT NULL DEFAULT 0,
    paid_amount        INT         NOT NULL DEFAULT 0,
    change_amount      INT         NOT NULL DEFAULT 0,
    estimated_done_at  DATETIME,
    completed_at       DATETIME,
    notes              VARCHAR(255),
    CONSTRAINT uq_order_code UNIQUE (code),
    CONSTRAINT fk_order_customer
        FOREIGN KEY (customer_id) REFERENCES customers (id)
);

CREATE TABLE order_details (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    order_id    INT NOT NULL,
    service_id  INT NOT NULL,
    quantity    INT NOT NULL DEFAULT 1,
    subtotal    INT NOT NULL DEFAULT 0,
    CONSTRAINT fk_order_detail_order
        FOREIGN KEY (order_id) REFERENCES orders (id),
    CONSTRAINT fk_order_detail_service
        FOREIGN KEY (service_id) REFERENCES services (id)
);
