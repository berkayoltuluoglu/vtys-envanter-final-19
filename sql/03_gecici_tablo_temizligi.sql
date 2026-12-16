-- Envanter Yönetim Sistemi / Berkay Kerem Oltuluoğlu / 170524010
-- SQL Server / Final / Grup 19
-- 01 -> 02 -> 03 -> 04 sırasıyla çalıştırın.

USE IhaMarmara_Envanter_Final19;
GO

-- DDL19 / TRUNCATE TABLE ile aktarım satırlarının temizlenmesi
DECLARE @Once INT = (
    SELECT COUNT(*) FROM dbo.inventory_import_staging
);
TRUNCATE TABLE dbo.inventory_import_staging;
SELECT @Once AS OncekiKayit, COUNT(*) AS SonrakiKayit
FROM dbo.inventory_import_staging;
GO

-- DDL20 / DROP TABLE ile yardımcı tablonun kaldırılması
DROP TABLE dbo.inventory_import_staging;
SELECT CASE WHEN OBJECT_ID(
    N'dbo.inventory_import_staging', N'U'
) IS NULL THEN 0 ELSE 1 END AS TabloMevcut;
GO
