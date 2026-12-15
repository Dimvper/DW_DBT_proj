BEGIN;
-- ===== UPDATES =====
-- 1) Product 5 (Rolamento 6204): price 4.90 -> 5.20
WITH old AS ( UPDATE dw.dim_product SET valid_to = '2025-03-31' WHERE product_id = 5 AND valid_to IS NULL RETURNING product_id, name, description)
INSERT INTO dw.dim_product(product_id, name, description, price_unit, valid_from)
SELECT product_id, name, description, 5.20, '2025-04-01' FROM old;

-- 2) Product 8 (Motor Elétrico 1kW): price 189.00 -> 199.00
WITH old AS ( UPDATE dw.dim_product SET valid_to = '2025-03-31' WHERE product_id = 8 AND valid_to IS NULL RETURNING product_id, name, description)
INSERT INTO dw.dim_product(product_id, name, description, price_unit, valid_from)
SELECT product_id, name, description, 199.00, '2025-04-01' FROM old;

-- 3) Client 2 (Maria Santos): moved Lisboa -> Sintra
WITH old AS ( UPDATE dw.dim_client SET valid_to = '2025-03-31' WHERE client_id = 2 AND valid_to IS NULL RETURNING client_id, name, nif)
INSERT INTO dw.dim_client(client_id, name, address, nif, valid_from)
SELECT client_id, name, 'Sintra', nif, '2025-04-01' FROM old;

-- ===== DELETES (soft) =====
-- 1) Product 10 (Bomba Hidráulica) discontinued
UPDATE dw.dim_product SET valid_to = '2025-03-31' WHERE product_id = 10 AND valid_to IS NULL;

-- 2) Client 7 (Rui Martins) no longer a client
UPDATE dw.dim_client SET valid_to = '2025-03-31' WHERE client_id = 7 AND valid_to IS NULL;

-- 3) Client 9 (Diogo Gomes) no longer a client
UPDATE dw.dim_client SET valid_to = '2025-03-31' WHERE client_id = 9 AND valid_to IS NULL;
COMMIT;
