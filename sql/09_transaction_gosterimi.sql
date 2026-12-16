USE IhaMarmara_Envanter_Final19;
GO
-- Önce kaynak 15, hedef 5 motordur; 2 adet aktarılır.
EXEC dbo.usp_StokTransfer
    @KaynakBakiyeId=1,@HedefBakiyeId=5,
    @Miktar=2,@BelgeNo=N'FINAL-TR-001';
SELECT BakiyeId,Kod,Hesap,Stok,Ayrilan,Kullanilabilir
FROM dbo.vw_KullanilabilirStok WHERE BakiyeId IN(1,5)
ORDER BY BakiyeId;
-- Yetersiz stok: işlem geri alınır; iki bakiye ve belge sayısı korunur.
BEGIN TRY
    EXEC dbo.usp_StokTransfer 1,5,999,N'FINAL-HATA-001';
END TRY
BEGIN CATCH
    SELECT ERROR_NUMBER() AS HataNo,ERROR_MESSAGE() AS Aciklama;
END CATCH;
SELECT BakiyeId,Kod,Hesap,Stok,Ayrilan,Kullanilabilir
FROM dbo.vw_KullanilabilirStok WHERE BakiyeId IN(1,5)
ORDER BY BakiyeId;
SELECT COUNT(*) AS HataliBelgeSayisi FROM dbo.inventory_stock_movements
WHERE document_no=N'FINAL-HATA-001';
GO
