# İHA Marmara · Envanter Yönetim Sistemi

Marmara Üniversitesi BLM3001 Veritabanı Yönetim Sistemleri, 2026–2027 Güz final projesi.

**Berkay Kerem Oltuluoğlu · 170524010 · Grup 19 · Bireysel çalışma**

Atölyedeki malzemeleri katalog, kategori, birim, sahiplik hesabı ve fiziksel konuma göre izleyen SQL Server projesidir. Malzeme ağacındaki üst başına ihtiyaç miktarı ile depodaki fiziksel stok ayrı tutulur. Ders arayüzü veriye `pymssql` üzerinden doğrudan ve parametreli SQL ile erişir.

![Atölye haritası ve konum stokları](gorseller/arayuz_ozet.png)

Haritada **Raf A** seçildiğinde 13 motorun 2’sinin ayrıldığı, 11’inin kullanılabilir olduğu görülür. **Ctrl + K** ile malzeme veya konum arayabilirsiniz. **SQL Raporları** menüsü beş sorguyu, **Giriş / Çıkış** menüsü stok hareketlerini gösterir. Kritik stok uyarısı eksik malzemeleri açar.

## Raporlar ve kaynaklar

- [Final raporu · PDF](170524010_BerkayKeremOltuluoglu_VTYS_ProjeFinalRaporu_19.pdf)
- [Final raporu · Düzenlenebilir DOCX](170524010_BerkayKeremOltuluoglu_VTYS_ProjeFinalRaporu_19.docx)
- [İki ara rapor ve verilen şablonlar](kaynaklar/)
- [SQL betikleri ve doğrulanmış yedek](sql/)
- [Uygulama kodları](uygulama/)
- [ER · Düzenlenebilir diagrams.net dosyası](gorseller/ER_duzenlenebilir.drawio)
- [ER · Tam vektör şema](gorseller/ER_tam_sema.pdf)
- [Gerçek SQL sonuçları ve doğrulama kayıtları](sonuclar/)
- [6 slaytlık PowerPoint ve konuşmacı notları](Grup_19_Envanter_Sunumu.pptx) · [PDF](Grup_19_Envanter_Sunumu.pdf)
- [Beş dakikalık anlatım](SUNUM_NOTLARI.txt)
- [Ayrıntılı kurulum ve kullanım](README.txt)

## Çalıştırma

Python 3.10+ ve erişilebilir bir SQL Server gerekir. Doğrulama SQL Server 2025 üzerinde yapılmıştır. SQL dosyalarıyla kurulum için SQL Server 2016 SP1+ kullanılabilir; `.bak` yedeği SQL Server 2025 veya daha yeni bir sürüme geri yüklenir.

```bash
python3 -m venv .venv
.venv/bin/pip install -r uygulama/requirements.txt
cp uygulama/db.example.json uygulama/db.local.json
# db.local.json içine kendi SQL Server bağlantınızı yazın.
.venv/bin/python araclar/kur.py
.venv/bin/python uygulama/app.py --port 8190
```

Arayüz: **http://127.0.0.1:8190**. Kurulum aracı aynı adlı mevcut veritabanının üzerine yazmaz. Windows'ta Python yolu `.venv\Scripts\python.exe` olur. Bağlantı dosyası `.gitignore` kapsamındadır.

## SQL kapsamı

13 tablo; üye–takım ilişkisi; kategori, konum ve malzeme ağaçları; teknik özellikler; hesap/konum bazında bakiye; hareket başlık ve satırları bulunur. PK, FK, UNIQUE, NOT NULL, CHECK ve ağaç döngüsü tetikleyicisi kullanılır.

Beş ileri raporun her biri en az üç tabloyu JOIN ile birleştirir, aggregate fonksiyonu, GROUP BY ve HAVING kullanır. Ayrıca beş INSERT/UPDATE/DELETE örneği, bir View, parametreli stok transferi yordamı ve Transaction örneği vardır.

## Doğrulanan başlangıç durumu

13 tabloda 63 kayıt vardır. İki motorun transferinden sonra kulüp/takım bakiyeleri 13 ve 7, toplam stok 20 adettir. Ayrılan 2 adet düşüldüğünde kullanılabilir toplam 18 olur. Yetersiz stok ve yinelenen belge dahil dokuz hata testinde verilerin korunduğu doğrulanmıştır. Hareket–bakiye mutabakatında uyuşmazlık yoktur; DBCC CHECKDB ve yedek doğrulaması başarılıdır.

Canlı arayüzde yeni bir transfer yapıldığında yeni belgeler oluşur ve sonuçlar rapordaki başlangıç durumundan farklılaşır.

Veriler eğitim amaçlıdır; örnek e-posta adresleri `example.org` alan adını kullanır. Bu depo ders için sadeleştirilen modeli içerir. Asıl kulüp web uygulamasının bütün kaynakları veya üretim verileri bu depoya dahil değildir.
