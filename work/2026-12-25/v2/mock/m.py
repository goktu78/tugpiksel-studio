import subprocess
BASE="""<html><head><meta charset=utf-8><style>*{box-sizing:border-box;margin:0;padding:0}body{width:1080px;height:2340px;font-family:-apple-system,'Inter',sans-serif;background:%s;overflow:hidden;position:relative;color:#000}
.sb{height:140px;display:flex;justify-content:space-between;align-items:flex-end;padding:0 80px 20px;font-size:44px;font-weight:600}
.nav{display:flex;justify-content:space-between;align-items:center;padding:30px 44px;font-size:46px;color:#007AFF}
.nav b{color:#000;font-weight:600}
h1{font-size:86px;font-weight:700;padding:10px 44px 30px}
.grp{background:#fff;margin:0 40px;border-radius:28px;overflow:hidden}
.row{display:flex;justify-content:space-between;align-items:center;padding:0 40px;height:120px;font-size:44px;border-bottom:2px solid #e5e5ea}
.row:last-child{border-bottom:0}.ch{color:#c4c4c7}.vl{color:#8a8a8e}
.hdr{font-size:34px;color:#6d6d72;padding:40px 80px 14px}
.tg{width:130px;height:80px;border-radius:40px;background:#34C759;position:relative}.tg:after{content:'';position:absolute;top:5px;left:55px;width:70px;height:70px;border-radius:50%%;background:#fff}
.kb{position:absolute;left:0;right:0;bottom:0;height:930px;background:#d1d3d9;padding:0 8px}
.sug{height:120px;display:flex;align-items:center;justify-content:center;font-size:40px;border-bottom:2px solid #bbb;margin:0 -8px 20px;background:#d1d3d9}
.kr{display:flex;justify-content:center;gap:14px;margin:18px 0}.k{width:76px;height:130px;background:#fff;border-radius:14px;font-size:54px;display:flex;align-items:center;justify-content:center;box-shadow:0 3px 0 #888}
</style></head><body>%s</body></html>"""
ADDR="ayse.yilmaz.tasarim1@gmail.com"
sb="<div class=sb><span>19:04</span><span>▮▮ ◠ ▭</span></div>"
def kb(sug):
    rows=["qwertyuıopğü","asdfghjklşi","zxcvbnmöç"]
    s="<div class=kb><div class=sug>"+sug+"</div>"
    for r in rows: s+="<div class=kr>"+"".join(f"<div class=k>{c}</div>" for c in r)+"</div>"
    s+="<div class=kr><div class=k style='width:200px;font-size:36px'>123</div><div class=k style='width:520px;font-size:36px'>boşluk</div><div class=k style='width:200px;font-size:36px;background:#007AFF;color:#fff'>Gönder</div></div></div>"
    return s
def mail(to,sug):
    return sb+"<div class=nav><span>Vazgeç</span><b>Yeni İleti</b><span style='width:80px;height:80px;border-radius:50%;background:#007AFF;color:#fff;text-align:center;line-height:80px'>↑</span></div><div style='background:#fff;margin-top:20px'>"+"".join(f"<div style='padding:40px 44px;font-size:44px;border-bottom:2px solid #e5e5ea'><span style='color:#8a8a8e'>{a}</span> {b}</div>" for a,b in [("Kime:",to),("Bilgi/Gizli:",""),("Konu:","Teklif dosyası")])+"</div><div style='padding:40px 44px;font-size:44px;color:#333;line-height:1.5'>Merhaba,<br>teklif dosyasını ekte gönderiyorum.</div>"+kb(sug)
t1=mail("ep<span style='display:inline-block;width:4px;height:52px;background:#007AFF;vertical-align:middle'></span>","<span style='color:#8a8a8e'>“ep”</span><span style='margin:0 50px;color:#bbb'>|</span><b style='font-weight:600'>"+ADDR+"</b>")
t2=mail("<span style='color:#007AFF'>"+ADDR+"</span>","<span>ve</span><span style='margin:0 60px;color:#bbb'>|</span><span>adresine</span><span style='margin:0 60px;color:#bbb'>|</span><span>de</span>")
klav=sb+"<div class=nav><span>‹ Genel</span><b>Klavye</b><span style='width:80px'></span></div><div class=grp style='margin-top:30px'>"+"".join(f"<div class=row><span>{a}</span><span class=vl>{b} <span class=ch>›</span></span></div>" for a,b in [("Klavyeler","2"),("Metin Değişimi",""),("Tek Elle Klavye","Kapalı")])+"</div><div class=hdr>TÜM KLAVYELER</div><div class=grp>"+"".join(f"<div class=row><span>{a}</span><span class=tg></span></div>" for a in ["Otomatik Büyük Harf","Otomatik Düzeltme","Yazımı Denetle","Büyük Harf Kilidi","Tahmin Metni","Kestirmeler"])+"</div>"
mdl=sb+"<div class=nav><span>‹ Klavye</span><b>Metin Değişimi</b><span style='font-size:70px'>+</span></div><div style='margin:20px 40px 30px;background:#e3e3e8;border-radius:24px;padding:26px 30px;font-size:42px;color:#8a8a8e'>⌕ Ara</div><div class=grp>"+"".join(f"<div class=row style='height:150px'><div><div>{a}</div><div style='font-size:34px;color:#8a8a8e;margin-top:6px'>{b}</div></div></div>" for a,b in [("Yoldayım!","yldym")])+"</div>"
add=sb+"<div class=nav><span>‹ Geri</span><b>Metin Değişimi</b><span style='font-weight:600'>Kaydet</span></div><div class=grp style='margin-top:40px'><div class=row style='height:140px'><span style='width:300px'>İfade</span><span style='flex:1;font-size:40px'>"+ADDR+"</span></div><div class=row style='height:140px'><span style='width:300px'>Kestirme</span><span style='flex:1'>ep</span></div></div>"+kb("<span>ep</span>")
gb="<div style='height:110px;display:flex;justify-content:space-between;align-items:center;padding:0 60px;font-size:40px;font-weight:500;font-family:Roboto,Inter'><span>19:05</span><span>▾ ◢ ▮</span></div><div style='display:flex;align-items:center;gap:40px;padding:40px 50px;font-size:56px;font-family:Roboto,Inter'>← <span style='flex:1'>Kişisel sözlük</span></div><div style='padding:20px 60px 10px;font-size:38px;color:#3F5F90;font-weight:500;font-family:Roboto,Inter'>Türkçe (Türkiye)</div><div style='margin:30px 50px;border:4px solid #3F5F90;border-radius:16px;padding:36px;font-size:44px;font-family:Roboto,Inter'>"+ADDR+"</div><div style='margin:30px 50px;border:3px solid #999;border-radius:16px;padding:36px;font-size:44px;font-family:Roboto,Inter'><div style='font-size:30px;color:#555;margin:-56px 0 20px;background:#fff;width:fit-content;padding:0 10px'>Kısayol</div>ep</div>"
for n,bg,b in [("t1","#fff",t1),("t2","#fff",t2),("klav","#F2F2F7",klav),("mdl","#F2F2F7",mdl),("add","#F2F2F7",add),("gb","#fff",gb)]:
    open(n+".html","w").write(BASE%(bg,b))
    subprocess.run(["python3","/home/claude/tugpiksel-studio/studio/scripts/mock.py",n+".html","../"+n+".png","--w","1080","--h","2340"],check=True)
