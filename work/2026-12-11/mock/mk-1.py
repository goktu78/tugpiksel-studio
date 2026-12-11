import subprocess
S='/home/claude/tugpiksel-studio/studio/scripts/mock.py'
W,H=1600,1000
CSS="""*{margin:0;padding:0;box-sizing:border-box}body{width:1600px;height:1000px;overflow:hidden;font-family:'Segoe UI','Inter',sans-serif;background:#fff;font-size:22px;color:#222}
.tb{height:46px;background:#217346;color:#fff;display:flex;align-items:center;padding:0 20px;font-size:20px;gap:16px}.tb b{font-weight:600}
.tabs{height:44px;background:#F3F3F3;display:flex;gap:30px;align-items:flex-end;padding:0 24px;font-size:20px;border-bottom:1px solid #ddd}
.tabs div{padding-bottom:10px}.tabs .on{color:#217346;font-weight:700;border-bottom:4px solid #217346}
.rib{height:110px;background:#F8F8F8;border-bottom:1px solid #d6d6d6;display:flex;align-items:center;padding:0 24px;gap:26px;font-size:18px;color:#444}
.rb{display:flex;flex-direction:column;align-items:center;gap:6px;padding:8px 12px;border-radius:6px}.rb i{width:42px;height:42px;border-radius:8px;background:#dfe9e2;display:block}
.rb.hl{background:#CFE6D6;outline:2px solid #217346}
.fb{height:46px;display:flex;align-items:center;border-bottom:1px solid #d6d6d6;font-size:21px}.fb .nm{width:120px;border-right:1px solid #d6d6d6;padding-left:14px;height:100%;display:flex;align-items:center}
.fb .fx{padding:0 16px;color:#777;font-style:italic;border-right:1px solid #d6d6d6}.fb .f{padding-left:16px;font-family:Consolas,'JetBrains Mono',monospace}
table{border-collapse:collapse;font-size:22px}td,th{border:1px solid #E1E1E1;height:48px;padding:0 12px;white-space:nowrap}
th{background:#F3F3F3;color:#555;font-weight:500;text-align:center}th.rn{width:56px}
.sel{outline:3px solid #217346;outline-offset:-2px}.gh{color:#9a9a9a}.hd{font-weight:700}.ok{background:#E8F3EC}
.dlg{position:absolute;left:250px;top:250px;width:1100px;height:640px;background:#fff;border-radius:10px;box-shadow:0 20px 60px rgba(0,0,0,.35);border:1px solid #ccc}
.dlg h3{font-size:26px;padding:22px 28px;border-bottom:1px solid #e5e5e5;font-weight:600}
.btn{position:absolute;right:28px;bottom:24px;background:#217346;color:#fff;padding:14px 34px;border-radius:6px;font-size:22px;font-weight:600}
.menu{position:absolute;background:#fff;border:1px solid #ccc;box-shadow:0 8px 24px rgba(0,0,0,.18);font-size:21px}.menu div{padding:14px 26px}.menu .h{background:#E6F2EA}
"""
def chrome(tab, rib, nm, f, body, extra=''):
    tabs=''.join(f"<div class={'on' if t==tab else ''}>{t}</div>" for t in ['Dosya','Giriş','Ekle','Sayfa Düzeni','Formüller','Veri','Gözden Geçir','Görünüm'])
    ribs=''.join(f"<div class='rb {c}'><i></i>{n}</div>" for n,c in rib)
    return f"<html><head><meta charset=utf-8><style>{CSS}</style></head><body><div class=tb><b>Excel</b> Kitap1</div><div class=tabs>{tabs}</div><div class=rib>{ribs}</div><div class=fb><div class=nm>{nm}</div><div class=fx>fx</div><div class=f>{f}</div></div>{body}{extra}</body></html>"
def grid(cols, rows, sel=None, widths=None):
    h="<table><tr><th class=rn></th>"+''.join(f"<th style='width:{(widths or {}).get(c,200)}px'>{c}</th>" for c in cols)+"</tr>"
    for i,r in enumerate(rows,1):
        h+=f"<tr><th class=rn>{i}</th>"
        for j,v in enumerate(r):
            cls=v[1] if isinstance(v,tuple) else ''; v=v[0] if isinstance(v,tuple) else v
            if sel==(i,j): cls+=' sel'
            h+=f"<td class='{cls}'>{v}</td>"
        h+="</tr>"
    return h+"</table>"
names=[('Ayşe Yılmaz','Ayşe'),('Mehmet Kaya','Mehmet'),('Zeynep Demir','Zeynep'),('Emre Şahin','Emre'),('Elif Çelik','Elif'),('Can Arslan','Can'),('Selin Koç','Selin'),('Burak Aydın','Burak'),('Deniz Öztürk','Deniz'),('Ece Kurt','Ece'),('Mert Özdemir','Mert')]
GR=[('Yapıştır',''),('Kopyala',''),('Kalın',''),('Hizalama',''),('Koşullu Biçimlendirme',''),('Hızlı Doldurma','hl')]
def ff(done):
    rows=[[('Ad Soyad','hd'),('Ad','hd'),'','']]
    for k,(a,b) in enumerate(names):
        rows.append([a,(b,'ok' if done and k>0 else '') if (done or k==0) else '', '',''])
    return grid(['A','B','C','D'],rows,sel=(2,1) if not done else (3,1),widths={'A':300,'B':220})
pages={}
pages['x1a']=chrome('Giriş',GR[:-1]+[('Hızlı Doldurma','')],'B2','Ayşe',ff(False))
pages['x1b']=chrome('Giriş',GR,'B3','Mehmet',ff(True))
VR=[('Veri Al',''),('Resimden','hl'),('Tümünü Yenile',''),('Sırala',''),('Filtre',''),('Metni Sütunlara Dönüştür',''),('Hızlı Doldurma','')]
empty=grid(['A','B','C','D','E'],[['']*5 for _ in range(14)],sel=(1,0))
pages['x2a']=chrome('Veri',VR,'A1','',empty,"<div class=menu style='left:150px;top:200px'><div class=h>Dosyadan Resim</div><div>Panodan Resim</div></div>")
paper="<div style='position:absolute;left:30px;top:90px;width:500px;height:470px;background:#f4efe3;transform:rotate(-2deg);box-shadow:0 4px 14px rgba(0,0,0,.2);padding:30px;font-family:\"Comic Sans MS\",cursive;font-size:24px;line-height:2'>Ürün &nbsp;&nbsp; Adet &nbsp;&nbsp; Fiyat<br>Kalem &nbsp;&nbsp;&nbsp; 40 &nbsp;&nbsp;&nbsp; 12,50<br>Defter &nbsp;&nbsp; 25 &nbsp;&nbsp;&nbsp; 45,00<br>Silgi &nbsp;&nbsp;&nbsp;&nbsp; 60 &nbsp;&nbsp;&nbsp; 8,00<br>Cetvel &nbsp;&nbsp; 15 &nbsp;&nbsp;&nbsp; 20,00<br>Makas &nbsp;&nbsp; 10 &nbsp;&nbsp;&nbsp; 65,00</div>"
tbl="<div style='position:absolute;left:580px;top:110px'>"+grid(['A','B','C'],[[('Ürün','hd'),('Adet','hd'),('Fiyat','hd')],['Kalem','40','12,50'],['Defter','25','45,00'],['Silgi','60','8,00'],['Cetvel','15','20,00'],['Makas','10','65,00']],widths={'A':170,'B':120,'C':130})+"</div>"
pages['x2b']=chrome('Veri',VR,'A1','',empty,f"<div style='position:absolute;inset:0;background:rgba(0,0,0,.25)'></div><div class=dlg><h3>Resimden Veri</h3>{paper}{tbl}<div class=btn>Veri Ekle</div></div>")
FR=[('İşlev Ekle',''),('Otomatik Toplam',''),('Arama ve Başvuru','hl'),('Metin',''),('Tarih ve Saat',''),('Ad Yöneticisi','')]
rows=[[('Ürün','hd'),('Kategori','hd'),('Fiyat','hd'),'',('Aranan','hd'),('Fiyat','hd')],['Elma','Meyve','12,00','','Ekmek',('15,00','ok')],['Armut','Meyve','18,00','','',''],['Havuç','Sebze','9,00','','',''],['Ekmek','Fırın','15,00','','',''],['Süt','Süt Ürünü','32,00','','','']]
g3=grid(['A','B','C','D','E','F'],rows+[['']*6 for _ in range(8)],sel=(2,5),widths={'A':180,'B':200,'C':150,'D':80,'E':180,'F':150})
pages['x3a']=chrome('Formüller',FR,'F2','=ÇAPRAZARA(E2;A2:A6;C2:C6;"Bulunamadı")',g3)
for k,v in pages.items():
    open(k+'.html','w').write(v); subprocess.run(['python3',S,k+'.html',k+'.png','--w',str(W),'--h',str(H)],check=True,capture_output=True)
from PIL import Image
sh=Image.new('RGB',(1600,1500),'gray')
for i,k in enumerate(pages):
    im=Image.open(k+'.png');im.thumbnail((800,500));sh.paste(im,((i%2)*800,(i//2)*500))
sh.save('sheet.png')
for k in ['x1a','x1b','x3a']:
    Image.open(k+'.png').crop((0,0,1100,720)).save(k+'.png')
for k in ['x2a']:
    Image.open(k+'.png').crop((0,0,1100,720)).save(k+'.png')
print('ok')
