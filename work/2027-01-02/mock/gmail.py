# Gmail yeniden oluşturmaları (adlar Gmail Yardım TR: Gönderme zamanı planla, Göndermeyi Geri Al 5/10/20/30 sn, İleti gönderildi · Geri al · İletiyi göster)
import subprocess, sys, os
MOCK="/home/claude/tugpiksel-studio/studio/scripts/mock.py"; OUT=sys.argv[1]
CSS="""*{box-sizing:border-box;margin:0;padding:0}body{width:1100px;height:700px;font-family:'Inter','Roboto',sans-serif;background:#f6f8fc;overflow:hidden;color:#1f1f1f;position:relative}
.top{height:64px;display:flex;align-items:center;gap:18px;padding:0 20px;font-size:22px}.srch{flex:1;max-width:620px;height:46px;border-radius:23px;background:#eaf1fb;display:flex;align-items:center;padding:0 20px;font-size:16px;color:#555}
.side{position:absolute;left:0;top:64px;width:220px;padding:10px 12px;font-size:15px}.side div{padding:9px 16px;border-radius:0 18px 18px 0}.side .on{background:#d3e3fd;font-weight:600}
.cmp{display:inline-block;background:#c2e7ff;border-radius:16px;padding:16px 22px;font-weight:600;margin:0 0 12px 4px}
.main{position:absolute;left:232px;top:64px;right:14px;bottom:14px;background:#fff;border-radius:16px;padding:22px 30px}
.row{display:flex;gap:18px;padding:11px 0;border-bottom:1px solid #f1f3f4;font-size:15px}.row b{width:160px}
.win{position:absolute;right:30px;bottom:0;width:560px;height:470px;background:#fff;border-radius:12px 12px 0 0;box-shadow:0 8px 30px rgba(0,0,0,.28);overflow:hidden}
.wh{background:#f2f6fc;padding:12px 16px;font-size:15px;font-weight:600}.f{padding:10px 16px;border-bottom:1px solid #eee;font-size:15px;color:#444}
.send{position:absolute;left:16px;bottom:16px;display:flex}.send span{background:#0b57d0;color:#fff;padding:10px 20px;font-weight:600;font-size:15px}.send span:first-child{border-radius:18px 0 0 18px}.send span:last-child{border-radius:0 18px 18px 0;border-left:1px solid #5a8ee6;padding:10px 12px}
.menu{position:absolute;background:#fff;border-radius:6px;box-shadow:0 6px 20px rgba(0,0,0,.25);padding:8px 0;font-size:16px}.menu div{padding:11px 20px}.menu .on{background:#e8eaed}
.set{font-size:15px}.set td{padding:14px 10px;border-bottom:1px solid #eee;vertical-align:top}.set td:first-child{font-weight:600;width:220px}
.dd{display:inline-block;border:1px solid #c4c7c5;border-radius:4px;padding:5px 30px 5px 10px;position:relative}.dd:after{content:'▾';position:absolute;right:9px}
.toast{position:absolute;left:24px;bottom:24px;background:#303030;color:#fff;border-radius:6px;padding:16px 22px;font-size:16px;display:flex;gap:28px;box-shadow:0 4px 14px rgba(0,0,0,.35)}.toast b{color:#a8c7fa}
"""
def shell(main,extra=""):
    side="<div class=side><div class=cmp>✎ Oluştur</div><div class=on>Gelen Kutusu</div><div>Yıldızlı</div><div>Ertelenenler</div><div>Gönderilmiş</div><div>Zamanlanmış</div><div>Taslaklar</div></div>"
    return f"<div class=top>☰ <b style='color:#444'>Gmail</b><div class=srch>Postalarda arayın</div></div>{side}<div class=main>{main}</div>{extra}"
INBOX="".join(f"<div class=row><b>{a}</b>{s}</div>" for a,s in [("Ayşe Kaya","Proje sunumu - son hali ekte"),("Okul","Dönem sonu takvimi"),("Banka","Ekstre bilgilendirmesi"),("Mehmet","Cumartesi maç?"),("Kargo","Siparişiniz yola çıktı"),("Ece","Fotoğraflar"),("Staj","Başvurunuz alındı")])
def send():
    w=("<div class=win><div class=wh>Yeni İleti</div><div class=f>Alıcılar: hoca@okul.edu.tr</div><div class=f>Konu: Ödev teslimi</div>"
       "<div style='padding:14px 16px;font-size:15px;line-height:1.5'>Merhaba Hocam,<br>Dönem ödevim ekte. İyi çalışmalar.</div>"
       "<div class=send><span>Gönder</span><span>▾</span></div>"
       "<div class=menu style='left:60px;bottom:64px;width:260px'><div class=on>🕒 Gönderme zamanı planla</div></div></div>")
    return shell(INBOX,w)
def undo():
    t=("<div style='font-size:22px;margin-bottom:14px'>Ayarlar</div><div style='display:flex;gap:26px;font-size:15px;border-bottom:1px solid #ddd;padding-bottom:10px;margin-bottom:6px'><b style='color:#0b57d0'>Genel</b><span>Etiketler</span><span>Gelen Kutusu</span><span>Filtreler ve Engellenen Adresler</span></div>"
       "<table class=set><tr><td>Dil:</td><td>Gmail görüntüleme dili: Türkçe</td></tr>"
       "<tr><td>Maksimum sayfa boyutu:</td><td>Sayfa başına <span class=dd>50</span> ileti dizisi göster</td></tr>"
       "<tr style='background:#e8f0fe'><td>Göndermeyi Geri Al:</td><td>Gönderme iptal süresi: <span class=dd>30</span> saniye</td></tr>"
       "<tr><td>Varsayılan yanıt davranışı:</td><td>● Yanıtla   ○ Tümünü yanıtla</td></tr></table>"
       "<div style='position:absolute;left:30px;bottom:20px;background:#0b57d0;color:#fff;border-radius:4px;padding:9px 18px;font-size:15px'>Değişiklikleri kaydet</div>")
    return shell(t)
def toast():
    return shell(INBOX,"<div class=toast>İleti gönderildi.<b>Geri al</b><b>İletiyi göster</b>✕</div>")
for n,f in [("g_send",send),("g_undo",undo),("g_toast",toast)]:
    open(n+".html","w").write(f"<html><head><meta charset=utf-8><style>{CSS}</style></head><body>{f()}</body></html>")
    subprocess.run(["python3",MOCK,n+".html",os.path.join(OUT,n+".png"),"--w","1100","--h","700"],check=True)
