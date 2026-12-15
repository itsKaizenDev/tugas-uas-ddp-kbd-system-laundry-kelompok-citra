-- ============================================================
-- Sistem Manajemen Laundry - UAS DDP & KBD
-- File   : seed.sql (DML - data sampel)
-- Cara   : mysql -u root -p < database_v2/seed.sql   (setelah schema.sql)
-- Catatan: type layanan memakai 'regular' dan 'express'
--          subtotal detail = quantity * price_per_unit layanan
--          grand_total = subtotal_amount - discount
--          change_amount = paid_amount - grand_total (jika sudah bayar)
--          diskon 15% hanya untuk berat di atas 10 kg
-- ============================================================

USE sistem_manajemen_laundry_uas_ddp_kbd;

INSERT INTO customers (id, name, phone_number, address) VALUES
(1,  'Ni Made Ayu Lestari', '081234567801', 'Jl. Sudirman No. 12, Denpasar'),
(2,  'I Wayan Gede Putra',  '081234567802', 'Jl. Imam Bonjol No. 45, Denpasar'),
(3,  'Kadek Dwi Pratiwi',   '081234567803', 'Jl. Teuku Umar No. 8, Denpasar'),
(4,  'Komang Arya Wibawa',  '081234567804', 'Jl. Gatot Subroto No. 21, Denpasar'),
(5,  'Putu Intan Maharani', '081234567805', 'Jl. Raya Sesetan No. 67, Denpasar'),
(6,  'Budi Santoso',        '081234567806', 'Jl. Pulau Moyo No. 5, Denpasar'),
(7,  'Siti Rahmawati',      '081234567807', 'Jl. Nangka Selatan No. 33, Denpasar'),
(8,  'Agus Setiawan',       '081234567808', 'Jl. Sunset Road No. 90, Kuta'),
(9,  'Dewi Kartika Sari',   '081234567809', 'Jl. Raya Kuta No. 14, Kuta'),
(10, 'Rizky Pratama',       '081234567810', 'Jl. Bypass Ngurah Rai No. 102, Sanur');

INSERT INTO services (id, code, name, unit, price_per_unit, type, estimated_hours) VALUES
(1,  'CK-REG',  'Cuci Kering',    'kg',     5000,  'regular', 72),
(2,  'CK-EXP',  'Cuci Kering',    'kg',     8000,  'express', 24),
(3,  'CS-REG',  'Cuci Setrika',   'kg',     7000,  'regular', 72),
(4,  'CS-EXP',  'Cuci Setrika',   'kg',     11000, 'express', 24),
(5,  'SO-REG',  'Setrika Saja',   'kg',     4000,  'regular', 48),
(6,  'SO-EXP',  'Setrika Saja',   'kg',     7000,  'express', 12),
(7,  'SEP-REG', 'Cuci Sepatu',    'pasang', 35000, 'regular', 96),
(8,  'SEP-EXP', 'Cuci Sepatu',    'pasang', 50000, 'express', 48),
(9,  'SEL-REG', 'Cuci Selimut',   'pcs',    20000, 'regular', 72),
(10, 'SEL-EXP', 'Cuci Selimut',   'pcs',    30000, 'express', 24),
(11, 'BED-REG', 'Cuci Bed Cover', 'pcs',    25000, 'regular', 72),
(12, 'BED-EXP', 'Cuci Bed Cover', 'pcs',    38000, 'express', 24);

INSERT INTO orders
(id, customer_id, code, datetime, subtotal_amount, discount, grand_total,
 paid_amount, change_amount, estimated_done_at, completed_at, notes) VALUES
(1,  1,  'LDR-20261120-001', '2026-11-20 09:00:00', 28000, 0, 28000, 30000, 2000,  '2026-11-23 09:00:00', '2026-11-23 14:00:00', NULL),
(2,  2,  'LDR-20261121-001', '2026-11-21 10:30:00', 36000, 0, 36000, 50000, 14000, '2026-11-22 10:30:00', '2026-11-22 09:45:00', 'Express, butuh besok pagi'),
(3,  3,  'LDR-20261122-001', '2026-11-22 13:15:00', 25000, 0, 25000, 25000, 0,     '2026-11-25 13:15:00', '2026-11-25 10:00:00', NULL),
(4,  4,  'LDR-20261123-001', '2026-11-23 08:45:00', 70000, 0, 70000, 70000, 0,     '2026-11-27 08:45:00', '2026-11-27 11:00:00', NULL),
(5,  5,  'LDR-20261125-001', '2026-11-25 16:20:00', 40000, 0, 40000, 40000, 0,     '2026-11-26 16:20:00', '2026-11-26 15:30:00', NULL),
(6,  1,  'LDR-20261127-001', '2026-11-27 11:10:00', 61000, 0, 61000, 70000, 9000,  '2026-11-30 11:10:00', '2026-11-30 13:00:00', NULL),
(7,  6,  'LDR-20261128-001', '2026-11-28 09:40:00', 63000, 0, 63000, 63000, 0,     '2026-11-29 09:40:00', '2026-11-29 08:50:00', NULL),
(8,  7,  'LDR-20261130-001', '2026-11-30 14:00:00', 45000, 0, 45000, 0,     0,     '2026-12-03 14:00:00', '2026-12-03 16:30:00', 'Bayar saat pengambilan'),
(9,  8,  'LDR-20261201-001', '2026-12-01 10:05:00', 47000, 0, 47000, 50000, 3000,  '2026-12-02 10:05:00', '2026-12-02 12:00:00', NULL),
(10, 9,  'LDR-20261202-001', '2026-12-02 15:30:00', 42000, 0, 42000, 0,     0,     '2026-12-05 15:30:00', NULL, 'Bayar saat pengambilan'),
(11, 10, 'LDR-20261203-001', '2026-12-03 09:15:00', 62000, 0, 62000, 62000, 0,     '2026-12-04 09:15:00', NULL, NULL),
(12, 3,  'LDR-20261204-001', '2026-12-04 08:30:00', 50000, 0, 50000, 0,     0,     '2026-12-06 08:30:00', NULL, NULL);

INSERT INTO order_details (id, order_id, service_id, quantity, subtotal) VALUES
(1,  1,  3,  4, 28000),
(2,  2,  4,  2, 22000),
(3,  2,  6,  2, 14000),
(4,  3,  1,  5, 25000),
(5,  4,  7,  2, 70000),
(6,  5,  2,  5, 40000),
(7,  6,  9,  2, 40000),
(8,  6,  3,  3, 21000),
(9,  7,  10, 1, 30000),
(10, 7,  4,  3, 33000),
(11, 8,  11, 1, 25000),
(12, 8,  1,  4, 20000),
(13, 9,  6,  2, 14000),
(14, 9,  4,  3, 33000),
(15, 10, 3,  6, 42000),
(16, 11, 12, 1, 38000),
(17, 11, 2,  3, 24000),
(18, 12, 8,  1, 50000);
