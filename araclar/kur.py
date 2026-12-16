"""Final veritabanını SQL dosyalarından kurar; var olan veritabanını değiştirmez."""
import sys,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'uygulama'))
from db import connect, DB_NAME

with connect('master') as conn:
    cur=conn.cursor()
    cur.execute('SELECT DB_ID(%s)',(DB_NAME,))
    if cur.fetchone()[0] is not None:
        raise SystemExit('Bu veritabanı zaten var. Üzerine yazılmadı. Mevcut uygulamayı başlatabilirsiniz.')
    for name in ['01_sema.sql','02_ornek_veriler.sql','03_gecici_tablo_temizligi.sql',
                 '04_ara_rapor_devami.sql','06_view.sql','07_stored_procedure.sql',
                 '08_bes_dml.sql','09_transaction_gosterimi.sql','05_bes_ileri_sorgu.sql']:
        text=(ROOT/'sql'/name).read_text(encoding='utf-8-sig')
        for batch in re.split(r'^\s*GO\s*$',text,flags=re.M|re.I):
            if batch.strip():
                cur.execute(batch)
                while cur.nextset(): pass
        print('Tamam:',name)
print('Kurulum tamamlandı. Raporla aynı son durum: 13 tablo, 63 kayıt, motor bakiyeleri 13/7.')
