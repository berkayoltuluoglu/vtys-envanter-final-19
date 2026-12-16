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

for name,size,font in [('Yanıt',11,'Arial'),('Yanıt Başlık',12,'Arial'),('SQL Kod',8,'DejaVu Sans Mono'),('Görsel Açıklama',9,'Calibri')]:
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
     p.paragraph_format.space_after=Pt(4);p.paragraph_format.space_before=Pt(4);p.alignment=WD_ALIGN_PARAGRAPH.LEFT;p.paragraph_format.left_indent=Cm(0)
     p.paragraph_format.line_spacing=1.0
     for run in p.runs:
      run.font.name='Calibri';run.font.size=Pt(8 if small else 9);run.bold=(ri==0);run.font.cs_bold=(ri==0)
      if ri==0:run.bold=True;run.font.color.rgb=RGBColor(255,255,255)
  self.move(t._tbl)
  self.p('').paragraph_format.line_spacing=Pt(2)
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
for idx in [17,18,19,20,22,30,31]:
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


w=Writer(original[9])
w.h('İHA Marmara Atölyesi Envanter Yönetim Sistemi')
w.p('Grup 19’da projeyi bireysel olarak hazırladım. Berkay Kerem Oltuluoğlu, 170524010.')
w.p('Verileri SQL Server’da tuttum. Python uygulaması pymssql ile SQL sorgularını doğrudan çalıştırıyor. HTML, CSS ve JavaScript ile hazırladığım arayüzde stokları listeleyip transfer yapabiliyorum.')

original[12].paragraph_format.space_before=Pt(9)
w=Writer(original[12])
url=public['url']
w.link('Proje ve raporlar',url)
w.link('SQL dosyaları',url+'/tree/main/sql')
w.link('Uygulama',url+'/tree/main/uygulama')

original[16].paragraph_format.space_before=Pt(9)
w=Writer(original[16])
w.p('Atölyede bir motor gerektiğinde hangi rafta olduğunu, hangi takıma ait olduğunu ve başka bir iş için ayrılıp ayrılmadığını bilmek gerekiyor. Projede bu üç bilgiyi tek ekranda bir araya getirdim.')
w.p('Örneğin kulüp rafında 13, Sabit Kanat dolabında 7 motor var. Toplam 20 motorun 2’si ayrıldığı için yeni bir işte 18 motor kullanılabilir. Transfer yapıldığında sistem her iki konumun stoklarını güncelliyor ve işlemi bir belgeyle kaydediyor.')
w.p('Malzeme ağacı, bir sistemin hangi parçalardan oluştuğunu gösteriyor. Örneğin bir kontrol kartı için 2 kondansatör gerekirken rafta 25 kondansatör bulunabiliyor. Bu iki miktarı ayrı kaydediyorum.')

w=Writer(original[17])
w.h('13 tablonun görevleri')
w.p('Aşağıdaki tabloda okunabilirlik için inventory_ ön ekini kısalttım. Tam adlar ve anahtarlar ER şemasında yer alıyor.')
w.table(['Tablolar','Aralarındaki ilişki'],[
('app_users, teams, team_assignments','Bir üye birden fazla takımda görev alabilir. Ara tablo her üye ve takım çifti için görevi saklar.'),
('categories, units, catalog_items','Her kart bir kategoriye ve bir ölçü birimine bağlıdır. Kategoriler üst kategoriye bağlanabilir.'),
('accounts, locations, stock_balances','Hesap kulübe veya takıma aittir. Her malzeme, hesap ve konum üçlüsü için tek bir bakiye bulunur. Konumlar raf ve dolap şeklinde gruplanabilir.'),
('stock_movements, stock_movement_lines','Belge kaynak ve hedef hesaplarla konumları belirtir. Bir belgenin birden fazla malzeme satırı olabilir.'),
('item_nodes, technical_specs','Bir kart birden fazla düğümde kullanılabilir. Her düğüm en fazla bir üst düğüme bağlanır. Her karta en fazla bir teknik özellik kaydı eklenebilir.')])
w.h('Normalizasyon')
w.p('1NF için bir hücreye yazılan takım listesini ayırdım. Artık her üyelik ayrı satırda tutuluyor.')
w.p('2NF için hareket belgesinin tarihini ve numarasını başlığa taşıdım. Satırdaki malzeme ve miktar, belge ile satır numarasının birlikte belirlediği kayda ait.')
w.p('3NF için kategori ve birim adlarını sözlük tablolarına taşıdım. Örneğin birim simgesi değiştiğinde tek bir satırı güncellemek yeterli.')
w.p('Birincil anahtarlar kayıtları tanımlar. Yabancı anahtarlar mevcut kayıtlara bağlanmayı sağlar. UNIQUE aynı stok yuvasının tekrarını, CHECK ise ayrılan miktarın mevcut stoğu aşmasını engeller.')

w=Writer(original[18])
w.picture('ER_01_stok.png','Şekil 1. Her üyelik bir üyeyi takıma, her bakiye bir malzemeyi hesaba ve konuma bağlar.',14.1)
w.picture('ER_02_hareket_agac.png','Şekil 2. Malzeme kartı, parça ağacı ile hareket satırlarında ortak kullanılır.',14.1)
w.p('Tam şemada 13 tablo, 19 yabancı anahtar ve tüm sütunlar gösterilmiştir. Kaynak ve hedef hesaplar ile konumlar ayrı bağlantılardır. Tam çizim gorseller/ER_tam_sema.pdf dosyasındadır.')

w=Writer(original[19])
ddl=(OUT/'sql/01_sema.sql').read_text(encoding='utf-8-sig')
for name,title in [('inventory_catalog_items','1. Malzeme kartı'),('inventory_technical_specs','2. Teknik özellikler')]:
 w.h(title)
 start=ddl.index('CREATE TABLE dbo.'+name+' (')
 w.code(ddl[start:ddl.index('\nGO',start)])
w.p('Malzeme kodu benzersizdir. Teknik özellik tablosunda catalog_item_id hem birincil hem yabancı anahtardır. Bu sayede aynı kart için ikinci bir teknik kayıt açılamaz.')

w=Writer(original[20])
w.p('Örnek bir birim ve kategori ekledim, birimin adını değiştirdim ve iki deneme kaydını sildim. OUTPUT her işlemin etkilediği satırı gösteriyor.')
for d in dml:
 w.h(d['id']+' · '+d['title'])
 w.code(d['sql'])
 for result in d['results']:w.table(result['columns'],result['rows'],small=True)
w=Writer(original[26])
answers=[
 ('Stokta bulunan malzemelerin kullanılabilir miktarını hesaplamak.','Beş malzeme döndü. İki yuvadaki 20 motordan 2’si ayrılmış. Kullanılabilir miktar 18 adet.'),
 ('Stokları hesaba ve ölçü birimine göre ayrı toplamak.','Kulüpte 148 adet malzemenin 136’sı kullanılabilir. Ayrıca 30 metre kablo bulunuyor. Sabit Kanat hesabında 7 motor var.'),
 ('En az iki üyesi olan aktif takımları bulmak.','Döner Kanat ve Sabit Kanat takımlarının her birinde 2 üye ve 1 yazılım sorumlusu var.'),
 ('Takımlara hangi malzemelerin aktarıldığını belge bazında saymak.','Sabit Kanat hesabına iki belgede 5 ve 2 olmak üzere toplam 7 motor aktarıldı.'),
 ('Kullanılabilir miktarı alt eşiğin altında kalan malzemeleri bulmak.','50 direnç ve 1 kontrol kartı eksik. LEFT JOIN stok kaydı olmayan kartları da getiriyor. COALESCE bunların miktarını sıfır kabul ediyor.')]
for i,q in enumerate(queries):
 w.h(q['id']+' · '+['Kullanılabilir stok','Hesap ve birim dağılımı','Takım üyeleri','Takım transferleri','Eksik malzemeler'][i],newpage=i in (1,3))
 w.p(answers[i][0])
 w.code(q['sql'])
 w.picture(q['id']+'_tablo.png','Şekil '+str(i+3)+'. '+answers[i][1],15.9)
w=Writer(original[30])
w.p('SQL Server’da tabloları kurup örnek verileri ekledim. Python tarafında pymssql ile bağlandım. Tarayıcı bir rapor seçtiğinde sunucu ilgili SQL sorgusunu çalıştırıyor ve sonucu tablo olarak gösteriyor.')
w.picture('arayuz_ozet.png','Şekil 8. S2 ekranında kulüp ve takım stokları ölçü birimlerine göre listelenir.',15.5)
w.p('S1–S5 düğmeleri beş raporu açıyor. Stok görünümünden her rafın bakiyesini, malzeme ağacından parçaların bağlı olduğu sistemi görebiliyorum. Transfer için iki konum, miktar ve belge numarası giriyorum. Sunucu bu değerleri saklı yordama parametre olarak iletiyor.')
w.picture('arayuz_hata.png','Şekil 9. Kullanılabilir miktarı aşan 999 adetlik transferi sistem reddetti.',15.5)

w=Writer(original[31])
w.p('Transaction, birlikte tamamlanması gereken işlemleri tek bir iş birimi olarak yürütür. Tüm adımlar başarılıysa COMMIT değişiklikleri kaydeder. Hata olursa ROLLBACK değişiklikleri geri alır.')
w.h('Kulüp rafından takım dolabına iki motor aktarımı')
w.code("EXEC dbo.usp_StokTransfer 1,5,2,N'FINAL-TR-001';")
w.table(['Konum','Önce','Sonra','Ayrılan','Kullanılabilir'],[['Kulüp / Raf A',15,13,2,11],['Takım dolabı',5,7,0,7],['Toplam',20,20,2,18]])
w.p('Yordam kaynak bakiyeyi 2 azaltıp hedef bakiyeyi 2 artırdı ve hareket belgesini kaydetti. Aynı belge numarasını yeniden denediğimde UNIQUE kısıtı belge eklemeyi engelledi. ROLLBACK iki bakiye değişikliğini de geri aldı. Stoklar 13 ve 7 olarak kaldı.')
w=Writer(original[32])
w.h('Kullanılabilir stok görünümü')
w.p('View, kaydedilmiş bir sorgunun sonucunu tablo gibi okumayı sağlar. Bu görünüm her stok yuvasındaki ayrılmış miktarı toplamdan düşer.')
w.code(meta['view']+'\nGO\nSELECT * FROM dbo.vw_KullanilabilirStok ORDER BY BakiyeId;')
w.picture('stock_tablo.png','Şekil 10. Görünüm altı stok yuvası döndürdü. Motorlar için 11 ve 7 adet kullanılabilir stok var.')
w.h('Stok transferi için saklı yordam',newpage=True)
w.p('Saklı yordam, veritabanında saklanan ve parametrelerle çağrılan SQL kodudur. Aşağıdaki yordam iki stok yuvasının aynı malzemeye ait olduğunu ve kullanılabilir miktarın yeterli olduğunu kontrol eder.')
w.code("EXEC dbo.usp_StokTransfer 1,5,2,N'FINAL-TR-001';")
w.p('10. sorudaki işlemin çıktısı FINAL-TR-001, 2.000 ve COMMIT oldu. Yordamın kullandığı iki sıra nesnesi sql/07_stored_procedure.sql dosyasında tanımlıdır.')
# SQL içeriğini koruyarak kısa devam satırlarını birleştir.
proc=meta['procedure']
compact=[]
for part in proc.splitlines():
 if part.strip().startswith('--'):
  continue
 if compact and len(compact[-1])+len(part.strip())<87 and (compact[-1].endswith(',') or part.strip().startswith(('WHERE ','FROM ','THROW 51','THEN ','OR '))):
  compact[-1]+=' '+part.strip()
 else:
  compact.append(part)
w.code('\n'.join(compact))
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
