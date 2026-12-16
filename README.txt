İHA MARMARA — ENVANTER YÖNETİM SİSTEMİ / VTYS FİNAL / GRUP 19
Berkay Kerem Oltuluoğlu / 170524010 / Bireysel çalışma

DOSYALAR
- 170524010_BerkayKeremOltuluoglu_VTYS_ProjeFinalRaporu_19.pdf: teslim raporu.
- Aynı adlı .docx: verilen şablondan doldurulan düzenlenebilir rapor.
- sql/: 13 tablonun kurulumu, eğitim verileri, 5 ileri sorgu, 5 DML,
  View, Stored Procedure ve Transaction gösterimi; doğrulanmış .bak yedeği.
- uygulama/: ORM kullanmadan pymssql ile SQL Server'a bağlanan ders arayüzü.
- gorseller/: uygulamadan alınmış ekran görüntüleri; ER SVG/PDF ve .drawio.
- sonuclar/: gerçek SQL Server çıktıları, şema, test ve doğrulama kayıtları.
- kaynaklar/: önceki iki ara rapor ve öğretim elemanının DOCX belgeleri.
- Grup_19_Envanter_Sunumu.pptx ve .pdf dosyaları altı slayt içerir.
- SUNUM_NOTLARI.txt dosyasında beş dakikalık konuşmacı notları bulunur.

VERİTABANI KURULUMU (SQL Server 2016 SP1 ve üzeri; doğrulanan sürüm 2025)
Yeni, boş bir veritabanı kurulacaktır. Mevcut aynı adlı veritabanının üzerine
yazılmaz. Ana SQL dosyalarında belirtilen veritabanı: IhaMarmara_Envanter_Final19.

SQL istemcisinde sıra:
01_sema.sql -> 02_ornek_veriler.sql -> 03_gecici_tablo_temizligi.sql ->
04_ara_rapor_devami.sql -> 06_view.sql -> 07_stored_procedure.sql ->
08_bes_dml.sql -> 09_transaction_gosterimi.sql -> 05_bes_ileri_sorgu.sql.

09 numaralı dosya yalnızca bir kez çalıştırılır. FINAL-TR-001 belgesi zaten
varsa tekrar çalıştırmak UNIQUE hatası verir; yordam işlemi geri alır.
Rapor ve ekran görüntüleri bu sıranın sonundaki duruma aittir.
Dosyalar UTF-8 BOM içerir. GO, istemci batch ayırıcısıdır; T-SQL komutu değildir.

UYGULAMAYI ÇALIŞTIRMA
1. Python 3.10 veya üzeri ve erişilebilir SQL Server gerekir.
2. python3 -m venv .venv
3. .venv/bin/pip install -r uygulama/requirements.txt
4. uygulama/db.example.json dosyasını uygulama/db.local.json olarak kopyalayıp
   kendi SQL Server sunucu, port, kullanıcı ve parola bilgilerinizi yazın.
   Bu dosyayı GitHub'a yüklemeyin. Alternatif: VTYS_DB_CONFIG ortam değişkeni.
5. Henüz kurulmadıysa: .venv/bin/python araclar/kur.py
6. .venv/bin/python uygulama/app.py --port 8190
7. Tarayıcı: http://127.0.0.1:8190
Windows'ta .venv/bin/python yerine .venv\Scripts\python.exe kullanılır.

BU BİLGİSAYARDA HAZIR DEMO
Hazırlık oturumu boyunca uygulama http://127.0.0.1:8190 adresinde açıktır.
Geçici SQL Server verileri /tmp/vtys-sqlserver altında ve 14339 portundadır.
Mevcut 1433 portundaki SQL Server'a ve veritabanlarına dokunulmamıştır.
Özel bağlantı dosyası /tmp/vtys-final-db.json teslim ZIP'ine dahil değildir.
/tmp içeriği yeniden başlatmada kaybolabilir; kalıcı kurulum için yukarıdaki
adımları veya SQL yedeğini kullanın.

YEDEK
sql/iha_marmara_final19.bak: SQL Server 2025 yedeği. Eski SQL Server sürümüne
geri yüklenemez; eski sürümlerde SQL betiklerini kullanın. Yedekte rapordaki
son durum hazırdır; 09 dosyasını yedekten dönüşten sonra tekrar çalıştırmayın.
SHA-256: sql/yedek_sha256.txt. BACKUP CHECKSUM ve RESTORE VERIFYONLY başarılıdır.

SUNUM İÇİN
Haritada Raf A’yı seçin. Fırçasız motor satırında 11 adet kullanılabilir.
Ctrl + K ile malzeme veya konum arayın. SQL Raporları menüsünden S1–S5
sorgularını açın. Kritik stok uyarısı doğrudan S5 raporuna gider.
Bir motoru Raf A’dan Sabit Kanat dolabına aktarmak için Stok transferi
formuna miktar olarak 1, yeni belge numarası olarak SUNUM-TR-001 girin.
Başarılı transfer sonrasında sonuçların rapordakinden farklılaşması doğaldır.
Miktar alanına 999 girerek stokları değiştirmeden hata mesajını gösterebilirsiniz.

ÖRNEK VERİLER
Örnek kişi ve example.org adresleri eğitim verileridir. Canlı kullanıcı,
parola, oturum veya üretim veritabanı teslim paketine dahil edilmemiştir.
Kapsam, önceki iki ara raporla aynı ders modelidir; asıl web uygulamasının
tamamının SQL Server'a taşındığı iddia edilmez.

TESLİM
Son teslim: 16.12.2026 21:00 (Türkiye saati), Classroom.
ZIP adı: 170524010_BerkayKeremOltuluoglu_VTYS_Proje_19.zip
Herkese açık GitHub: https://github.com/berkayoltuluoglu/vtys-envanter-final-19
Classroom yüklemesi öğrenci tarafından ayrıca tamamlanmalıdır.
