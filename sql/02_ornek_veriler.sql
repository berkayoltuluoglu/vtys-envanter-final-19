-- Envanter Yönetim Sistemi / Berkay Kerem Oltuluoğlu / 170524010
-- SQL Server / Final / Grup 19
-- 01 -> 02 -> 03 -> 04 sırasıyla çalıştırın.

USE IhaMarmara_Envanter_Final19;
GO

-- DML01 / Üye bilgilerinin örnek kayıtları
INSERT INTO dbo.app_users
    (id, display_name, email, role)
VALUES
    (1, N'Berkay Kerem Oltuluoğlu', N'berkay@example.org', N'ROLE_ADMIN'),
    (2, N'Deniz Yılmaz', N'deniz@example.org', N'ROLE_CAPTAIN'),
    (3, N'Ece Kaya', N'ece@example.org', N'ROLE_USER');
GO

-- Çıktı doğrulaması
SELECT * FROM dbo.app_users ORDER BY id;
GO

-- DML02 / Takım tablosunun örnek kayıtları
INSERT INTO dbo.teams
    (id, name)
VALUES
    (1, N'Sabit Kanat'),
    (2, N'Döner Kanat');
GO

-- Çıktı doğrulaması
SELECT * FROM dbo.teams ORDER BY id;
GO

-- DML03 / Üye–takım ilişkisinin örnek kayıtları
INSERT INTO dbo.team_assignments
    (id, team_id, user_id, responsibility)
VALUES
    (1, 1, 1, N'Yazılım'),
    (2, 2, 1, N'Yazılım'),
    (3, 1, 2, N'Takım kaptanı'),
    (4, 2, 3, N'Elektronik');
GO

-- Çıktı doğrulaması
SELECT * FROM dbo.team_assignments ORDER BY id;
GO

-- DML04 / Birim sözlüğünün örnek kayıtları
INSERT INTO dbo.inventory_units
    (id, code, name, symbol)
VALUES
    (1, N'ADET', N'Adet', N'adet'),
    (2, N'METRE', N'Metre', N'm'),
    (3, N'KILOGRAM', N'Kilogram', N'kg'),
    (99, N'GECICI', N'Geçici birim', N'test');
GO

-- Çıktı doğrulaması
SELECT * FROM dbo.inventory_units ORDER BY id;
GO

-- DML05 / Kategori ağacının örnek kayıtları
INSERT INTO dbo.inventory_categories
    (id, parent_id, code, name)
VALUES
    (1, NULL, N'STOK', N'Stok malzemeleri'),
    (2, 1, N'BILESEN', N'İHA bileşenleri'),
    (3, 1, N'KABLO', N'Kablo');
GO

-- Çıktı doğrulaması
SELECT * FROM dbo.inventory_categories ORDER BY id;
GO

-- DML06 / Envanter hesaplarının örnek kayıtları
INSERT INTO dbo.inventory_accounts
    (id, code, name, account_type, team_id)
VALUES
    (1, N'KULUP', N'Kulüp ortak envanteri', N'CLUB', NULL),
    (2, N'SK', N'Sabit Kanat stoğu', N'TEAM', 1);
GO

-- Çıktı doğrulaması
SELECT * FROM dbo.inventory_accounts ORDER BY id;
GO

-- DML07 / Malzeme kartlarının örnek kayıtları
INSERT INTO dbo.inventory_catalog_items
    (id, item_code, name, category_id, base_unit_id, minimum_stock)
VALUES
    (1, N'MTR-001', N'Fırçasız motor', 2, 1, 5),
    (2, N'PRV-001', N'Pervane', 2, 1, 20),
    (3, N'ESC-001', N'Hız kontrolcü', 2, 1, 3),
    (4, N'KBL-001', N'Silikon kablo', 3, 2, 10),
    (5, N'SYS-001', N'İHA platformu', 2, 1, 0),
    (6, N'SYS-002', N'Tahrik sistemi', 2, 1, 0),
    (7, N'SYS-003', N'Uçuş kontrol sistemi', 2, 1, 0),
    (8, N'KRT-001', N'Kontrol kartı', 2, 1, 1),
    (9, N'DRC-10K', N'Direnç 10 kOhm', 2, 1, 50);
GO

-- Çıktı doğrulaması
SELECT * FROM dbo.inventory_catalog_items ORDER BY id;
GO

-- DML08 / Konum ağacının örnek kayıtları
INSERT INTO dbo.inventory_locations
    (id, parent_id, code, name, barcode)
VALUES
    (1, NULL, N'ATOLYE', N'Atölye', N'LOC-001'),
    (2, 1, N'RAF-A', N'Raf A', N'LOC-002'),
    (3, 1, N'RAF-B', N'Raf B', N'LOC-003'),
    (4, 1, N'SK-DOLAP', N'Sabit Kanat dolabı', N'LOC-004');
GO

-- Çıktı doğrulaması
SELECT * FROM dbo.inventory_locations ORDER BY id;
GO

-- DML09 / Stok bakiyelerinin örnek kayıtları
INSERT INTO dbo.inventory_stock_balances
    (id, catalog_item_id, account_id, location_id, quantity, reserved_quantity)
VALUES
    (1, 1, 1, 2, 15, 2),
    (2, 2, 1, 2, 100, 10),
    (3, 3, 1, 2, 10, 0),
    (4, 4, 1, 3, 30, 0),
    (5, 1, 2, 4, 5, 0);
GO

-- Çıktı doğrulaması
SELECT * FROM dbo.inventory_stock_balances ORDER BY id;
GO

-- DML10 / Stok hareketi başlığının örnek kayıtları
INSERT INTO dbo.inventory_stock_movements
    (id, document_no, movement_type, source_account_id, target_account_id,
    source_location_id, target_location_id, occurred_at)
VALUES
    (1, N'AC-001', N'OPENING_BALANCE', NULL, 1, NULL, 2, '2026-11-25T10:00:00'),
    (2, N'AC-002', N'OPENING_BALANCE', NULL, 1, NULL, 3, '2026-11-25T10:10:00'),
    (3, N'TR-001', N'TRANSFER', 1, 2, 2, 4, '2026-11-26T14:00:00');
GO

-- Çıktı doğrulaması
SELECT * FROM dbo.inventory_stock_movements ORDER BY id;
GO

-- DML11 / Stok hareketi satırlarının örnek kayıtları
INSERT INTO dbo.inventory_stock_movement_lines
    (id, movement_id, line_no, catalog_item_id, quantity)
VALUES
    (1, 1, 1, 1, 20),
    (2, 1, 2, 2, 100),
    (3, 1, 3, 3, 10),
    (4, 2, 1, 4, 30),
    (5, 3, 1, 1, 5);
GO

-- Çıktı doğrulaması
SELECT * FROM dbo.inventory_stock_movement_lines ORDER BY id;
GO

-- DML12 / Ana sistemden bileşene malzeme ağacının kurulması
INSERT INTO dbo.inventory_item_nodes
    (id, node_code, parent_node_id, catalog_item_id, quantity_per_parent)
VALUES
    (1, N'N-IHA', NULL, 5, 1),
    (2, N'N-TAHRIK', 1, 6, 1),
    (3, N'N-MOTOR', 2, 1, 1),
    (4, N'N-ESC', 2, 3, 1),
    (5, N'N-UCUS', 1, 7, 1),
    (6, N'N-KART', 5, 8, 1),
    (7, N'N-DIRENC', 6, 9, 4),
    (8, N'N-PERVANE', 2, 2, 1);
GO

-- Çıktı doğrulaması
SELECT * FROM dbo.inventory_item_nodes ORDER BY id;
GO

-- DML13 / Malzemelerin teknik özelliklerinin eklenmesi
INSERT INTO dbo.inventory_technical_specs
    (catalog_item_id, voltage_v, current_a, power_w,
     mass_g, resistance_ohm, capacitance_uf)
VALUES
    (1, 14.8, NULL, 250, 28, NULL, NULL),
    (3, 14.8, 30, NULL, 10, NULL, NULL),
    (8, 5, 0.5, NULL, 12, NULL, NULL),
    (9, NULL, NULL, 0.25, 0.2, 10000, NULL);
GO

-- Çıktı doğrulaması
SELECT * FROM dbo.inventory_technical_specs ORDER BY catalog_item_id;
GO

-- DML14 / Hazırlık tablosuna aktarım satırlarının eklenmesi
INSERT INTO dbo.inventory_import_staging (id, item_code, quantity)
VALUES (1, N'MTR-001', 2), (2, N'PRV-001', 4);
GO

-- Çıktı doğrulaması
SELECT * FROM dbo.inventory_import_staging ORDER BY id;
GO
