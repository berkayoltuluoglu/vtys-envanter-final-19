-- Envanter Yönetim Sistemi / Berkay Kerem Oltuluoğlu / 170524010
-- SQL Server / Final / Grup 19
-- 01 -> 02 -> 03 -> 04 sırasıyla çalıştırın.

-- DDL01 / Veritabanının oluşturulması
CREATE DATABASE IhaMarmara_Envanter_Final19;
GO

USE IhaMarmara_Envanter_Final19;
GO

-- Çıktı doğrulaması
SELECT name AS Veritabani, state_desc AS Durum FROM sys.databases WHERE name = N'IhaMarmara_Envanter_Final19';
GO

-- DDL02 / Üye bilgilerinin oluşturulması
CREATE TABLE dbo.app_users (
    id INT NOT NULL CONSTRAINT PK_app_users PRIMARY KEY,
    display_name NVARCHAR(255) NOT NULL,
    email NVARCHAR(255) NOT NULL,
    role NVARCHAR(30) NOT NULL,
    CONSTRAINT UQ_app_users_email UNIQUE (email),
    CONSTRAINT CK_app_users_role CHECK
      (role IN (N'ROLE_USER', N'ROLE_ADMIN', N'ROLE_CAPTAIN'))
);
GO

-- Çıktı doğrulaması
SELECT c.name AS Sutun, TYPE_NAME(c.user_type_id) AS Tip,
 CASE WHEN TYPE_NAME(c.user_type_id) = 'nvarchar'
      THEN c.max_length / 2 ELSE NULL END AS Uzunluk,
 c.is_nullable AS NullOlabilir
FROM sys.columns AS c
WHERE c.object_id = OBJECT_ID(N'dbo.app_users') 
ORDER BY c.column_id;
GO

-- DDL03 / Takım tablosunun oluşturulması
CREATE TABLE dbo.teams (
    id INT NOT NULL CONSTRAINT PK_teams PRIMARY KEY,
    name NVARCHAR(150) NOT NULL,
    is_active BIT NOT NULL
      CONSTRAINT DF_teams_is_active DEFAULT (1)
);
GO

-- Çıktı doğrulaması
SELECT c.name AS Sutun, TYPE_NAME(c.user_type_id) AS Tip,
 CASE WHEN TYPE_NAME(c.user_type_id) = 'nvarchar'
      THEN c.max_length / 2 ELSE NULL END AS Uzunluk,
 c.is_nullable AS NullOlabilir
FROM sys.columns AS c
WHERE c.object_id = OBJECT_ID(N'dbo.teams') 
ORDER BY c.column_id;
GO

-- DDL04 / Üye–takım ilişkisinin oluşturulması
CREATE TABLE dbo.team_assignments (
    id INT NOT NULL CONSTRAINT PK_team_assignments PRIMARY KEY,
    team_id INT NOT NULL,
    user_id INT NOT NULL,
    responsibility NVARCHAR(500) NOT NULL,
    CONSTRAINT FK_assignment_team FOREIGN KEY (team_id)
      REFERENCES dbo.teams(id),
    CONSTRAINT FK_assignment_user FOREIGN KEY (user_id)
      REFERENCES dbo.app_users(id),
    CONSTRAINT UQ_assignment_team_user UNIQUE (team_id, user_id)
);
GO

-- Çıktı doğrulaması
SELECT c.name AS Sutun, TYPE_NAME(c.user_type_id) AS Tip,
 CASE WHEN TYPE_NAME(c.user_type_id) = 'nvarchar'
      THEN c.max_length / 2 ELSE NULL END AS Uzunluk,
 c.is_nullable AS NullOlabilir
FROM sys.columns AS c
WHERE c.object_id = OBJECT_ID(N'dbo.team_assignments') 
ORDER BY c.column_id;
GO

-- DDL05 / Birim sözlüğünün oluşturulması
CREATE TABLE dbo.inventory_units (
    id INT NOT NULL CONSTRAINT PK_inventory_units PRIMARY KEY,
    code NVARCHAR(40) NOT NULL,
    name NVARCHAR(100) NOT NULL,
    symbol NVARCHAR(20) NOT NULL,
    CONSTRAINT UQ_inventory_units_code UNIQUE (code)
);
GO

-- Çıktı doğrulaması
SELECT c.name AS Sutun, TYPE_NAME(c.user_type_id) AS Tip,
 CASE WHEN TYPE_NAME(c.user_type_id) = 'nvarchar'
      THEN c.max_length / 2 ELSE NULL END AS Uzunluk,
 c.is_nullable AS NullOlabilir
FROM sys.columns AS c
WHERE c.object_id = OBJECT_ID(N'dbo.inventory_units') 
ORDER BY c.column_id;
GO

-- DDL06 / Kategori ağacının oluşturulması
CREATE TABLE dbo.inventory_categories (
    id INT NOT NULL CONSTRAINT PK_inventory_categories PRIMARY KEY,
    parent_id INT NULL,
    code NVARCHAR(80) NOT NULL,
    name NVARCHAR(150) NOT NULL,
    CONSTRAINT UQ_inventory_categories_code UNIQUE (code),
    CONSTRAINT FK_category_parent FOREIGN KEY (parent_id)
      REFERENCES dbo.inventory_categories(id),
    CONSTRAINT CK_category_parent CHECK
      (parent_id IS NULL OR parent_id <> id)
);
GO

-- Çıktı doğrulaması
SELECT c.name AS Sutun, TYPE_NAME(c.user_type_id) AS Tip,
 CASE WHEN TYPE_NAME(c.user_type_id) = 'nvarchar'
      THEN c.max_length / 2 ELSE NULL END AS Uzunluk,
 c.is_nullable AS NullOlabilir
FROM sys.columns AS c
WHERE c.object_id = OBJECT_ID(N'dbo.inventory_categories') 
ORDER BY c.column_id;
GO

-- DDL07 / Envanter hesaplarının oluşturulması
CREATE TABLE dbo.inventory_accounts (
    id INT NOT NULL CONSTRAINT PK_inventory_accounts PRIMARY KEY,
    code NVARCHAR(100) NOT NULL,
    name NVARCHAR(180) NOT NULL,
    account_type NVARCHAR(20) NOT NULL,
    team_id INT NULL,
    CONSTRAINT UQ_inventory_accounts_code UNIQUE (code),
    CONSTRAINT FK_account_team FOREIGN KEY (team_id)
      REFERENCES dbo.teams(id),
    CONSTRAINT CK_account_type_team CHECK (
      (account_type = N'CLUB' AND team_id IS NULL) OR
      (account_type = N'TEAM' AND team_id IS NOT NULL))
);
GO

-- Çıktı doğrulaması
SELECT c.name AS Sutun, TYPE_NAME(c.user_type_id) AS Tip,
 CASE WHEN TYPE_NAME(c.user_type_id) = 'nvarchar'
      THEN c.max_length / 2 ELSE NULL END AS Uzunluk,
 c.is_nullable AS NullOlabilir
FROM sys.columns AS c
WHERE c.object_id = OBJECT_ID(N'dbo.inventory_accounts') 
ORDER BY c.column_id;
GO

-- DDL08 / Malzeme kartlarının oluşturulması
CREATE TABLE dbo.inventory_catalog_items (
    id INT NOT NULL CONSTRAINT PK_inventory_catalog_items PRIMARY KEY,
    item_code NVARCHAR(100) NOT NULL,
    name NVARCHAR(220) NOT NULL,
    category_id INT NOT NULL,
    base_unit_id INT NOT NULL,
    minimum_stock DECIMAL(18,3) NOT NULL
      CONSTRAINT DF_catalog_minimum DEFAULT (0),
    CONSTRAINT UQ_catalog_item_code UNIQUE (item_code),
    CONSTRAINT FK_catalog_category FOREIGN KEY (category_id)
      REFERENCES dbo.inventory_categories(id),
    CONSTRAINT FK_catalog_unit FOREIGN KEY (base_unit_id)
      REFERENCES dbo.inventory_units(id),
    CONSTRAINT CK_catalog_minimum CHECK (minimum_stock >= 0)
);
GO

-- Çıktı doğrulaması
SELECT c.name AS Sutun, TYPE_NAME(c.user_type_id) AS Tip,
 CASE WHEN TYPE_NAME(c.user_type_id) = 'nvarchar'
      THEN c.max_length / 2 ELSE NULL END AS Uzunluk,
 c.is_nullable AS NullOlabilir
FROM sys.columns AS c
WHERE c.object_id = OBJECT_ID(N'dbo.inventory_catalog_items') 
ORDER BY c.column_id;
GO

-- DDL09 / Konum ağacının oluşturulması
CREATE TABLE dbo.inventory_locations (
    id INT NOT NULL CONSTRAINT PK_inventory_locations PRIMARY KEY,
    parent_id INT NULL,
    code NVARCHAR(100) NOT NULL,
    name NVARCHAR(180) NOT NULL,
    barcode NVARCHAR(64) NOT NULL,
    CONSTRAINT UQ_location_code UNIQUE (code),
    CONSTRAINT UQ_location_barcode UNIQUE (barcode),
    CONSTRAINT FK_location_parent FOREIGN KEY (parent_id)
      REFERENCES dbo.inventory_locations(id),
    CONSTRAINT CK_location_parent CHECK
      (parent_id IS NULL OR parent_id <> id)
);
GO

-- Çıktı doğrulaması
SELECT c.name AS Sutun, TYPE_NAME(c.user_type_id) AS Tip,
 CASE WHEN TYPE_NAME(c.user_type_id) = 'nvarchar'
      THEN c.max_length / 2 ELSE NULL END AS Uzunluk,
 c.is_nullable AS NullOlabilir
FROM sys.columns AS c
WHERE c.object_id = OBJECT_ID(N'dbo.inventory_locations') 
ORDER BY c.column_id;
GO

-- DDL10 / Stok bakiyelerinin oluşturulması
CREATE TABLE dbo.inventory_stock_balances (
    id INT NOT NULL CONSTRAINT PK_inventory_stock_balances PRIMARY KEY,
    catalog_item_id INT NOT NULL,
    account_id INT NOT NULL,
    location_id INT NOT NULL,
    quantity DECIMAL(18,3) NOT NULL,
    reserved_quantity DECIMAL(18,3) NOT NULL
      CONSTRAINT DF_balance_reserved DEFAULT (0),
    CONSTRAINT FK_balance_item FOREIGN KEY (catalog_item_id)
      REFERENCES dbo.inventory_catalog_items(id),
    CONSTRAINT FK_balance_account FOREIGN KEY (account_id)
      REFERENCES dbo.inventory_accounts(id),
    CONSTRAINT FK_balance_location FOREIGN KEY (location_id)
      REFERENCES dbo.inventory_locations(id),
    CONSTRAINT UQ_balance_slot UNIQUE
      (catalog_item_id, account_id, location_id),
    CONSTRAINT CK_balance_quantity CHECK (quantity >= 0),
    CONSTRAINT CK_balance_reserved CHECK
      (reserved_quantity >= 0 AND reserved_quantity <= quantity)
);
GO

-- Çıktı doğrulaması
SELECT c.name AS Sutun, TYPE_NAME(c.user_type_id) AS Tip,
 CASE WHEN TYPE_NAME(c.user_type_id) = 'nvarchar'
      THEN c.max_length / 2 ELSE NULL END AS Uzunluk,
 c.is_nullable AS NullOlabilir
FROM sys.columns AS c
WHERE c.object_id = OBJECT_ID(N'dbo.inventory_stock_balances') 
ORDER BY c.column_id;
GO

-- DDL11 / Stok hareketi başlığının oluşturulması
CREATE TABLE dbo.inventory_stock_movements (
    id INT NOT NULL CONSTRAINT PK_inventory_stock_movements PRIMARY KEY,
    document_no NVARCHAR(60) NOT NULL,
    movement_type NVARCHAR(30) NOT NULL,
    source_account_id INT NULL,
    target_account_id INT NULL,
    source_location_id INT NULL,
    target_location_id INT NULL,
    occurred_at DATETIME2(0) NOT NULL,
    CONSTRAINT UQ_movement_document UNIQUE (document_no),
    CONSTRAINT FK_movement_source_account FOREIGN KEY (source_account_id)
      REFERENCES dbo.inventory_accounts(id),
    CONSTRAINT FK_movement_target_account FOREIGN KEY (target_account_id)
      REFERENCES dbo.inventory_accounts(id),
    CONSTRAINT FK_movement_source_location FOREIGN KEY (source_location_id)
      REFERENCES dbo.inventory_locations(id),
    CONSTRAINT FK_movement_target_location FOREIGN KEY (target_location_id)
      REFERENCES dbo.inventory_locations(id),
    CONSTRAINT CK_movement_type CHECK
      (movement_type IN (N'OPENING_BALANCE', N'TRANSFER')),
    CONSTRAINT CK_movement_endpoint CHECK
      (source_account_id IS NOT NULL OR target_account_id IS NOT NULL),
    CONSTRAINT CK_movement_source CHECK
      (source_location_id IS NULL OR source_account_id IS NOT NULL),
    CONSTRAINT CK_movement_target CHECK
      (target_location_id IS NULL OR target_account_id IS NOT NULL)
);
GO

-- Çıktı doğrulaması
SELECT c.name AS Sutun, TYPE_NAME(c.user_type_id) AS Tip,
 CASE WHEN TYPE_NAME(c.user_type_id) = 'nvarchar'
      THEN c.max_length / 2 ELSE NULL END AS Uzunluk,
 c.is_nullable AS NullOlabilir
FROM sys.columns AS c
WHERE c.object_id = OBJECT_ID(N'dbo.inventory_stock_movements') 
ORDER BY c.column_id;
GO

-- DDL12 / Stok hareketi satırlarının oluşturulması
CREATE TABLE dbo.inventory_stock_movement_lines (
    id INT NOT NULL CONSTRAINT PK_stock_movement_lines PRIMARY KEY,
    movement_id INT NOT NULL,
    line_no INT NOT NULL,
    catalog_item_id INT NOT NULL,
    quantity DECIMAL(18,3) NOT NULL,
    CONSTRAINT FK_line_movement FOREIGN KEY (movement_id)
      REFERENCES dbo.inventory_stock_movements(id),
    CONSTRAINT FK_line_item FOREIGN KEY (catalog_item_id)
      REFERENCES dbo.inventory_catalog_items(id),
    CONSTRAINT UQ_line_number UNIQUE (movement_id, line_no),
    CONSTRAINT CK_line_number CHECK (line_no > 0),
    CONSTRAINT CK_line_quantity CHECK (quantity > 0)
);
GO

-- Çıktı doğrulaması
SELECT c.name AS Sutun, TYPE_NAME(c.user_type_id) AS Tip,
 CASE WHEN TYPE_NAME(c.user_type_id) = 'nvarchar'
      THEN c.max_length / 2 ELSE NULL END AS Uzunluk,
 c.is_nullable AS NullOlabilir
FROM sys.columns AS c
WHERE c.object_id = OBJECT_ID(N'dbo.inventory_stock_movement_lines') 
ORDER BY c.column_id;
GO

-- DDL13 / Malzeme ağacı düğümlerinin oluşturulması
CREATE TABLE dbo.inventory_item_nodes (
    id INT NOT NULL CONSTRAINT PK_item_nodes PRIMARY KEY,
    node_code NVARCHAR(60) NOT NULL,
    parent_node_id INT NULL,
    catalog_item_id INT NOT NULL,
    quantity_per_parent DECIMAL(18,3) NOT NULL,
    CONSTRAINT UQ_item_node_code UNIQUE (node_code),
    CONSTRAINT FK_item_node_parent FOREIGN KEY (parent_node_id)
      REFERENCES dbo.inventory_item_nodes(id),
    CONSTRAINT FK_item_node_catalog FOREIGN KEY (catalog_item_id)
      REFERENCES dbo.inventory_catalog_items(id),
    CONSTRAINT CK_item_node_not_self CHECK
      (parent_node_id IS NULL OR parent_node_id <> id),
    CONSTRAINT CK_item_node_quantity CHECK (quantity_per_parent > 0),
    CONSTRAINT CK_item_node_root_quantity CHECK
      (parent_node_id IS NOT NULL OR quantity_per_parent = 1)
);
GO

-- Çıktı doğrulaması
SELECT c.name AS Sutun, TYPE_NAME(c.user_type_id) AS Tip,
 CASE WHEN TYPE_NAME(c.user_type_id) = 'nvarchar'
      THEN c.max_length / 2 ELSE NULL END AS Uzunluk,
 CONVERT(INT, c.is_nullable) AS NullOlabilir
FROM sys.columns AS c
WHERE c.object_id = OBJECT_ID(N'dbo.inventory_item_nodes')
ORDER BY c.column_id;
GO

-- DDL14 / Teknik özellik tablosunun oluşturulması
CREATE TABLE dbo.inventory_technical_specs (
    catalog_item_id INT NOT NULL CONSTRAINT PK_technical_specs PRIMARY KEY,
    voltage_v DECIMAL(12,3) NULL,
    current_a DECIMAL(12,3) NULL,
    power_w DECIMAL(12,3) NULL,
    mass_g DECIMAL(12,3) NULL,
    resistance_ohm DECIMAL(15,3) NULL,
    capacitance_uf DECIMAL(15,3) NULL,
    CONSTRAINT FK_specs_item FOREIGN KEY (catalog_item_id)
      REFERENCES dbo.inventory_catalog_items(id),
    CONSTRAINT CK_specs_voltage CHECK (voltage_v > 0),
    CONSTRAINT CK_specs_current CHECK (current_a >= 0),
    CONSTRAINT CK_specs_power CHECK (power_w > 0),
    CONSTRAINT CK_specs_mass CHECK (mass_g > 0),
    CONSTRAINT CK_specs_resistance CHECK (resistance_ohm >= 0),
    CONSTRAINT CK_specs_capacitance CHECK (capacitance_uf > 0),
    CONSTRAINT CK_specs_not_empty CHECK (
      voltage_v IS NOT NULL OR current_a IS NOT NULL OR
      power_w IS NOT NULL OR mass_g IS NOT NULL OR
      resistance_ohm IS NOT NULL OR capacitance_uf IS NOT NULL)
);
GO

-- Çıktı doğrulaması
SELECT c.name AS Sutun, TYPE_NAME(c.user_type_id) AS Tip,
 CASE WHEN TYPE_NAME(c.user_type_id) = 'nvarchar'
      THEN c.max_length / 2 ELSE NULL END AS Uzunluk,
 CONVERT(INT, c.is_nullable) AS NullOlabilir
FROM sys.columns AS c
WHERE c.object_id = OBJECT_ID(N'dbo.inventory_technical_specs')
ORDER BY c.column_id;
GO

-- DDL15 / Malzeme ağacında döngü engelleyen tetikleyici
CREATE TRIGGER dbo.TR_item_nodes_no_cycle
ON dbo.inventory_item_nodes AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @Dongu INT;
    ;WITH Ata AS (
        SELECT id, parent_node_id AS ata_id,
          CAST('/' + CAST(id AS VARCHAR(11)) + '/' AS VARCHAR(MAX)) AS yol,
          0 AS dongu FROM inserted
        UNION ALL
        SELECT a.id, n.parent_node_id,
          CAST(a.yol + CAST(n.id AS VARCHAR(11)) + '/' AS VARCHAR(MAX)),
          CASE WHEN CHARINDEX('/' + CAST(n.id AS VARCHAR(11)) + '/',
                              a.yol) > 0 THEN 1 ELSE 0 END
        FROM Ata a JOIN dbo.inventory_item_nodes n ON n.id = a.ata_id
        WHERE a.dongu = 0
    )
    SELECT @Dongu = MAX(dongu) FROM Ata OPTION (MAXRECURSION 0);
    IF @Dongu = 1
        THROW 50001, N'Malzeme agacinda dongu olusturulamaz.', 1;
END;
GO

-- Çıktı doğrulaması
SELECT name AS Tetikleyici, is_disabled AS DevreDisi FROM sys.triggers WHERE name = N'TR_item_nodes_no_cycle';
GO

-- DDL16 / ALTER TABLE ile açıklama sütunu eklenmesi
ALTER TABLE dbo.inventory_catalog_items
ADD description NVARCHAR(500) NULL;
GO

-- Çıktı doğrulaması
SELECT c.name AS Sutun, TYPE_NAME(c.user_type_id) AS Tip,
 CASE WHEN TYPE_NAME(c.user_type_id) = 'nvarchar'
      THEN c.max_length / 2 ELSE NULL END AS Uzunluk,
 c.is_nullable AS NullOlabilir
FROM sys.columns AS c
WHERE c.object_id = OBJECT_ID(N'dbo.inventory_catalog_items') AND c.name = N'description'
ORDER BY c.column_id;
GO

-- DDL17 / ALTER COLUMN ile takım adı uzunluğunun artırılması
ALTER TABLE dbo.teams
ALTER COLUMN name NVARCHAR(180) NOT NULL;
GO

-- Çıktı doğrulaması
SELECT c.name AS Sutun, TYPE_NAME(c.user_type_id) AS Tip,
 CASE WHEN TYPE_NAME(c.user_type_id) = 'nvarchar'
      THEN c.max_length / 2 ELSE NULL END AS Uzunluk,
 c.is_nullable AS NullOlabilir
FROM sys.columns AS c
WHERE c.object_id = OBJECT_ID(N'dbo.teams') AND c.name = N'name'
ORDER BY c.column_id;
GO

-- DDL18 / Geçici aktarım tablosunun oluşturulması
CREATE TABLE dbo.inventory_import_staging (
    id INT NOT NULL CONSTRAINT PK_import_staging PRIMARY KEY,
    item_code NVARCHAR(100) NOT NULL,
    quantity DECIMAL(18,3) NOT NULL,
    CONSTRAINT CK_import_staging_quantity CHECK (quantity > 0)
);
GO

-- Çıktı doğrulaması
SELECT c.name AS Sutun, TYPE_NAME(c.user_type_id) AS Tip,
 CASE WHEN TYPE_NAME(c.user_type_id) = 'nvarchar'
      THEN c.max_length / 2 ELSE NULL END AS Uzunluk,
 c.is_nullable AS NullOlabilir
FROM sys.columns AS c
WHERE c.object_id = OBJECT_ID(N'dbo.inventory_import_staging') 
ORDER BY c.column_id;
GO
