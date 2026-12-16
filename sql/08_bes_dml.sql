USE IhaMarmara_Envanter_Final19;
GO
SET XACT_ABORT ON;
BEGIN TRANSACTION;
-- D1 / Geçici ölçü birimi ekleme
INSERT dbo.inventory_units(id,code,name,symbol)
OUTPUT inserted.id,inserted.code,inserted.name
VALUES(900,N'DEMO_FINAL',N'Final deneme birimi',N'dnm');

-- D2 / Geçici kategori ekleme
INSERT dbo.inventory_categories(id,parent_id,code,name)
OUTPUT inserted.id,inserted.code,inserted.name
VALUES(900,1,N'DEMO_FINAL',N'Final deneme kategorisi');

-- D3 / Birim adını güncelleme
UPDATE dbo.inventory_units SET name=N'Güncellenen deneme birimi'
OUTPUT deleted.name AS EskiAd,inserted.name AS YeniAd
WHERE id=900 AND code=N'DEMO_FINAL';

-- D4 / Geçici kategoriyi silme
DELETE dbo.inventory_categories
OUTPUT deleted.id,deleted.code,deleted.name
WHERE id=900 AND code=N'DEMO_FINAL';

-- D5 / Geçici ölçü birimini silme
DELETE dbo.inventory_units
OUTPUT deleted.id,deleted.code,deleted.name
WHERE id=900 AND code=N'DEMO_FINAL';
COMMIT;
GO
