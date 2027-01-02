# Windows 11 Ayarlar yeniden oluşturmaları (menü adları Microsoft Destek TR sayfalarından)
import subprocess, sys, os
MOCK="/home/claude/tugpiksel-studio/studio/scripts/mock.py"
OUT=sys.argv[1] if len(sys.argv)>1 else "."
BASE="""<html><head><meta charset=utf-8><style>*{box-sizing:border-box;margin:0;padding:0}body{width:1600px;height:1000px;font-family:'Segoe UI','Inter',sans-serif;background:#f3f3f3;overflow:hidden;color:#1b1b1b;display:flex}
.side{width:380px;padding:30px 18px}.side .me{display:flex;gap:16px;align-items:center;margin:10px 10px 30px}.av{width:64px;height:64px;border-radius:50%;background:#8764b8;color:#fff;text-align:center;line-height:64px;font-size:28px;font-weight:600}
.srch{background:#fff;border:1px solid #e0e0e0;border-bottom:2px solid #8a8a8a;border-radius:6px;padding:10px 14px;font-size:18px;color:#777;margin:0 8px 18px}
.it{padding:11px 18px;font-size:19px;border-radius:6px;margin:2px 0;display:flex;gap:14px}.it.on{background:#e9e9e9;font-weight:600;position:relative}.it.on:before{content:'';position:absolute;left:0;top:12px;bottom:12px;width:4px;border-radius:2px;background:#005fb8}
.main{flex:1;padding:34px 46px}.bc{font-size:36px;font-weight:600;margin-bottom:26px}.bc span{color:#5f5f5f;font-weight:400}
.card{background:#fbfbfb;border:1px solid #e5e5e5;border-radius:8px;padding:20px 24px;margin-bottom:5px;display:flex;align-items:center;gap:20px;font-size:19px}
.card .t{flex:1}.card .s{font-size:15px;color:#5f5f5f;margin-top:3px}
.tg{width:44px;height:22px;border-radius:11px;border:1.5px solid #5f5f5f;position:relative;flex:none}.tg:after{content:'';position:absolute;top:4px;left:5px;width:11px;height:11px;border-radius:50%;background:#5f5f5f}
.tg.on{background:#005fb8;border-color:#005fb8}.tg.on:after{left:26px;background:#fff}
h3{font-size:20px;font-weight:600;margin:24px 0 10px}
.rad{display:flex;align-items:center;gap:14px;padding:12px 24px 12px 70px;font-size:18px;background:#fbfbfb;border:1px solid #e5e5e5;border-top:none}
.rb{width:20px;height:20px;border-radius:50%;border:1.5px solid #5f5f5f}.rb.on{border:6px solid #005fb8}
.btn{background:#005fb8;color:#fff;border-radius:5px;padding:8px 18px;font-size:17px}.btn2{background:#fff;border:1px solid #d0d0d0;border-radius:5px;padding:7px 18px;font-size:17px}
.sl{width:300px;height:4px;background:#8a8a8a;border-radius:2px;position:relative}.sl div{height:4px;width:60%;background:#005fb8;border-radius:2px}.sl i{position:absolute;left:58%;top:-9px;width:22px;height:22px;border-radius:50%;background:#005fb8;border:4px solid #fff;box-shadow:0 0 0 1px #ccc}
.pill{font-size:15px;color:#5f5f5f;min-width:120px;text-align:right}
</style></head><body>%s</body></html>"""
nav=["🏠 Giriş","🖥 Sistem","📶 Bluetooth ve cihazlar","🌐 Ağ ve İnternet","🖌 Kişiselleştirme","▦ Uygulamalar","👤 Hesaplar","🕒 Saat ve dil","🎮 Oyun","♿ Erişilebilirlik","🛡 Gizlilik ve güvenlik","⟳ Windows Update"]
def side(on):
    return "<div class=side><div class=me><div class=av>AY</div><div style='font-size:19px'>Ayşe Yılmaz<div style='font-size:15px;color:#5f5f5f'>Microsoft hesabı</div></div></div><div class=srch>Bir ayarı bulun</div>"+"".join(f"<div class='it {'on' if on in n else ''}'>{n}</div>" for n in nav)+"</div>"
def nearby():
    return (side("Sistem")+"<div class=main><div class=bc><span>Sistem  ›  </span>Yakın paylaşım</div>"
     "<div class=card><div style='font-size:26px'>⇄</div><div class=t>Yakın paylaşım<div class=s>Bluetooth veya Wi-Fi ile yakındaki cihazlarla dosya ve bağlantı paylaşın</div></div></div>"
     "<div class=rad><div class=rb></div>Kapalı</div><div class=rad><div class='rb'></div>Yalnızca cihazlarım</div><div class=rad><div class='rb on'></div>Yakındaki herkes</div>"
     "<h3>Aldığım dosyaları şuraya kaydet</h3><div class=card><div style='font-size:24px'>📁</div><div class=t>C:\\Users\\Ayse\\Downloads</div><div class=btn2>Değiştir</div></div></div>")
def night():
    return (side("Sistem")+"<div class=main><div class=bc><span>Sistem  ›  Ekran  ›  </span>Gece ışığı</div>"
     "<div class=card><div class=t>Şimdi aç</div><div class=btn2>Şimdi aç</div></div>"
     "<div class=card><div class=t>Güç</div><div class=sl><div></div><i></i></div></div>"
     "<div class=card><div class=t>Gece ışığını zamanla</div><div class=pill>Açık</div><div class='tg on'></div></div>"
     "<div class=rad><div class='rb on'></div>Gün batımından gün doğumuna (18:31 - 08:17)</div><div class=rad><div class=rb></div>Saatleri ayarla</div></div>")
def find():
    return (side("Gizlilik")+"<div class=main><div class=bc><span>Gizlilik ve güvenlik  ›  </span>Cihazımı bul</div>"
     "<div class=card><div style='font-size:26px'>📍</div><div class=t>Cihazımı bul<div class=s>Kaybederseniz cihazınızın yerini bulmaya yardımcı olması için konumunu kullanın</div></div><div class=pill>Açık</div><div class='tg on'></div></div>"
     "<div class=card><div style='font-size:24px'>🔒</div><div class=t>Kayıp cihazı bul ve kilitle<div class=s>account.microsoft.com/devices  ›  Cihazımı bul  ›  Bul  ›  Kilitle</div></div><div>↗</div></div>"
     "<div class=card><div style='font-size:24px'>ⓘ</div><div class=t>Kişisel Microsoft hesabıyla oturum açmanız ve yönetici olmanız gerekir</div></div></div>")
def startup():
    apps=[("Spotify","Yüksek etki",True),("Discord","Yüksek etki",True),("Steam","Orta etki",True),("Microsoft Teams","Orta etki",True),("OneDrive","Düşük etki",True),("Windows Güvenliği bildirimi","Düşük etki",True)]
    rows="".join(f"<div class=card><div style='width:34px;height:34px;border-radius:8px;background:{c}'></div><div class=t>{n}<div class=s>{e}</div></div><div class=pill>{'Açık' if o else 'Kapalı'}</div><div class='tg {'on' if o else ''}'></div><div>›</div></div>" for (n,e,o),c in zip(apps,["#1db954","#5865f2","#1b2838","#5059c9","#0364b8","#2b6cb0"]))
    return (side("Uygulamalar")+"<div class=main><div class=bc><span>Uygulamalar  ›  </span>Başlangıç</div>"
     "<div class=card><div class=t>Oturum açtığınızda başlatılacak uygulamaları seçin</div></div><div style='height:10px'></div>"+rows+"</div>")
def startup_off():
    return startup().replace("Spotify</div><div class=s>Yüksek etki</div></div><div class=pill>Açık</div><div class='tg on'>","Spotify</div><div class=s>Yüksek etki</div></div><div class=pill>Kapalı</div><div class='tg '>").replace("Discord</div><div class=s>Yüksek etki</div></div><div class=pill>Açık</div><div class='tg on'>","Discord</div><div class=s>Yüksek etki</div></div><div class=pill>Kapalı</div><div class='tg '>").replace("Steam</div><div class=s>Orta etki</div></div><div class=pill>Açık</div><div class='tg on'>","Steam</div><div class=s>Orta etki</div></div><div class=pill>Kapalı</div><div class='tg '>")
def voice():
    return ("<div style='width:1600px;height:1000px;background:linear-gradient(135deg,#2b5797,#5a8fd8);position:relative'>"
     "<div style='position:absolute;left:180px;top:90px;width:1240px;height:760px;background:#fff;border-radius:10px;box-shadow:0 20px 60px rgba(0,0,0,.35);overflow:hidden'>"
     "<div style='height:46px;background:#f3f3f3;display:flex;align-items:center;padding:0 18px;font-size:16px;gap:18px'>📝 Adsız - Not Defteri<span style='margin-left:auto'>—  ☐  ✕</span></div>"
     "<div style='height:40px;border-bottom:1px solid #e5e5e5;display:flex;gap:26px;align-items:center;padding:0 20px;font-size:16px;color:#333'>Dosya<span>Düzen</span><span>Görünüm</span></div>"
     "<div style='padding:34px 40px;font-size:34px;line-height:1.5;font-family:Consolas,monospace;color:#111'>Yarın saat onda toplantı var, sunumu akşama kadar bitirmem lazım.<span style='border-left:3px solid #111;margin-left:2px'></span></div></div>"
     "<div style='position:absolute;left:560px;top:620px;width:480px;height:120px;background:#202020;border-radius:12px;box-shadow:0 12px 40px rgba(0,0,0,.5);display:flex;align-items:center;gap:26px;padding:0 30px;color:#fff'>"
     "<div style='width:70px;height:70px;border-radius:50%;background:#4cc2ff;display:flex;align-items:center;justify-content:center;font-size:36px'>🎙</div>"
     "<div style='font-size:24px'>Sesle yazma<div style='font-size:17px;color:#bbb;margin-top:4px'>Windows + H · Türkçe</div></div><div style='margin-left:auto;font-size:22px;color:#bbb'>⚙  ✕</div></div></div>")
for n,b in [("nearby",nearby()),("night",night()),("find",find()),("startup",startup()),("startup_off",startup_off()),("voice",voice())]:
    open(n+".html","w").write(BASE.replace("%s",b))
    subprocess.run(["python3",MOCK,n+".html",os.path.join(OUT,n+".png"),"--w","1600","--h","1000"],check=True)
