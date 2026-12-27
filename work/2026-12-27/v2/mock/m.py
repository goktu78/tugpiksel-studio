import subprocess
MOCK="/home/claude/tugpiksel-studio/studio/scripts/mock.py"
BASE="""<html><head><meta charset=utf-8><style>*{box-sizing:border-box;margin:0;padding:0}body{width:1600px;height:1000px;font-family:'Segoe UI','Inter',sans-serif;background:#f3f3f3;overflow:hidden;color:#1b1b1b;display:flex}
.side{width:380px;padding:30px 18px}.side .me{display:flex;gap:16px;align-items:center;margin:10px 10px 30px}.av{width:64px;height:64px;border-radius:50%;background:#8764b8;color:#fff;text-align:center;line-height:64px;font-size:28px;font-weight:600}
.srch{background:#fff;border:1px solid #e0e0e0;border-bottom:2px solid #8a8a8a;border-radius:6px;padding:10px 14px;font-size:18px;color:#777;margin:0 8px 18px}
.it{padding:11px 18px;font-size:19px;border-radius:6px;margin:2px 0;display:flex;gap:14px}.it.on{background:#e9e9e9;font-weight:600;position:relative}.it.on:before{content:'';position:absolute;left:0;top:12px;bottom:12px;width:4px;border-radius:2px;background:#005fb8}
.main{flex:1;padding:34px 46px}.bc{font-size:36px;font-weight:600;margin-bottom:26px}.bc span{color:#5f5f5f;font-weight:400}
.card{background:#fbfbfb;border:1px solid #e5e5e5;border-radius:8px;padding:20px 24px;margin-bottom:5px;display:flex;align-items:center;gap:20px;font-size:19px}
.card .t{flex:1}.card .s{font-size:15px;color:#5f5f5f;margin-top:3px}
.tg{width:44px;height:22px;border-radius:11px;border:1.5px solid #5f5f5f;position:relative}.tg:after{content:'';position:absolute;top:4px;left:5px;width:11px;height:11px;border-radius:50%;background:#5f5f5f}
.tg.on{background:#005fb8;border-color:#005fb8}.tg.on:after{left:26px;background:#fff}
.bar{height:10px;background:#e0e0e0;border-radius:5px;overflow:hidden;margin:12px 0 6px}.bar div{height:100%;background:#005fb8}
h3{font-size:20px;font-weight:600;margin:24px 0 10px}
.dd{border:1px solid #d0d0d0;border-radius:5px;padding:7px 40px 7px 12px;font-size:17px;background:#fff;position:relative;min-width:230px}.dd:after{content:'⌄';position:absolute;right:12px;top:2px}
.chk{width:20px;height:20px;border-radius:4px;background:#005fb8;color:#fff;font-size:15px;text-align:center;line-height:20px}
.btn{background:#005fb8;color:#fff;border-radius:5px;padding:8px 18px;font-size:17px}
</style></head><body>%s</body></html>"""
nav=["🏠 Giriş","🖥 Sistem","📶 Bluetooth ve cihazlar","🌐 Ağ ve İnternet","🖌 Kişiselleştirme","▦ Uygulamalar","👤 Hesaplar","🕒 Saat ve dil","🎮 Oyun","♿ Erişilebilirlik","🛡 Gizlilik ve güvenlik","⟳ Windows Update"]
def side():
    return "<div class=side><div class=me><div class=av>AY</div><div style='font-size:19px'>Ayşe Yılmaz<div style='font-size:15px;color:#5f5f5f'>Yerel Hesap</div></div></div><div class=srch>Bir ayarı bulun</div>"+"".join(f"<div class='it {'on' if 'Sistem' in n else ''}'>{n}</div>" for n in nav)+"</div>"
def storage(on):
    cats=[("Uygulamalar ve özellikler","62,4 GB",40),("Geçici dosyalar","18,7 GB",22),("Diğer","12,1 GB",15),("Belgeler","6,3 GB",8)]
    c="".join(f"<div class=card><div class=t>{n}<div class=bar style='width:70%'><div style='width:{p}%'></div></div></div><div style='color:#5f5f5f'>{s}</div><div>›</div></div>" for n,s,p in cats)
    return (side()+"<div class=main><div class=bc><span>Sistem  ›  </span>Depolama</div>"
     "<div class=card><div class=t><b style='font-size:20px'>Yerel Disk (C:) - 237 GB</b><div class=bar style='height:14px'><div style='width:84%'></div></div><div class=s>199 GB kullanıldı · 38 GB boş</div></div></div>"+c+
     "<h3>Depolama yönetimi</h3>"
     f"<div class=card><div style='font-size:26px'>🗑</div><div class=t>Akıllı Depolama<div class=s>Geçici dosyaları otomatik olarak silerek yer açın ve yerel olarak kullanılabilir bulut içeriğini yönetin</div></div><div style='color:#5f5f5f'>{'Açık' if on else 'Kapalı'}</div><div class='tg {'on' if on else ''}'></div><div>›</div></div>"
     "<div class=card><div style='font-size:26px'>🧹</div><div class=t>Temizleme önerileri<div class=s>Disk alanı açmak için önerilen dosyalar</div></div><div>›</div></div></div>")
def sense():
    return (side()+"<div class=main><div class=bc><span>Sistem  ›  Depolama  ›  </span>Akıllı Depolama</div>"
     "<div class=card><div class=chk>✓</div><div class=t>Geçici dosyaları temizle<div class=s>Sistem ve uygulamaların geçici dosyalarını otomatik silerek Windows'un sorunsuz çalışmasını sağlayın</div></div></div>"
     "<div class=card><div class=t>Otomatik Kullanıcı içeriği temizleme</div><div style='color:#5f5f5f'>Açık</div><div class='tg on'></div></div>"
     "<h3>Temizleme zamanlamalarını yapılandırın</h3>"
     "<div class=card><div class=t>Akıllı Depolama'yı Çalıştır</div><div class=dd>Disk alanı azaldığında</div></div>"
     "<div class=card><div class=t>Uzun süredir geri dönüşüm kutumda bulunan dosyaları sil</div><div class=dd>30 gün</div></div>"
     "<div class=card><div class=t>Şu süreden daha uzun süredir açılmadıysa İndirilenler klasörümdeki dosyaları sil</div><div class=dd>Hiçbir zaman</div></div>"
     "<h3>Yerel olarak kullanılabilir bulut içeriğini yönetin</h3>"
     "<div class=card><div class=t>OneDrive<div class=s>İçerik şu süreden daha uzun bir süre boyunca açılmazsa yalnızca çevrimiçi olur</div></div><div class=dd>Hiçbir zaman</div></div>"
     "<div style='margin-top:22px'><span class=btn>Akıllı Depolama'yı şimdi çalıştır</span></div></div>")
def menu():
    s=sense().replace("<div class=dd>Disk alanı azaldığında</div>","<div class=dd style='position:relative'>Disk alanı azaldığında<div style='position:absolute;right:-2px;top:36px;width:280px;background:#fff;border:1px solid #ccc;border-radius:8px;box-shadow:0 8px 24px rgba(0,0,0,.18);padding:6px;z-index:9'>"+"".join(f"<div style='padding:9px 12px;border-radius:4px;{'background:#e9e9e9' if o=='Her hafta' else ''}'>{o}</div>" for o in ["Her gün","Her hafta","Her ay","Disk alanı azaldığında"])+"</div></div>")
    return s
for n,b in [("stor_off",storage(False)),("stor_on",storage(True)),("sense",sense()),("menu",menu())]:
    open(n+".html","w").write(BASE.replace("%s",b))
    subprocess.run(["python3",MOCK,n+".html","../"+n+".png","--w","1600","--h","1000"],check=True)
