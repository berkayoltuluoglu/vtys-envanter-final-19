USE IhaMarmara_Envanter_Final19;
GO

-- S1 / Stoğu bulunan malzemelerin toplam ve kullanılabilir miktarı
SELECT i.item_code AS Kod, i.name AS Malzeme,
       c.name AS Kategori, u.symbol AS Birim,
       COUNT(b.id) AS StokYuvasi,
       COALESCE(SUM(b.quantity),0) AS ToplamStok,
       COALESCE(SUM(b.reserved_quantity),0) AS Ayrilan,
       COALESCE(SUM(b.quantity-b.reserved_quantity),0) AS Kullanilabilir
FROM dbo.inventory_catalog_items AS i
JOIN dbo.inventory_categories AS c ON c.id=i.category_id
JOIN dbo.inventory_units AS u ON u.id=i.base_unit_id
JOIN dbo.inventory_stock_balances AS b ON b.catalog_item_id=i.id
GROUP BY i.item_code,i.name,c.name,u.symbol
HAVING SUM(b.quantity)>0
ORDER BY i.item_code;
GO

-- S2 / Hesap ve birim bazında stok dağılımı
SELECT a.code AS Hesap,
       COALESCE(t.name,N'Kulüp ortak') AS Takim,
       u.symbol AS Birim,
       COUNT(DISTINCT i.id) AS MalzemeCesidi,
       SUM(b.quantity) AS ToplamStok,
       SUM(b.quantity-b.reserved_quantity) AS Kullanilabilir
FROM dbo.inventory_accounts AS a
LEFT JOIN dbo.teams AS t ON t.id=a.team_id
JOIN dbo.inventory_stock_balances AS b ON b.account_id=a.id
JOIN dbo.inventory_catalog_items AS i ON i.id=b.catalog_item_id
JOIN dbo.inventory_units AS u ON u.id=i.base_unit_id
GROUP BY a.code,t.name,u.symbol
HAVING SUM(b.quantity)>0
ORDER BY a.code,u.symbol;
GO

-- S3 / Birden fazla üyesi olan takımlar
SELECT t.name AS Takim,
       COUNT(DISTINCT u.id) AS UyeSayisi,
       SUM(CASE WHEN ta.responsibility=N'Yazılım'
                THEN 1 ELSE 0 END) AS YazilimSorumlusu
FROM dbo.teams AS t
JOIN dbo.team_assignments AS ta ON ta.team_id=t.id
JOIN dbo.app_users AS u ON u.id=ta.user_id
WHERE t.is_active=1
GROUP BY t.id,t.name
HAVING COUNT(DISTINCT u.id)>=2
ORDER BY t.name;
GO

-- S4 / Takımlara yapılan transferlerin malzeme özeti
SELECT a.code AS HedefHesap, i.item_code AS Kod,
       i.name AS Malzeme, u.symbol AS Birim,
       COUNT(DISTINCT m.id) AS TransferBelgesi,
       SUM(ml.quantity) AS AktarilanMiktar
FROM dbo.inventory_stock_movements AS m
JOIN dbo.inventory_stock_movement_lines AS ml ON ml.movement_id=m.id
JOIN dbo.inventory_catalog_items AS i ON i.id=ml.catalog_item_id
JOIN dbo.inventory_units AS u ON u.id=i.base_unit_id
JOIN dbo.inventory_accounts AS a ON a.id=m.target_account_id
WHERE m.movement_type=N'TRANSFER' AND a.account_type=N'TEAM'
GROUP BY a.code,i.item_code,i.name,u.symbol
HAVING SUM(ml.quantity)>0
ORDER BY a.code,i.item_code;
GO

-- S5 / Minimum stok eşiğinin altındaki malzemeler
SELECT i.item_code AS Kod, i.name AS Malzeme,
       c.name AS Kategori, u.symbol AS Birim,
       i.minimum_stock AS AltEsik,
       COALESCE(SUM(b.quantity-b.reserved_quantity),0) AS Kullanilabilir,
       i.minimum_stock-
         COALESCE(SUM(b.quantity-b.reserved_quantity),0) AS Eksik
FROM dbo.inventory_catalog_items AS i
JOIN dbo.inventory_categories AS c ON c.id=i.category_id
JOIN dbo.inventory_units AS u ON u.id=i.base_unit_id
LEFT JOIN dbo.inventory_stock_balances AS b ON b.catalog_item_id=i.id
WHERE i.minimum_stock>0
GROUP BY i.item_code,i.name,c.name,u.symbol,i.minimum_stock
HAVING COALESCE(SUM(b.quantity-b.reserved_quantity),0)<i.minimum_stock
ORDER BY Eksik DESC,i.item_code;
GO
