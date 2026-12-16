from pathlib import Path
from copy import deepcopy
import json,re,sys
from docx import Document
from docx.shared import Cm,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.opc.constants import RELATIONSHIP_TYPE as RT

OUT=Path(__file__).resolve().parents[1]
template=next((OUT/'kaynaklar').glob('*ProjeFinalRaporu.docx'))
doc=Document(template);original=list(doc.paragraphs)
if 'Table Grid' not in doc.styles:
 doc.styles.element.append(deepcopy(Document().styles['Table Grid'].element))
original[0].add_run('Berkay Kerem Oltuluoğlu')
original[1].add_run('170524010')
meta=json.loads((OUT/'sonuclar/proje_bilgileri.json').read_text())
queries=json.loads((OUT/'sonuclar/bes_sorgu_sonuclari.json').read_text())
dml=json.loads((OUT/'sonuclar/dml_sonuclari.json').read_text())
schema=json.loads((OUT/'sonuclar/schema.json').read_text())
counts=json.loads((OUT/'sonuclar/tablo_sayilari.json').read_text())
publication=OUT/'sonuclar/public_repo.json'
public=json.loads(publication.read_text()) if publication.exists() else None

for name,size,font in [('Yanıt',10.5,'Calibri'),('Yanıt Başlık',12,'Calibri'),('SQL Kod',8,'DejaVu Sans Mono'),('Görsel Açıklama',9,'Calibri')]:
 if name not in doc.styles:doc.styles.add_style(name,WD_STYLE_TYPE.PARAGRAPH)
 st=doc.styles[name];st.base_style=doc.styles['Normal'];st.font.name=font;st.font.size=Pt(size)
 st.font.bold=False;st.font.italic=False;st.font.cs_bold=False;st.font.cs_italic=False
 st.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.LEFT
 st.paragraph_format.left_indent=Cm(0);st.paragraph_format.right_indent=Cm(0);st.paragraph_format.first_line_indent=Cm(0)
 st.paragraph_format.space_after=Pt(6);st.paragraph_format.space_before=Pt(0)
 st.paragraph_format.line_spacing=1.1
 st.paragraph_format.keep_with_next=False
 st.paragraph_format.widow_control=True
doc.styles['Yanıt Başlık'].font.bold=True
doc.styles['Yanıt Başlık'].font.color.rgb=RGBColor.from_string('15364B')
doc.styles['Yanıt Başlık'].paragraph_format.keep_with_next=True
doc.styles['Yanıt Başlık'].paragraph_format.space_before=Pt(9)
doc.styles['Görsel Açıklama'].font.italic=True
doc.styles['Görsel Açıklama'].font.color.rgb=RGBColor.from_string('52677B')
doc.styles['SQL Kod'].paragraph_format.space_after=Pt(4)
doc.styles['SQL Kod'].paragraph_format.line_spacing=1.0
doc.styles['SQL Kod'].paragraph_format.widow_control=False

class Writer:
 def __init__(self,anchor):self.cursor=anchor._p
 def move(self,elm):self.cursor.addnext(elm);self.cursor=elm
 def p(self,text='',style='Yanıt',newpage=False):
  p=doc.add_paragraph(text,style);self.move(p._p)
  for run in p.runs:
   run.bold=(style=='Yanıt Başlık')
   run.italic=(style=='Görsel Açıklama')
   run.font.cs_bold=(style=='Yanıt Başlık')
   run.font.cs_italic=(style=='Görsel Açıklama')
  if newpage:p.paragraph_format.page_break_before=True
  return p
 def h(self,text,newpage=False):return self.p(text,'Yanıt Başlık',newpage)
 def code(self,text):
  lines=text.strip().splitlines()
  for start in range(0,len(lines),24):
   p=self.p('\n'.join(lines[start:start+24]),'SQL Kod')
   pp=p._p.get_or_add_pPr();shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'F0F4F7');pp.append(shade)
 def table(self,headers,rows,small=False):
  t=doc.add_table(rows=1,cols=len(headers));t.style='Table Grid'
  for c,value in zip(t.rows[0].cells,headers):c.text=str(value)
  for row in rows:
   for c,value in zip(t.add_row().cells,row):c.text='NULL' if value is None else str(value)
  for ri,row in enumerate(t.rows):
   trpr=row._tr.get_or_add_trPr();cant=OxmlElement('w:cantSplit');trpr.append(cant)
   if ri==0:
    repeat=OxmlElement('w:tblHeader');trpr.append(repeat)
   for c in row.cells:
    if ri==0:
     sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'15364B');c._tc.get_or_add_tcPr().append(sh)
    for p in c.paragraphs:
     p.paragraph_format.space_after=Pt(4);p.paragraph_format.space_before=Pt(4)
     p.paragraph_format.line_spacing=1.0
     for run in p.runs:
      run.font.name='Calibri';run.font.size=Pt(8 if small else 9);run.bold=(ri==0);run.font.cs_bold=(ri==0)
      if ri==0:run.bold=True;run.font.color.rgb=RGBColor(255,255,255)
  self.move(t._tbl)
  self.p('')
  return t
 def picture(self,name,caption,width=16):
  p=self.p();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
  p.add_run().add_picture(str(OUT/'gorseller'/name),width=Cm(width))
  p.paragraph_format.keep_with_next=True
  self.p(caption,'Görsel Açıklama')
 def link(self,label,url):
  p=self.p();p.add_run(label+' ')
  h=OxmlElement('w:hyperlink');h.set(qn('r:id'),p.part.relate_to(url,RT.HYPERLINK,is_external=True))
  r=OxmlElement('w:r');pr=OxmlElement('w:rPr');col=OxmlElement('w:color');col.set(qn('w:val'),'126B7C');pr.append(col);r.append(pr)
  t=OxmlElement('w:t');t.text=url;r.append(t);h.append(r);p._p.append(h)

# Sorular ve başlıklar verilen DOCX'ten aynen korunur; yanıtlar altlarına eklenir.
for idx in [16,17,18,19,20,22,30,31,32]:
 original[idx].paragraph_format.page_break_before=True
 original[idx].paragraph_format.keep_with_next=True
for idx in [9,12,16,17,18,19,20,22,26,30,31,32]:
 original[idx].paragraph_format.space_after=Pt(8)
# Şablonda elle yazılmış 8. sorudan sonra otomatik liste yanlışlıkla 8'den
# sürüyor. Soru metinlerine dokunmadan sonraki üç maddeyi 9–11 olarak sürdür.
numbering=doc.part.numbering_part.element
nums=numbering.findall(qn('w:num'))
newid=max(int(n.get(qn('w:numId'))) for n in nums)+1
base=next(n for n in nums if n.get(qn('w:numId'))=='1')
n=OxmlElement('w:num');n.set(qn('w:numId'),str(newid))
n.append(deepcopy(base.find(qn('w:abstractNumId'))))
override=OxmlElement('w:lvlOverride');override.set(qn('w:ilvl'),'0')
start=OxmlElement('w:startOverride');start.set(qn('w:val'),'9');override.append(start);n.append(override);numbering.append(n)
for idx in [30,31,32]:
 original[idx]._p.get_or_add_pPr().find(qn('w:numPr')).find(qn('w:numId')).set(qn('w:val'),str(newid))

w=Writer(original[9]);w.h('Grup 19 · Bireysel proje')
w.p('Grup üyesi: Berkay Kerem Oltuluoğlu — 170524010. Çalışma bireysel olarak gerçekleştirilmiştir. Projenin adı “İHA Marmara Atölyesi Envanter Yönetim Sistemi”dir. Rapor tarihi 16.12.2026, akademik dönem 2026–2027 Güz’dür.')
w.table(['Bileşen','Projede kullanımı'],[
 ('Microsoft SQL Server 2025','13 tablolu ilişkisel ders veritabanı; T-SQL, FK/UNIQUE/CHECK kısıtları, View, Stored Procedure ve Transaction.'),
 ('Python 3 + pymssql','Doğrudan ve parametreli SQL erişimi; ORM kullanılmaz.'),
 ('HTML / CSS / JavaScript','Beş rapor, stok görünümü, malzeme ağacı ve stok transferi ekranı.'),
 ('Yerel HTTP API','Python standart kütüphanesi; GET ile raporlama, POST ile transfer.'),
 ('diagrams.net / SVG','Düzenlenebilir ER dosyası, vektör şema ve rapor görselleri.')])
w.p('Ara Rapor 1’deki 11 tablo, Ara Rapor 2’de malzeme ağacı ve teknik özelliklerle 13 tabloya genişletilmiştir. Finalde bu SQL Server modeli korunmuş; ileri raporlar, View, transfer yordamı ve doğrudan SQL kullanan ders arayüzü eklenmiştir. Asıl kulüp web uygulamasının Java/Spring Boot, JPA ve SQLite bileşenleri önceki geliştirme bağlamıdır; final arayüzünün veri erişimi pymssql üzerinden açık T-SQL ile gerçekleştirilmiştir.')
w.p('Çalışma eğitim verileriyle ayrı bir ortamda doğrulanmıştır. Gerçek kullanıcı, parola ve oturum kayıtları kullanılmamıştır. Son durumda 13 tablo ve toplam 63 kayıt vardır; bu sayı asıl web uygulamasının bütün tablolarını ifade etmez.')

w=Writer(original[12]);w.h('Proje kaynakları ve teslim dosyaları')
if public:
 url=public['url']
 w.link('Herkese açık ders projesi:',url)
 w.link('SQL dosyaları:',url+'/tree/main/sql')
 w.link('Uygulama kaynak kodu:',url+'/tree/main/uygulama')
 w.p('Final raporu, iki ara rapor, ER dosyaları, sorgu sonuçları ve çalıştırma açıklamaları aynı depoda yer alır. README.txt dosyası kurulum ve çalıştırma sırasını açıklar.')
else:
 w.link('Mevcut ana proje deposu:',meta['repo'])
 w.p('TESLİM ÖNCESİ TAMAMLANACAK: Bu ana depo özel (PRIVATE) durumdadır. Yönergedeki herkese açık bağlantı şartını karşılamak için yalnızca eğitim verileri ve ders dosyalarını içeren final_19 paketinin ayrı bir herkese açık depoda yayımlanması ve bu alana bağlantısının eklenmesi gerekir. Henüz yayımlanmamış bir bağlantı açık depo olarak gösterilmemiştir.')
w.p('Teslim PDF adı: 170524010_BerkayKeremOltuluoglu_VTYS_ProjeFinalRaporu_19.pdf. ZIP adı: 170524010_BerkayKeremOltuluoglu_VTYS_Proje_19.zip. İki ara rapor kaynaklar/ dizinindedir.')

w=Writer(original[16]);w.h('Projenin amacı, kapsamı ve çalışma senaryosu')
w.p('İHA Marmara atölyesinde motor, pervane, kontrol kartı ve elektronik sarf malzemelerinin farklı listelerde izlenmesi; aynı malzemenin farklı adlarla kaydedilmesine, hangi takımın hesabında ve hangi rafta bulunduğunun belirsizleşmesine neden olabilir. Bu proje, katalog tanımlarını, fiziksel stokları ve stok hareketlerini ilişkili tablolar altında bir araya getirir.')
w.p('Malzeme tanımı ile fiziksel stok birbirinden ayrılmıştır. Bir fırçasız motor tek katalog kartıyla tanımlanır; kulüp hesabında Raf A’da ve Sabit Kanat hesabında takım dolabında ayrı bakiyeleri bulunabilir. quantity toplam fiziksel miktarı, reserved_quantity ayrılan miktarı tutar. Kullanılabilir miktar quantity − reserved_quantity olarak hesaplanır.')
w.p('Bir malzemenin bir sistemin parçası olması ayrı bir ilişkidir. Örneğin İHA platformu → uçuş kontrol sistemi → kontrol kartı → direnç zinciri inventory_item_nodes tablosunda tutulur. quantity_per_parent, bir üst sistem için gereken bileşen miktarıdır. Bu bilgi, atölyedeki fiziksel stok miktarı değildir; ağaçta bağlantı kurmak tek başına stok tüketmez.')
w.h('Temel kullanım akışı')
w.table(['Adım','İşlem ve veri etkisi'],[
 ('1 · Tanım','Ölçü birimi, kategori, hesap, konum ve katalog kartı hazırlanır.'),
 ('2 · Yapı','İsteğe bağlı teknik özellik ve üst–alt malzeme bağlantısı kaydedilir.'),
 ('3 · Açılış','Başlık ve satırları olan açılış belgesi ile fiziksel stok başlangıcı izlenir.'),
 ('4 · Transfer','Aynı malzemeye ait iki stok yuvası arasında, yeterli kullanılabilir miktar varsa aktarım yapılır.'),
 ('5 · Rapor','Hesap, malzeme, takım ve kritik stok raporları SQL ile hesaplanır.')])
w.p('Üye, takım kaptanı ve yönetici rollerine ait örnek kayıtlar modelde bulunur. Bu final ders arayüzü, yerel bilgisayarda çalışan bir gösterim uygulamasıdır; uygulamaya ayrıca bir kimlik doğrulama sistemi eklenmemiştir. Üretim web sitesinin oturum sistemi bu sadeleştirilmiş modelin kapsamı dışındadır.')
w.p('Hedeflenen sonuç; tutarlı katalog tanımı, konum ve hesap bazında stok izlenebilirliği, geçmiş hareketlerin bakiyeyle doğrulanması ve çok adımlı transferlerin tek transaction içinde tamamlanmasıdır. Modelde maliyet/fiyat, satın alma ve üretim tüketim iş akışları yer almaz.')

w=Writer(original[17]);w.h('İlişkisel mimari · 13 tablo')
descriptions={
'app_users':'Örnek üyeler; email UNIQUE. Kullanıcı kimliği üyelik ara tablosuna bağlanır.',
'teams':'Kulüp takımları ve aktiflik bilgisi. Adın tekil olması zorunlu değildir.',
'team_assignments':'Üye–takım N:M ilişkisini ve sorumluluğu tutar; (team_id,user_id) UNIQUE.',
'inventory_units':'Ölçü birimi sözlüğü; code UNIQUE. symbol tek başına anahtar değildir.',
'inventory_categories':'Kategori ağacı; parent_id aynı tabloya FK; code UNIQUE.',
'inventory_accounts':'CLUB/TEAM sahiplik hesapları. TEAM hesabı bir takıma bağlıdır; CLUB hesabında team_id NULL olur.',
'inventory_catalog_items':'Malzeme kartı; item_code UNIQUE; kategori ve birim FK; minimum stok eşiği.',
'inventory_locations':'Atölye/raf/dolap ağacı; parent_id aynı tabloya FK; code ve barcode ayrı ayrı UNIQUE.',
'inventory_stock_balances':'Malzeme–hesap–konum bazında bakiye; üçlü UNIQUE; 0 ≤ ayrılan ≤ stok.',
'inventory_stock_movements':'Açılış/transfer belgesinin başlığı; document_no UNIQUE; kaynak/hedef hesap ve konum FK.',
'inventory_stock_movement_lines':'Hareketin malzeme ve miktar satırları; (movement_id,line_no) UNIQUE; miktar > 0.',
'inventory_item_nodes':'Katalog kartının malzeme ağacındaki düğümü; üst düğüm FK ve üst başına miktar; node_code UNIQUE.',
'inventory_technical_specs':'Gerilim, akım, güç, kütle, direnç ve kapasite; catalog_item_id hem PK hem FK.'}
for group in [list(counts)[:7],list(counts)[7:]]:
 w.table(['Tablo / kayıt sayısı','Amaç ve temel kural'],[(n+'\n'+str(counts[n])+' kayıt',descriptions[n]) for n in group],small=True)
w.h('İlişkiler ve çokluklar')
w.p('app_users 1–N team_assignments N–1 teams ile bir üye birden fazla takımda bulunabilir. teams 1–N inventory_accounts ilişkisi bir takımın birden fazla envanter hesabına sahip olmasını sağlar. CLUB hesapları takıma bağlı değildir.')
w.p('inventory_categories ve inventory_units, katalog kartlarına 1–N bağlanır. Katalog, hesap ve konum tablolarının her biri stok bakiyesine 1–N bağlanır. (catalog_item_id, account_id, location_id) üçlüsü tek bir stok yuvasını tanımlar.')
w.p('Hareket başlığı kendi satırlarına 1–N, her satır bir katalog kartına N–1 bağlanır. Kaynak ve hedef hesap/konumlar ayrı FK sütunlarıdır. Açılış hareketinde kaynak ucu NULL olabilir; transfer yordamı iki mevcut stok yuvası üzerinden iki ucu da doldurur.')
w.p('Katalog kartı birden fazla malzeme ağacı düğümünde kullanılabilir. Her düğümün en fazla bir üst düğümü vardır. inventory_technical_specs.catalog_item_id hem PK hem FK olduğundan katalog ile teknik özellik arasında 1–0..1 ilişkisi vardır. Teknik kayıt varsa en az bir özelliği dolu olmalıdır.')
w.h('Kısıtlar ve teknik tercihler')
w.p('Türkçe metinler NVARCHAR ve N\'...\' sabitleriyle, miktarlar DECIMAL(18,3), tarihler DATETIME2(0), aktiflik BIT ile tutulur. NOT NULL zorunlu alanları; PK/UNIQUE tekilliği; FK referans bütünlüğünü; CHECK miktar ve teknik değer kurallarını uygular. inventory_item_nodes üzerinde kendi kendine bağlanma CHECK, dolaylı döngü ise recursive CTE kullanan tetikleyici ile engellenir. Kategori ve konum ağaçlarında CHECK yalnızca doğrudan kendine bağlantıyı engeller; bunlarda dolaylı döngü için ek uygulama doğrulaması gerekir.')
w.p('Hareket ve hareket satırı kimlikleri final transfer yordamında iki SEQUENCE ile üretilir. Hata sırasında tüketilen sequence değeri geri alınmayabilir; kimlikte boşluk oluşması stok veya belge kaybı anlamına gelmez. Rapor sorgularında farklı ölçü birimleri birlikte toplanmaz. Bakiye tablosu performans için tutulan bir özet durumdur; hareket geçmişiyle mutabakatı ayrıca kontrol edilir.')
w.h('Normalizasyon süreci',newpage=True)
w.p('Ara Rapor 1’deki normalizasyon korunmuştur. Aşağıdaki örneklerde ham yapılar normalizasyon ihtiyacını göstermek için birleştirilmiştir. Son şemada, belirtilen fonksiyonel bağımlılıklar altında 3NF hedeflenir. İş anahtarları id alanı bulunsa da UNIQUE kısıtlarıyla korunur.')
w.table(['Örnek','Ham yapıda sorun / bağımlılık','Ayrıştırma ve sonuç'],[
 ('Üye–takım\n1NF → 2NF','Tek hücrede takım/görev listesi 1NF ihlalidir. Liste açılınca (user_id,team_id) anahtarının yalnızca bir parçasına bağlı adlar kısmi bağımlılık oluşturur.','app_users, teams ve team_assignments ayrılır. (team_id,user_id) → responsibility ara tabloda kalır.'),
 ('Malzeme–kategori\n3NF','item_id → category_id → category_name geçişli bağımlılığı; kategori adı her malzemede tekrar eder.','Kategori bilgisi inventory_categories içinde; kartta yalnızca category_id FK kalır.'),
 ('Malzeme–birim\n3NF','item_id → base_unit_id → unit_name/symbol geçişli bağımlılığı; birim güncellemesi birçok satırı etkiler.','inventory_units ayrı sözlüktür. Birim kodu alternatif anahtardır; katalog birim FK tutar.'),
 ('Hareket başlık–satır\n2NF','(movement_id,line_no) anahtarında belge numarası ve tarih sadece movement_id alanına bağlıdır.','Başlık inventory_stock_movements; malzeme/miktar inventory_stock_movement_lines içinde tutulur.'),
 ('Stok ve tanım\n3NF','(item_id,account_id,location_id) stok yuvasını belirler; malzeme adı ve raf adı yalnızca kendi kimliklerine bağlıdır.','Tanımlar ayrı tablolarda, miktarlar stok üçlüsünde tutulur; kullanılabilir miktar tekrar saklanmaz.')],small=True)
w.p('Ayrıştırmalarda ortak alan ilgili tanım tablosunun anahtarıdır. Örneğin kategori kimliği kategori tablosunu belirler; kart–kategori birleşimi kayıpsız biçimde açıklayıcı adları yeniden üretir. Bağımlılıklar ilgili tablolardaki PK, UNIQUE ve FK kısıtlarıyla korunur. Teknik özellikler tek bir katalog kartına bağlı isteğe bağlı genişletme tablosunda tutulur; malzeme ağacı düğümleri bu değerleri tekrarlamaz.')

w=Writer(original[18]);w.h('Bilgisayarda hazırlanmış ER diyagramı')
w.p('Aşağıdaki iki panel, ders modelinin ilişkilerini okunabilir biçimde özetler. Kutu başlıklarında inventory_ öneki kısaltılmıştır; tam tablo adları önceki bölümde verilmiştir. Tekrar görünen kutular aynı tabloyu ifade eder. 1:N birden çoğa, 1:0..1 isteğe bağlı bire bir ilişkiyi gösterir. NULL kabul eden her FK’nin ebeveyni isteğe bağlıdır; N tarafında sıfır kayıt bulunabilir.')
w.picture('ER_01_stok.png','Şekil 1. Üyelik, katalog tanımları ve hesap/konum bazında stok ilişkileri.')
w.picture('ER_02_hareket_agac.png','Şekil 2. Hareket başlık–satır ilişkileri, malzeme ağacı ve isteğe bağlı teknik özellikler.')
w.p('Tam ER şeması tüm 13 tabloyu, sütunları, veri tiplerini, PK/FK alanlarını ve bütün FK uçlarını içerir. Ekteki gorseller/ER_duzenlenebilir.drawio dosyası diagrams.net ile düzenlenebilir; ER_tam_sema.svg ve ER_tam_sema.pdf büyütülebilen vektör kopyalardır. Herhangi bir elle çizim veya fotoğraf kullanılmamıştır.')

w=Writer(original[19]);w.h('DDL 1 · Malzeme katalog tablosu')
s=(OUT/'sql/01_sema.sql').read_text(encoding='utf-8-sig')
for name,title in [('inventory_catalog_items','DDL 1 · Malzeme katalog tablosu'),('inventory_technical_specs','DDL 2 · Teknik özellik tablosu')]:
 if name!='inventory_catalog_items':w.h(title)
 start=s.index('CREATE TABLE dbo.'+name+' (');end=s.index('\nGO',start)
 w.code(s[start:end].strip())
 w.p('Katalog kartı için benzersiz kod, kategori/birim ilişkileri ve negatif olmayan minimum stok eşiği tanımlanır. Ara Rapor 2’de ayrıca ALTER TABLE ile isteğe bağlı description sütunu eklenmiştir.' if name=='inventory_catalog_items' else 'catalog_item_id hem PK hem FK olduğundan her karta en fazla bir teknik kayıt düşer. İlgisiz teknik alanlar NULL olabilir; tüm alanların boş olması ve geçersiz sayısal değerler CHECK ile reddedilir. voltage_v: V, current_a: A, power_w: W, mass_g: g, resistance_ohm: Ω, capacitance_uf: µF.')
 w.p('Bu CREATE komutları sql/01_sema.sql içinde bağımlılık sırasına göre çalıştırılmıştır. Final veritabanında tablo zaten bulunduğundan doğrudan tekrar CREATE çalıştırılmaz. CREATE satır döndürmez; sistem kataloğundaki sütunlar ve PK/FK kısıtları sonuclar/schema.json içinde doğrulanmıştır.')

w=Writer(original[20]);w.h('Beş DML işlemi · INSERT, UPDATE, DELETE')
w.p('Aşağıdaki beş işlem sql/08_bes_dml.sql içinde tek transaction olarak sırasıyla çalıştırılır. 900 kimlikli geçici eğitim kayıtları önce eklenir, sonra silinir; kalıcı stok ve katalog kayıtları değişmez. OUTPUT, INSERT/UPDATE/DELETE sonucunu SQL Server’dan döndürür.')
for i,d in enumerate(dml):
 w.h(d['id']+' · '+d['title'])
 w.code(d['sql'])
 for result in d['results']:w.table(result['columns'],result['rows'],small=True)
w.p('D1 ve D2 iki ayrı INSERT; D3 bir UPDATE; D4 ve D5 iki DELETE işlemidir. Son durumda 900 kimlikli geçici kategori ve birim bulunmaz. Beş DML’in gerçek çıktıları sonuclar/dml_sonuclari.json dosyasında da yer alır.')

w=Writer(original[26]);w.p('Aşağıdaki beş sorgunun her biri en az üç tabloya JOIN yapar; aggregate fonksiyonu, GROUP BY ve HAVING içerir. Sonuçlar 09_transaction_gosterimi.sql sonrasındaki veri durumuna aittir. Ekran görüntüleri, hazırlanan arayüzün doğrudan SQL Server’dan aldığı gerçek sonuçlardır.')
answers=[
 'Beş malzeme listelenir. MTR-001 motor toplamı 20 adet, ayrılan 2 adet ve kullanılabilir 18 adettir. Pervanede 100/10/90 adet; kabloda 30 metre; hız kontrolcüde 10 adet; kondansatörde 25 adet görünür. Stoksuz kartlar bu raporda yer almaz; S5 bunları kritik stok hesabına dahil eder.',
 'Üç grup döner: KULUP/adet grubunda 4 çeşit, 148 adet stok ve 136 adet kullanılabilir miktar; KULUP/m grubunda 1 çeşit ve 30 metre; SK/adet grubunda 1 çeşit ve 7 adet vardır. Adet ve metre toplamları ayrı tutulmuştur.',
 'Döner Kanat ve Sabit Kanat takımlarının her birinde 2 üye ve 1 yazılım sorumlusu bulunur. Aynı kullanıcının iki takıma üyeliği her takımın kendi grubunda sayılır.',
 'SK hedef hesabına MTR-001 için 2 transfer belgesinde toplam 7 adet motor aktarılmıştır. İlk transfer 5, final gösterimindeki transfer 2 adettir. Açılış belgeleri WHERE koşuluyla dışarıda bırakılmıştır.',
 'DRC-10K direnç için kullanılabilir stok 0, eşik 50 ve eksik 50 adettir. KRT-001 kontrol kartı için stok 0, eşik 1 ve eksik 1 adettir. LEFT JOIN stok satırı bulunmayan kartları korur; COALESCE bu kartların toplamını 0 olarak değerlendirir.']
for i,q in enumerate(queries):
 w.h(q['id']+' · '+q['title'],newpage=i>0)
 w.p('Amaç: '+q['purpose']);w.code(q['sql'])
 w.p('Sonuç ve yorum: '+answers[i])
 w.picture(q['id']+'_tablo.png','Şekil '+str(i+3)+'. '+q['id']+' sorgusunun gerçek SQL Server sonuç ekranı.')
w.p('COUNT(b.id), stok satırlarını sayar. COUNT(DISTINCT u.id), bir gruptaki tekil kullanıcı sayısını verir. WHERE satırları gruplamadan önce, HAVING ise gruplama ve aggregate hesabından sonra süzer. Beş sorgunun tam JSON çıktısı sonuclar/bes_sorgu_sonuclari.json içindedir.')

w=Writer(original[30]);w.h('Veritabanı bağlantısı ve uygulama geliştirme')
w.p('Önce ilişkisel şema ve eğitim verileri SQL Server üzerinde kuruldu. Ardından beş rapor sorgusu, kullanılabilir stok View’ı ve parametreli stok transferi yordamı hazırlandı. Son aşamada Python HTTP API ile HTML/CSS/JavaScript arayüzü geliştirildi. Uygulama yalnızca 127.0.0.1 adresinde çalışır.')
w.table(['Katman','Dosya / işlem'],[
 ('Bağlantı','uygulama/db.py: pymssql.connect, ayrı bağlantı ayarları, UTF-8; bağlantı ve imleç context manager ile kapatılır.'),
 ('SQL raporları','uygulama/sorgular.json: S1–S5 SQL metinleri. API, sabit sorgu kimliğini seçer; istemciden serbest SQL kabul etmez.'),
 ('HTTP uçları','GET /api/report?id=S1, /api/stock, /api/tree; POST /api/transfer.'),
 ('Arayüz','uygulama/index.html: rapor sekmeleri, çalıştırılan SQL, sonuç tablosu, kaynak/hedef stok yuvası ve miktar formu.'),
 ('Parametreleme','Transfer girdileri %s parametreleriyle sürücüye verilir; SQL metnine birleştirilmez.')])
w.code('''# db.py: bağlantı bilgileri özel yerel dosyadan okunur.
with connect() as conn:
    with conn.cursor() as cur:
        cur.execute("EXEC dbo.usp_StokTransfer %s,%s,%s,%s;",
                    (source_id, target_id, quantity, document_no))
        rows = cur.fetchall()''')
w.p('Bağlantı ayarları db.local.json veya VTYS_DB_CONFIG ile dışarıdan verilir. Parola kaynak koda, rapora veya ZIP’e eklenmemiştir. Kullanıcı girdileri tarayıcıda textContent ile yazdırılır. Transfer miktarı sunucuda sayısal olarak doğrulanır; yordam veri bütünlüğü kurallarını ayrıca uygular. Yerel yazma uçlarında Origin ve istek başlığı kontrolü yapılır.')
w.h('Arayüz örneği',newpage=True)
w.picture('arayuz_ozet.png','Şekil 8. Canlı ders arayüzü; S2 raporu, bağlantı bilgisi ve transfer formu.')
w.p('Üst alandaki Bağlı göstergesi gerçek veritabanı erişimini kontrol eder. S1–S5 düğmeleri raporları yeniden çalıştırır. Stok görünümü, View sonucunu; malzeme ağacı ise recursive CTE sonucunu gösterir. Kullanıcı aynı malzemenin kaynak ve hedef yuvalarını, miktarı ve benzersiz belge numarasını seçerek transfer kaydeder. SQL metni açılıp incelenebilir; sonuç tabloları sorgudan gelen güncel değerleri gösterir.')
w.picture('arayuz_hata.png','Şekil 9. 999 adet transfer denemesi gerçek SQL doğrulamasıyla reddedilir; kullanıcıya yetersiz stok mesajı gösterilir.')
w.p('Tarayıcı doğrulamasında bağlantı, beş rapor, View ve malzeme ağacı başarıyla açılmış; yetersiz transfer reddedilmiş ve JavaScript hatası görülmemiştir. Canlı transfer yapıldığında yeni hareket belgesi oluşur; sonraki sonuçların raporun başlangıç durumundan farklılaşması beklenir.')

w=Writer(original[31]);w.h('Transaction tanımı ve ACID özellikleri')
w.p('Transaction, birlikte tamamlanması gereken veri değişikliklerini tek iş birimi olarak ele alır. Başarı halinde COMMIT tüm değişiklikleri kalıcılaştırır; hata halinde ROLLBACK bu iş birimindeki değişiklikleri geri alır. Stok transferi yalnızca bir hesabın miktarını azaltmak değildir; hedef bakiyenin artırılması ve aynı işlemin belge/satır kayıtlarının oluşturulması da birlikte tamamlanmalıdır.')
w.table(['ACID','Bu projedeki karşılığı'],[
 ('Atomicity · Atomiklik','Kaynak/hedef UPDATE ve hareket INSERT işlemleri tek transaction içinde; hata olursa tümü geri alınır.'),
 ('Consistency · Tutarlılık','Negatif stok, fazla rezervasyon ve yinelenen belge, CHECK/UNIQUE ve yordam kontrolleriyle engellenir.'),
 ('Isolation · Yalıtım','UPDLOCK/HOLDLOCK ve transaction sahipli uygulama kilidi, aynı stok üzerinde çakışan transferleri sıraya alır.'),
 ('Durability · Kalıcılık','COMMIT sonrasında işlem SQL Server’ın transaction log ve veri dosyalarında kalıcı hale gelir.')])
w.h('Projeden örnek · 2 adet motor transferi')
w.code("EXEC dbo.usp_StokTransfer\n    @KaynakBakiyeId=1, @HedefBakiyeId=5,\n    @Miktar=2, @BelgeNo=N'FINAL-TR-001';")
w.table(['Stok yuvası','Önce','Sonra','Ayrılan / kullanılabilir sonra'],[
 ('1 · KULUP / RAF-A','15 adet','13 adet','2 / 11 adet'),
 ('5 · SK / SK-DOLAP','5 adet','7 adet','0 / 7 adet'),
 ('Toplam','20 adet','20 adet','2 / 18 adet')])
w.p('İşlem FINAL-TR-001 belgesi ve buna ait tek satırı kaydetmiştir. Böylece tablo kayıt sayısı 61’den 63’e çıkmıştır. Bu işlemde malzeme miktarı korunur; yalnızca sahiplik hesabı ve konumu değişir. Kullanılan yordamın tam SQL kodu 11. yanıtın saklı yordam bölümündedir.')
w.h('Hata ve ROLLBACK doğrulaması',newpage=True)
w.code("""BEGIN TRY
    EXEC dbo.usp_StokTransfer 1,5,999,N'FINAL-HATA-001';
END TRY
BEGIN CATCH
    SELECT ERROR_NUMBER() AS HataNo, ERROR_MESSAGE() AS Aciklama;
END CATCH;
-- Hata 51008: kullanılabilir stok yetersiz.
-- İki bakiye 13 ve 7 olarak kalır; hatalı belge oluşmaz.

BEGIN TRY
    EXEC dbo.usp_StokTransfer 1,5,1,N'FINAL-TR-001';
END TRY
BEGIN CATCH
    SELECT ERROR_NUMBER() AS HataNo, ERROR_MESSAGE() AS Aciklama;
END CATCH;
-- Hata 2627: daha önce kullanılmış belge numarası.
-- UPDATE'lerden sonra INSERT hata verir; ROLLBACK bakiyeleri geri alır.""")
w.p('İlk test, yetersiz stok nedeniyle işlemin kaydedilmediğini gösterir. İkinci test daha güçlü bir atomiklik örneğidir: kaynak ve hedef bakiyeler güncellendikten sonra belge numarasının UNIQUE kısıtı INSERT’i reddeder. CATCH içindeki ROLLBACK iki UPDATE’i de geri alır. Testler önce ve sonra bakiyeleri, hareket başlıklarını ve hareket satırlarını karşılaştırmış, aynı kaldıklarını doğrulamıştır.')
tests=json.loads((OUT/'sonuclar/testler.json').read_text())
w.table(['Test','Beklenen SQL hatası','Veri'],[(t['test'],t['error'],'Korundu') for t in tests],small=True)
w.p('SET XACT_ABORT ON, TRY/CATCH ve XACT_STATE() kontrolü birlikte kullanılmıştır. Yordam kendi transaction sınırını yönetir ve dışarıdan açık transaction içinde çağrılmayı reddeder. Dokuz testin ayrıntıları sonuclar/testler.json; önce/sonra çıktıları sonuclar/transaction_sonuclari.json dosyalarındadır.')

w=Writer(original[32]);w.h('View tanımı ve projedeki kullanımı')
w.p('View, bir SELECT sorgusunu adlandırarak tekrar kullanılabilen sanal bir tablo görünümü oluşturur. Bu projedeki normal View, stok sonucunu ayrı bir veri kopyası olarak saklamaz; temel tabloların güncel verilerini birleştirip kullanılabilir miktarı hesaplar. Böylece katalog, hesap, konum ve birim JOIN’leri her ekranda yeniden yazılmaz.')
w.code(meta['view'])
w.code('SELECT * FROM dbo.vw_KullanilabilirStok ORDER BY BakiyeId;')
w.picture('stock_tablo.png','Şekil 10. vw_KullanilabilirStok View’ının altı stok yuvası için gerçek sonucu.')
w.p('Sonuçta kaynak motor yuvasında 13 stok / 2 ayrılan / 11 kullanılabilir; hedef motor yuvasında 7 / 0 / 7 görülür. Diğer satırlar pervane, hız kontrolcü, kablo ve kondansatöre aittir. Kod sql/06_view.sql, gerçek çıktı sonuclar/view_sonucu.json içinde bulunur.')
w.h('Stored Procedure · parametreli stok transferi',newpage=True)
w.p('Stored Procedure, veritabanında saklanan ve EXEC ile çağrılan adlandırılmış SQL işlemidir. Girdi parametreleri alabilir, kontrol akışı çalıştırabilir, veri değiştirebilir ve sonuç döndürebilir. usp_StokTransfer kaynak/hedef bakiye kimliğini, miktarı ve belge numarasını alır. İki stok yuvası önceden var olmalı ve aynı malzemeye ait olmalıdır. Yeni stok yuvası açmak bu yordamın kapsamı dışındadır.')
w.code('''CREATE SEQUENCE dbo.seq_FinalHareket AS INT
START WITH 10000 INCREMENT BY 1;
CREATE SEQUENCE dbo.seq_FinalSatir AS INT
START WITH 10000 INCREMENT BY 1;''')
w.p('Sequence nesneleri sql/07_stored_procedure.sql içinde yalnızca yoksa oluşturulur; aşağıdaki CREATE OR ALTER PROCEDURE ayrı bir GO batch’inde çalıştırılır.')
w.code(meta['procedure'])
w.h('Yordam çağrısı ve gerçek sonucu')
w.code("EXEC dbo.usp_StokTransfer 1,5,2,N'FINAL-TR-001';")
w.table(['BelgeNo','Aktarilan','Sonuc'],[['FINAL-TR-001','2.000','COMMIT']])
w.p('Bu çağrı 10. yanıttaki başarılı transferdir; rapor hazırlanırken bir kez çalıştırılmıştır. Aynı belge numarasıyla yeniden çalıştırılırsa UNIQUE hatası alınır ve tüm değişiklikler geri alınır. Sonraki gösterimler için benzersiz yeni belge numarası seçilmelidir. Yordamın sonuç kümesi belge numarası, aktarılan miktar ve COMMIT bilgisidir; çağrıdan sonraki View sorgusu yeni bakiyeleri gösterir.')
w.h('Son doğrulama ve kaynaklar')
w.p('Beş ileri sorgu, beş DML, View ve Stored Procedure SQL Server 2025 üzerinde çalıştırılmıştır. Son durum 13 tablo / 63 kayıt; hareket–bakiye mutabakatında 0 uyuşmazlık; DBCC CHECKDB başarılıdır. Yedek CHECKSUM ile alınmış ve RESTORE VERIFYONLY ile doğrulanmıştır. Sorgu sonuçları eğitim veri kümesine aittir; üretim performans ölçümü değildir.')
w.link('Microsoft Learn · CREATE VIEW:','https://learn.microsoft.com/en-us/sql/t-sql/statements/create-view-transact-sql?view=sql-server-ver17')
w.link('Microsoft Learn · CREATE PROCEDURE:','https://learn.microsoft.com/en-us/sql/t-sql/statements/create-procedure-transact-sql?view=sql-server-ver17')
w.link('Microsoft Learn · Transactions:','https://learn.microsoft.com/en-us/sql/t-sql/language-elements/transactions-transact-sql?view=sql-server-ver17')
w.p('Proje kaynakları: öğretim elemanının VTYS_Proje_Yonergesi_2026-2027.docx belgesi ve final raporu şablonu; 26.11.2026 tarihli Ara Rapor 1 ve 03.12.2026 tarihli Ara Rapor 2; teslim paketindeki çalıştırılabilir SQL ve uygulama kodları.')

# Eklenen içerik özgün soruların metnini ve sırasını değiştirmemelidir.
expected=[p.text for p in Document(template).paragraphs if p.text.strip()]
actual=[p.text for p in doc.paragraphs]
for text in expected[2:]:
 assert text in actual,'Missing template paragraph: '+text[:50]
# Şablondaki boş cevap alanları dolduruldu; artık sayfa taşıran boş
# yer tutucu paragraflara gerek yoktur. Kapaktaki özgün boşluk korunur.
for idx in [8,10,11,13,14,15,21,27,28,29]:
 p=original[idx]._p
 if not original[idx].text.strip() and p.getparent() is not None:
  p.getparent().remove(p)
footer=doc.sections[0].footer.paragraphs[0]
footer.alignment=WD_ALIGN_PARAGRAPH.RIGHT
r=footer.add_run('Grup 19 · 170524010 · ');r.font.size=Pt(8)
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)
name='170524010_BerkayKeremOltuluoglu_VTYS_ProjeFinalRaporu_19.docx'
doc.save(OUT/name)
print(OUT/name)
