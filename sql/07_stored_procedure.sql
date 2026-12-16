USE IhaMarmara_Envanter_Final19;
GO
IF OBJECT_ID(N'dbo.seq_FinalHareket',N'SO') IS NULL
    CREATE SEQUENCE dbo.seq_FinalHareket AS INT START WITH 10000 INCREMENT BY 1;
IF OBJECT_ID(N'dbo.seq_FinalSatir',N'SO') IS NULL
    CREATE SEQUENCE dbo.seq_FinalSatir AS INT START WITH 10000 INCREMENT BY 1;
GO
CREATE OR ALTER PROCEDURE dbo.usp_StokTransfer
    @KaynakBakiyeId INT,
    @HedefBakiyeId INT,
    @Miktar DECIMAL(18,3),
    @BelgeNo NVARCHAR(60)
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;
    -- Bu yordam kendi transaction'ini yönetir.
    IF @@TRANCOUNT<>0
        THROW 51000,N'Yordam açık transaction dışında çağrılmalıdır.',1;
    IF @Miktar IS NULL OR @Miktar<=0
        THROW 51001,N'Miktar sıfırdan büyük olmalıdır.',1;
    IF @KaynakBakiyeId IS NULL OR @HedefBakiyeId IS NULL
       OR @KaynakBakiyeId=@HedefBakiyeId
        THROW 51002,N'Farklı iki stok yuvası seçilmelidir.',1;
    IF @BelgeNo IS NULL OR LEN(LTRIM(RTRIM(@BelgeNo)))=0
        THROW 51003,N'Belge numarası zorunludur.',1;
    BEGIN TRY
        BEGIN TRANSACTION;
        DECLARE @KItem INT,@HItem INT,@KHesap INT,@HHesap INT,
                @KKonum INT,@HKonum INT,@Kullanilabilir DECIMAL(18,3),
                @Birim NVARCHAR(40),@HareketId INT,@SatirId INT,
                @KilitSonucu INT;
        -- Küçük ders uygulamasında transferleri sıraya alır.
        EXEC @KilitSonucu=sys.sp_getapplock
            @Resource=N'Final19_StokTransfer',@LockMode='Exclusive',
            @LockOwner='Transaction',@LockTimeout=5000;
        IF @KilitSonucu<0 THROW 51004,N'Transfer kilidi alınamadı.',1;
        SELECT @KItem=catalog_item_id,@KHesap=account_id,
               @KKonum=location_id,
               @Kullanilabilir=quantity-reserved_quantity
        FROM dbo.inventory_stock_balances WITH (UPDLOCK,HOLDLOCK)
        WHERE id=@KaynakBakiyeId;
        SELECT @HItem=catalog_item_id,@HHesap=account_id,
               @HKonum=location_id
        FROM dbo.inventory_stock_balances WITH (UPDLOCK,HOLDLOCK)
        WHERE id=@HedefBakiyeId;
        IF @KItem IS NULL OR @HItem IS NULL
            THROW 51005,N'Stok yuvası bulunamadı.',1;
        IF @KItem<>@HItem
            THROW 51006,N'İki yuva aynı malzemeye ait olmalıdır.',1;
        SELECT @Birim=u.code FROM dbo.inventory_catalog_items i
        JOIN dbo.inventory_units u ON u.id=i.base_unit_id WHERE i.id=@KItem;
        IF @Birim=N'ADET' AND @Miktar<>FLOOR(@Miktar)
            THROW 51007,N'Adet birimi kesirli aktarılamaz.',1;
        IF @Kullanilabilir<@Miktar
            THROW 51008,N'Kullanılabilir stok yetersiz.',1;
        UPDATE dbo.inventory_stock_balances SET quantity=quantity-@Miktar
        WHERE id=@KaynakBakiyeId AND quantity-reserved_quantity>=@Miktar;
        IF @@ROWCOUNT<>1 THROW 51008,N'Kullanılabilir stok yetersiz.',1;
        UPDATE dbo.inventory_stock_balances SET quantity=quantity+@Miktar
        WHERE id=@HedefBakiyeId;
        SET @HareketId=NEXT VALUE FOR dbo.seq_FinalHareket;
        SET @SatirId=NEXT VALUE FOR dbo.seq_FinalSatir;
        INSERT dbo.inventory_stock_movements
          (id,document_no,movement_type,source_account_id,
           target_account_id,source_location_id,target_location_id,occurred_at)
        VALUES (@HareketId,@BelgeNo,N'TRANSFER',@KHesap,
                @HHesap,@KKonum,@HKonum,SYSDATETIME());
        INSERT dbo.inventory_stock_movement_lines
          (id,movement_id,line_no,catalog_item_id,quantity)
        VALUES (@SatirId,@HareketId,1,@KItem,@Miktar);
        COMMIT TRANSACTION;
        SELECT @BelgeNo AS BelgeNo,@Miktar AS Aktarilan,
               N'COMMIT' AS Sonuc;
    END TRY
    BEGIN CATCH
        IF XACT_STATE()<>0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH;
END;
GO
