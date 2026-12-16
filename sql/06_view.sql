USE IhaMarmara_Envanter_Final19;
GO
CREATE OR ALTER VIEW dbo.vw_KullanilabilirStok
AS
SELECT b.id AS BakiyeId, i.item_code AS Kod, i.name AS Malzeme,
       a.code AS Hesap, l.code AS Konum, u.symbol AS Birim,
       b.quantity AS Stok, b.reserved_quantity AS Ayrilan,
       b.quantity-b.reserved_quantity AS Kullanilabilir
FROM dbo.inventory_stock_balances AS b
JOIN dbo.inventory_catalog_items AS i ON i.id=b.catalog_item_id
JOIN dbo.inventory_accounts AS a ON a.id=b.account_id
JOIN dbo.inventory_locations AS l ON l.id=b.location_id
JOIN dbo.inventory_units AS u ON u.id=i.base_unit_id;
GO
SELECT * FROM dbo.vw_KullanilabilirStok ORDER BY BakiyeId;
GO
