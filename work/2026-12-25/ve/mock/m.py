import subprocess
BASE="""<html><head><meta charset=utf-8><style>*{box-sizing:border-box;margin:0;padding:0}body{width:1080px;height:2340px;font-family:'Inter',sans-serif;background:%s;overflow:hidden;position:relative;color:#111}
.sb{height:110px;display:flex;justify-content:space-between;align-items:center;padding:0 60px;font-size:40px;font-weight:600}
.top{display:flex;align-items:center;gap:30px;padding:30px 50px;font-size:50px;font-weight:600;border-bottom:2px solid #eee}
.u{margin:40px 50px 30px 200px;background:#f0f0f0;border-radius:44px;padding:36px 44px;font-size:40px;line-height:1.45}
.a{margin:20px 50px;font-size:40px;line-height:1.5}
.inp{position:absolute;left:40px;right:40px;bottom:70px;border:3px solid #ddd;border-radius:60px;padding:40px 50px;font-size:40px;color:#888}
</style></head><body>%s</body></html>"""
sb="<div class=sb><span>20:31</span><span>▾ ◢ ▮</span></div>"
items=["Yılını değerlendir","Üç hedef seç","Aylara böl","Alışkanlık takibi","Pazar kontrolü"]
liste="<div style='height:100%;background:linear-gradient(160deg,#1b2a6b,#2348e6);padding:240px 90px;color:#fff'><div style='font-size:46px;opacity:.85'>yeni yıl planı · on dakika</div><div style='font-size:120px;font-weight:800;line-height:1.05;margin:20px 0 90px'>5 bedava<br>prompt</div>"+"".join(f"<div style='display:flex;gap:40px;align-items:center;margin:50px 0;font-size:60px;font-weight:600'><div style='width:104px;height:104px;border-radius:24px;background:#fff;color:#2348e6;text-align:center;line-height:104px'>{i}</div>{t}</div>" for i,t in enumerate(items,1))+"<div style='margin-top:120px;font-size:44px;opacity:.85'>ChatGPT · Gemini · bedava sürüm</div></div>"
chat=sb+"<div class=top>☰ &nbsp; Yeni sohbet</div><div class=u>2026 yılımı değerlendirmeme yardım et. Bana tek tek sor: en iyi üç anım, beni en çok yoran üç şey, yarım kalan işler. Cevaplarımdan bir özet çıkar.</div><div class=a><b>Harika, başlayalım.</b><br><br>1. Bu yıl seni en çok gururlandıran üç an hangileri?<br><br>2. Enerjini en çok tüketen üç şey neydi?<br><br>3. Yarım kalan ve 2027'ye taşımak istediğin işler var mı?<br><br><span style='color:#666'>Cevaplarını yaz, sonra özetini çıkarayım.</span></div><div class=inp>Mesaj yazın</div>"
rows=[("Ocak","Spor salonuna kayıt, haftada 2 gün"),("Şubat","Haftada 3 gün, 30 dk yürüyüş"),("Mart","İngilizce: günde 15 dk"),("Nisan","İlk 10 km koşu denemesi"),("Mayıs","B1 seviye testi"),("Haziran","Ara değerlendirme")]
plan=sb+"<div class=top>☰ &nbsp; Yeni sohbet</div><div class=u>Bu üç hedefi on iki aya böl, her ay için tek bir somut adım yaz, tablo yap.</div><div class=a><b>2027 aylık plan</b></div><div style='margin:20px 50px;border:2px solid #ddd;border-radius:24px;overflow:hidden;font-size:36px'>"+"".join(f"<div style='display:flex;border-bottom:2px solid #eee;{'background:#f6f6f6;font-weight:700' if i==0 else ''}'><div style='width:230px;padding:30px'>{a}</div><div style='flex:1;padding:30px'>{b}</div></div>" for i,(a,b) in enumerate([("Ay","Adım")]+rows))+"<div style='padding:30px;color:#888'>…</div></div><div class=inp>Mesaj yazın</div>"
for n,bg,b in [("liste","#fff",liste),("chat","#fff",chat),("plan","#fff",plan)]:
    open(n+".html","w").write(BASE%(bg,b))
    subprocess.run(["python3","/home/claude/tugpiksel-studio/studio/scripts/mock.py",n+".html","../"+n+".png","--w","1080","--h","2340"],check=True)
