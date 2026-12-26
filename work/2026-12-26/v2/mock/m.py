import subprocess
BASE="""<html><head><meta charset=utf-8><style>*{box-sizing:border-box;margin:0;padding:0}body{width:1080px;height:2340px;font-family:'Inter',Roboto,sans-serif;background:#fff;overflow:hidden;position:relative;color:#1f1f1f}
.sb{height:110px;display:flex;justify-content:space-between;align-items:center;padding:0 60px;font-size:40px;font-weight:600}
.top{display:flex;align-items:center;gap:30px;padding:20px 50px 30px;font-size:46px}
.tabs{display:flex;gap:56px;padding:0 50px;font-size:38px;color:#444;border-bottom:2px solid #e0e0e0;white-space:nowrap}
.tabs span{padding:26px 0}.on{color:#0b57d0;border-bottom:8px solid #0b57d0;font-weight:600}
h1{font-size:62px;font-weight:500;padding:60px 50px 20px}
.card{margin:30px 40px;border:2px solid #dadce0;border-radius:36px;padding:44px}
.card h2{font-size:46px;font-weight:500;margin-bottom:14px}.sub{font-size:34px;color:#5f6368;line-height:1.4}
.dev{display:flex;align-items:center;gap:36px;padding:34px 0;border-bottom:2px solid #eee;font-size:40px}
.di{width:96px;height:96px;border-radius:50%;background:#e8f0fe;color:#0b57d0;display:flex;align-items:center;justify-content:center;font-size:50px;flex:none}
.link{color:#0b57d0;font-size:40px;font-weight:600;padding-top:34px}
.av{width:90px;height:90px;border-radius:50%;background:#7b5cd6;color:#fff;text-align:center;line-height:90px;font-weight:700;margin-left:auto}
</style></head><body>%s</body></html>"""
sb="<div class=sb><span>19:02</span><span>▾ ◢ ▮</span></div>"
top="<div class=top>✕ <span style='font-weight:500'>Google Hesabı</span><span class=av>A</span></div>"
tabs=lambda on: "<div class=tabs>"+"".join(f"<span class={'on' if t==on else ''}>{t}</span>" for t in ["Ana Sayfa","Kişisel bilgiler","Veri ve gizlilik","Güvenlik ve oturum açma"])+"</div>"
devs=[("📱","Android telefon","İstanbul · Bu cihaz"),("💻","Windows bilgisayar","İstanbul · 2 saat önce"),("📟","Eski tablet","Ankara · 3 ay önce"),("📱","Bilinmeyen telefon","Farklı bir konum · Dün")]
home=sb+top+tabs("Ana Sayfa")+"<div style='text-align:center;padding:70px 0 30px'><div style='width:220px;height:220px;border-radius:50%;background:#7b5cd6;color:#fff;font-size:110px;line-height:220px;margin:0 auto;font-weight:700'>A</div><div style='font-size:60px;margin-top:40px'>Ayşe Yılmaz</div><div style='font-size:36px;color:#5f6368;margin-top:10px'>ayse.yilmaz@gmail.com</div></div><div class=card><h2>Güvenlik önerileri bulundu</h2><div class=sub>Güvenlik Kontrolü'nde önerilen işlemlere göz atın</div><div class=link>Hesabı koruyun</div></div><div class=card><h2>Gizlilik önerileri</h2><div class=sub>Gizlilik Kontrolü'nü yapın</div></div>"
sec=sb+top+tabs("Güvenlik ve oturum açma").replace('<div class=tabs>','<div class=tabs style="margin-left:-420px">')+"<h1>Güvenlik ve oturum açma</h1><div class=card><h2>Cihazlarınız</h2><div class=sub>Şu anda oturum açtığınız cihazlar</div>"+"".join(f"<div class=dev><span class=di>{i}</span><div>{n}<div class=sub>{s}</div></div></div>" for i,n,s in devs[:3])+"<div class=link>Tüm cihazları yönet</div></div>"
lst=sb+"<div class=top>← <span style='font-weight:500'>Cihazlarınız</span></div><div style='padding:10px 50px 30px;font-size:36px;color:#5f6368;line-height:1.4'>Google Hesabınızda oturumu açık olan cihazlar</div>"+"<div style='padding:0 50px'>"+"".join(f"<div class=dev style='{'background:#fce8e6;border-radius:30px;padding:34px 24px' if n.startswith('Bilinmeyen') else ''}'><span class=di>{i}</span><div style='flex:1'>{n}<div class=sub>{s}</div></div><span style='font-size:50px;color:#5f6368'>›</span></div>" for i,n,s in devs)+"</div>"
det=sb+"<div class=top>← <span style='font-weight:500'>Bilinmeyen telefon</span></div><div style='text-align:center;padding:60px 0'><div class=di style='width:200px;height:200px;font-size:100px;margin:0 auto'>📱</div><div style='font-size:52px;margin-top:40px'>Bilinmeyen telefon</div><div class=sub style='margin-top:14px'>Farklı bir konum · Dün</div></div><div class=card><div class=sub>Bu cihazda Google Hesabınızda oturum açıldı. Cihazı tanımıyorsanız oturumu kapatın.</div><div style='margin-top:50px;text-align:center'><span style='display:inline-block;border:3px solid #dadce0;border-radius:60px;padding:30px 70px;font-size:44px;font-weight:600;color:#d93025'>Oturumu kapat</span></div></div>"
for n,b in [("home",home),("sec",sec),("lst",lst),("det",det)]:
    open(n+".html","w").write(BASE.replace("%s",b))
    subprocess.run(["python3","/home/claude/tugpiksel-studio/studio/scripts/mock.py",n+".html","../"+n+".png","--w","1080","--h","2340"],check=True)
