-- Envanter Yönetim Sistemi / Berkay Kerem Oltuluoğlu / 170524010
-- SQL Server / Final / Grup 19
-- 01 -> 02 -> 03 -> 04 sırasıyla çalıştırın.

USE IhaMarmara_Envanter_Final19;
GO

-- DML15 / WHERE ve ORDER BY ile malzemelerin süzülmesi
SELECT item_code, name, minimum_stock
FROM dbo.inventory_catalog_items
WHERE minimum_stock >= 5
ORDER BY minimum_stock DESC, item_code ASC;
GO

-- DML16 / DISTINCT ile kullanılan birimlerin listelenmesi
SELECT DISTINCT base_unit_id
FROM dbo.inventory_catalog_items
ORDER BY base_unit_id;
GO

-- DML17 / JOIN ile kullanılabilir stok raporu
SELECT i.item_code, a.code AS Hesap, l.code AS Konum,
       b.quantity AS Stok, b.reserved_quantity AS Ayrilan,
       b.quantity - b.reserved_quantity AS Kullanilabilir,
       u.symbol AS Birim
FROM dbo.inventory_stock_balances AS b
JOIN dbo.inventory_catalog_items AS i ON i.id = b.catalog_item_id
JOIN dbo.inventory_accounts AS a ON a.id = b.account_id
JOIN dbo.inventory_locations AS l ON l.id = b.location_id
JOIN dbo.inventory_units AS u ON u.id = i.base_unit_id
ORDER BY i.item_code, a.code, l.code;
GO

-- DML18 / Özyinelemeli CTE ile malzeme ağacının sorgulanması
;WITH Agac AS (
    SELECT id, parent_node_id, catalog_item_id, quantity_per_parent,
           0 AS Derinlik, CAST('/001/' AS VARCHAR(200)) AS Yol
    FROM dbo.inventory_item_nodes WHERE id = 1
    UNION ALL
    SELECT n.id, n.parent_node_id, n.catalog_item_id, n.quantity_per_parent,
           a.Derinlik + 1,
           CAST(a.Yol + RIGHT('000' + CAST(n.id AS VARCHAR(3)), 3)
                + '/' AS VARCHAR(200))
    FROM dbo.inventory_item_nodes n JOIN Agac a ON n.parent_node_id = a.id
)
SELECT a.Derinlik, a.id AS Dugum, a.parent_node_id AS UstDugum,
       i.item_code AS Kod, i.name AS Malzeme,
       a.quantity_per_parent AS UstBasinaMiktar
FROM Agac a JOIN dbo.inventory_catalog_items i ON i.id = a.catalog_item_id
ORDER BY a.Yol OPTION (MAXRECURSION 100);
GO

-- DML19 / Elektronik bileşenin teknik özelliklerinin sorgulanması
SELECT i.item_code AS Kod, i.name AS Malzeme,
       s.resistance_ohm AS Direnc_Ohm, s.power_w AS Guc_W,
       s.mass_g AS Kutle_g
FROM dbo.inventory_catalog_items i
JOIN dbo.inventory_technical_specs s ON s.catalog_item_id = i.id
WHERE i.item_code = N'DRC-10K';
GO

-- DML20 / Üst düğüm seçimiyle doğrulanan bütünleşik malzeme kaydı
DECLARE @UstDugum INT = 6, @Stok DECIMAL(18,3) = 25;
BEGIN TRY
    BEGIN TRANSACTION;
    IF NOT EXISTS (SELECT 1 FROM dbo.inventory_item_nodes WHERE id=@UstDugum)
        THROW 50002, N'Ust dugum bulunamadi.', 1;
    IF @Stok < 0 OR @Stok <> FLOOR(@Stok)
        THROW 50003, N'Adet birimi icin stok negatif veya kesirli olamaz.', 1;
    INSERT dbo.inventory_catalog_items
        (id,item_code,name,category_id,base_unit_id,minimum_stock)
    VALUES (10,N'KND-1000',N'Kondansatör 1000 uF',2,1,5);
    INSERT dbo.inventory_technical_specs
        (catalog_item_id,voltage_v,capacitance_uf)
    VALUES (10,25,1000);
    INSERT dbo.inventory_item_nodes
        (id,node_code,parent_node_id,catalog_item_id,quantity_per_parent)
    VALUES (9,N'N-KONDANSATOR',@UstDugum,10,2);
    INSERT dbo.inventory_stock_movements
        (id,document_no,movement_type,target_account_id,
         target_location_id,occurred_at)
    VALUES (4,N'AC-003',N'OPENING_BALANCE',1,2,'2026-12-03T12:00:00');
    INSERT dbo.inventory_stock_movement_lines
        (id,movement_id,line_no,catalog_item_id,quantity)
    VALUES (6,4,1,10,@Stok);
    INSERT dbo.inventory_stock_balances
        (id,catalog_item_id,account_id,location_id,quantity,reserved_quantity)
    VALUES (6,10,1,2,@Stok,0);
    COMMIT;
END TRY
BEGIN CATCH
    IF XACT_STATE() <> 0 ROLLBACK;
    THROW;
END CATCH;
SELECT i.item_code AS Kod, n.parent_node_id AS UstDugum,
       b.quantity AS StokAdedi, s.voltage_v AS Gerilim_V,
       s.capacitance_uf AS Kapasite_uF
FROM dbo.inventory_catalog_items i
JOIN dbo.inventory_item_nodes n ON n.catalog_item_id=i.id
JOIN dbo.inventory_technical_specs s ON s.catalog_item_id=i.id
JOIN dbo.inventory_stock_balances b ON b.catalog_item_id=i.id
WHERE i.id=10;
GO

-- DML21 / WHERE koşuluyla alt stok eşiğinin güncellenmesi
UPDATE dbo.inventory_catalog_items
SET minimum_stock = 8
OUTPUT inserted.item_code,
       deleted.minimum_stock AS EskiEsik,
       inserted.minimum_stock AS YeniEsik
WHERE item_code = N'MTR-001';
GO

-- DML22 / WHERE koşuluyla geçici birimin silinmesi
DELETE FROM dbo.inventory_units
OUTPUT deleted.id, deleted.code, deleted.name
WHERE id = 99 AND code = N'GECICI';
SELECT COUNT(*) AS KalanGeciciKayit
FROM dbo.inventory_units
WHERE id = 99;
GO

-- DML23 / Geçersiz teknik özelliğin reddedilmesi
BEGIN TRY
    UPDATE dbo.inventory_technical_specs
    SET power_w = -2 WHERE catalog_item_id = 1;
END TRY
BEGIN CATCH
    SELECT ERROR_NUMBER() AS HataNo,
           N'Negatif teknik deger reddedildi' AS Sonuc;
END CATCH;
SELECT catalog_item_id AS Malzeme, power_w AS KorunanGuc_W
FROM dbo.inventory_technical_specs WHERE catalog_item_id = 1;
GO

-- DML24 / Döngülü malzeme bağlantısının reddedilmesi
BEGIN TRY
    UPDATE dbo.inventory_item_nodes
    SET parent_node_id = 7 WHERE id = 1;
END TRY
BEGIN CATCH
    SELECT ERROR_NUMBER() AS HataNo,
           N'Dongulu baglanti reddedildi' AS Sonuc;
END CATCH;
SELECT id AS Dugum, parent_node_id AS KorunanUstDugum
FROM dbo.inventory_item_nodes WHERE id = 1;
GO
