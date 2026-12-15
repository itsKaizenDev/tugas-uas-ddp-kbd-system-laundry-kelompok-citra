-- ============================================================
-- Sistem Manajemen Laundry - UAS DDP & KBD
-- File   : queries.sql (query informasi untuk pengguna aplikasi)
-- Cara   : mysql> source sql/queries.sql;   (setelah schema.sql dan seed.sql)
-- Isi    : 5 query. Query 1-4 memakai JOIN; query 1, 2, 4, dan 5 memakai
--          fungsi agregasi + GROUP BY. Query 1 dipakai oleh menu
--          Laporan > Pendapatan per Layanan di aplikasi.
-- ============================================================

USE sistem_manajemen_laundry_uas_ddp_kbd;


-- ------------------------------------------------------------
-- 1. Pendapatan per layanan
--    Layanan mana yang paling banyak menghasilkan uang?
--    (JOIN + COUNT + SUM + GROUP BY)
--    Catatan: dihitung dari subtotal layanan, sebelum diskon.
-- ------------------------------------------------------------
SELECT
    s.name                          AS layanan,
    s.type                          AS tipe,
    COUNT(DISTINCT od.order_id)     AS jumlah_pesanan,
    SUM(od.quantity)                AS total_jumlah,
    SUM(od.subtotal)                AS pendapatan
FROM order_details od
JOIN services s ON s.id = od.service_id
GROUP BY s.id, s.name, s.type
ORDER BY pendapatan DESC;


-- ------------------------------------------------------------
-- 2. Pelanggan terbaik
--    Siapa pelanggan yang paling sering dan paling banyak berbelanja?
--    (JOIN + COUNT + SUM + AVG + GROUP BY + ORDER BY)
-- ------------------------------------------------------------
SELECT
    c.id,
    c.name                          AS pelanggan,
    COUNT(o.id)                     AS jumlah_pesanan,
    SUM(o.grand_total)              AS total_belanja,
    ROUND(AVG(o.grand_total), 0)    AS rata_rata_per_pesanan
FROM customers c
JOIN orders o ON o.customer_id = c.id
GROUP BY c.id, c.name
ORDER BY total_belanja DESC, jumlah_pesanan DESC;


-- ------------------------------------------------------------
-- 3. Tagihan yang belum lunas
--    Pesanan mana yang belum dibayar penuh, dan berapa sisanya?
--    (JOIN + kondisi WHERE, tanpa agregasi)
-- ------------------------------------------------------------
SELECT
    o.code                          AS kode_pesanan,
    c.name                          AS pelanggan,
    c.phone_number                  AS telepon,
    o.grand_total                   AS total_tagihan,
    o.paid_amount                   AS sudah_dibayar,
    o.grand_total - o.paid_amount   AS sisa_tagihan,
    o.estimated_done_at             AS estimasi_selesai
FROM orders o
JOIN customers c ON c.id = o.customer_id
WHERE o.paid_amount < o.grand_total
ORDER BY sisa_tagihan DESC;


-- ------------------------------------------------------------
-- 4. Perbandingan layanan Reguler dan Express
--    Seberapa besar kontribusi tiap jenis layanan?
--    (JOIN + COUNT + SUM + GROUP BY)
-- ------------------------------------------------------------
SELECT
    s.type                          AS tipe,
    COUNT(*)                        AS jumlah_item_layanan,
    COUNT(DISTINCT od.order_id)     AS jumlah_pesanan,
    SUM(od.subtotal)                AS pendapatan
FROM order_details od
JOIN services s ON s.id = od.service_id
GROUP BY s.type
ORDER BY pendapatan DESC;


-- ------------------------------------------------------------
-- 5. Omzet harian
--    Berapa pesanan dan pendapatan bersih (setelah diskon) per hari?
--    (tanpa JOIN: GROUP BY tanggal + SUM + HAVING, hanya hari dengan omzet > 50.000)
-- ------------------------------------------------------------
SELECT
    DATE(o.`datetime`)              AS tanggal,
    COUNT(*)                        AS jumlah_pesanan,
    SUM(o.discount)                 AS total_diskon,
    SUM(o.grand_total)              AS omzet_bersih
FROM orders o
GROUP BY DATE(o.`datetime`)
HAVING SUM(o.grand_total) > 50000
ORDER BY tanggal;
