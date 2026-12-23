import subprocess
BASE="""<html><head><meta charset=utf-8><style>*{box-sizing:border-box;margin:0;padding:0}body{width:1080px;height:2340px;font-family:'Inter',Roboto,sans-serif;background:%s;overflow:hidden;position:relative;color:#1f1f1f}
.sb{height:110px;display:flex;justify-content:space-between;align-items:center;padding:0 60px;font-size:40px;font-weight:600}
</style></head><body>%s</body></html>"""
home = """<div class=sb><span>13:05</span><span>▾ ◢ ▮</span></div>
<div style="margin:30px 44px;height:140px;border-radius:70px;background:#e9eef6;display:flex;align-items:center;padding:0 50px;font-size:46px;color:#444">☰ &nbsp;&nbsp; Drive'da arayın</div>
<div style="padding:30px 60px;font-size:50px;font-weight:600">Önerilen</div>
""" + "".join(f"""<div style="display:flex;align-items:center;padding:34px 60px;font-size:44px"><div style="width:96px;height:96px;border-radius:18px;background:{c};margin-right:44px"></div><div><div>{n}</div><div style="font-size:34px;color:#666;margin-top:10px">{d}</div></div></div>""" for n,c,d in [("Ders notları.pdf","#e8453c","Bugün açtınız"),("Kira sözleşmesi.pdf","#e8453c","Dün açtınız"),("Bütçe 2027","#1fa463","Geçen hafta düzenlediniz"),("Tatil fotoğrafları","#8a8f98","Klasör"),("Özgeçmiş","#4285f4","3 Ara'da düzenlediniz")]) + """
<div style="position:absolute;right:64px;bottom:430px;width:150px;height:150px;border-radius:40px;background:#dfe8fb;display:flex;align-items:center;justify-content:center;box-shadow:0 6px 18px rgba(0,0,0,.18)"><svg width=70 height=70 viewBox="0 0 24 24"><path fill="#0b57d0" d="M9 3 7.2 5H4a2 2 0 0 0-2 2v11a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-3.2L15 3H9zm3 14a4.5 4.5 0 1 1 0-9 4.5 4.5 0 0 1 0 9z"/></svg></div>
<div style="position:absolute;right:64px;bottom:230px;width:180px;height:170px;border-radius:44px;background:#c2e7ff;display:flex;align-items:center;justify-content:center;font-size:90px;color:#0b57d0;box-shadow:0 6px 18px rgba(0,0,0,.18)">+</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:190px;background:#f3f6fc;display:flex;justify-content:space-around;align-items:center;font-size:34px;color:#444"><span>Ana sayfa</span><span>Yıldızlı</span><span>Paylaşılanlar</span><span>Dosyalar</span></div>"""
doc = """<div style="position:absolute;left:150px;top:%dpx;width:780px;height:1010px;background:#fff;box-shadow:0 10px 40px rgba(0,0,0,.35);padding:70px 60px;font-size:30px;color:#333;line-height:1.6;transform:rotate(%sdeg)"><div style="font-size:46px;font-weight:700;margin-bottom:40px">KİRA SÖZLEŞMESİ</div>%s</div>"""
lines = "".join('<div style="height:22px;background:#d9d9d9;margin:26px 0;width:%d%%"></div>' % w for w in [100,92,97,85,100,70,95,88,100,60,93,99,80])
review = """<div class=sb style="color:#fff"><span>13:06</span><span>▾ ◢ ▮</span></div>
<div style="display:flex;justify-content:space-between;align-items:center;padding:20px 50px;color:#fff;font-size:44px"><span>✕</span><span>1/1</span><span></span></div>""" + doc % (300, "0", lines) + """
<div style="position:absolute;left:0;right:0;bottom:250px;display:flex;justify-content:space-around;color:#fff;font-size:32px;text-align:center">""" + "".join(f"<div><div style='font-size:64px'>{i}</div>{t}</div>" for i,t in [("⟲","Kırp"),("✦","Filtre"),("⌫","Temizle"),("⟳","Yeniden çek"),("🗑","Sil")]) + """</div>
<div style="position:absolute;left:60px;bottom:70px;width:150px;height:150px;border-radius:40px;background:#3c4043;color:#fff;font-size:90px;display:flex;align-items:center;justify-content:center">+</div>
<div style="position:absolute;right:60px;bottom:80px;padding:38px 80px;border-radius:70px;background:#a8c7fa;color:#062e6f;font-size:48px;font-weight:600">Bitti</div>"""
save = """<div class=sb><span>13:06</span><span>▾ ◢ ▮</span></div>
<div style="padding:30px 60px;font-size:56px;font-weight:600">✕ &nbsp; Dokümanı kaydet</div>
<div style="margin:50px 60px 0;font-size:36px;color:#555">Dosya adı</div>
<div style="margin:16px 60px;border:3px solid #0b57d0;border-radius:16px;padding:40px;font-size:48px">Kira sözleşmesi</div>
<div style="margin:60px 60px 0;font-size:36px;color:#555">Biçim</div>
<div style="display:flex;margin:20px 60px;gap:30px"><div style="padding:30px 70px;border-radius:24px;background:#c2e7ff;font-size:46px;font-weight:600">✓ .pdf</div><div style="padding:30px 70px;border-radius:24px;border:3px solid #ccc;font-size:46px">.jpg</div></div>
<div style="margin:60px 60px 0;font-size:36px;color:#555">Konum</div>
<div style="margin:16px 60px;padding:40px;border-radius:16px;background:#f1f3f4;font-size:46px">📁 Drive'ım</div>
<div style="position:absolute;right:60px;bottom:120px;padding:38px 90px;border-radius:70px;background:#0b57d0;color:#fff;font-size:50px;font-weight:600">Kaydet</div>"""
for name,bg,body in [("home","#ffffff",home),("review","#202124",review),("save","#ffffff",save)]:
    open(f"{name}.html","w").write(BASE % (bg, body))
    subprocess.run(["python3","/home/claude/tugpiksel-studio/studio/scripts/mock.py",f"{name}.html",f"../{name}.png","--w","1080","--h","2340"],check=True)
