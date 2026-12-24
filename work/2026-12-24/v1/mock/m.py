import subprocess
W,H=1600,1000
BASE="""<html><head><meta charset=utf-8><style>*{box-sizing:border-box;margin:0;padding:0}body{width:%dpx;height:%dpx;font-family:'Inter',sans-serif;background:#fff;overflow:hidden;position:relative;color:#1f1f1f}
.top{height:76px;display:flex;align-items:center;padding:0 36px;font-size:30px;gap:14px}.star{width:30px;height:30px;background:conic-gradient(#4285f4,#9b72cb,#d96570,#4285f4);clip-path:polygon(50%% 0,62%% 38%%,100%% 50%%,62%% 62%%,50%% 100%%,38%% 62%%,0 50%%,38%% 38%%)}
.side{position:absolute;left:0;top:76px;bottom:0;width:300px;background:#f0f4f9;padding:30px 24px;font-size:22px;color:#444;line-height:2.2}
.inp{position:absolute;left:%dpx;right:%dpx;bottom:50px;border-radius:36px;background:#f0f4f9;padding:26px 34px;font-size:27px;color:#1f1f1f}
.tools{display:flex;gap:26px;margin-top:20px;font-size:22px;color:#444}
</style></head><body>%s</body></html>"""
side="""<div class=side><div style='background:#d3e3fd;border-radius:24px;padding:0 18px;color:#041e49'>＋ Yeni sohbet</div><div style='margin-top:14px'>Beceriler</div><div>En son</div><div style='font-size:20px'>Yılbaşı bütçesi</div><div style='font-size:20px'>Sunum taslağı</div><div style='font-size:20px'>Tez kaynakları</div></div>"""
top="<div class=top><div class=star></div><b style='font-weight:500'>Gemini</b></div>"
# 1) Beceriler: '/' popup
bec=top+side+"""<div style='position:absolute;left:420px;top:170px;font-size:48px;font-weight:500;background:linear-gradient(90deg,#4285f4,#d96570);-webkit-background-clip:text;color:transparent'>Merhaba Göktuğ</div>
<div style='position:absolute;left:420px;right:120px;bottom:190px;background:#fff;border-radius:24px;box-shadow:0 8px 30px rgba(0,0,0,.18);padding:18px 0;font-size:26px'>
<div style='padding:6px 30px;font-size:20px;color:#666'>Beceriler</div>
<div style='padding:18px 30px;background:#e8f0fe'><b style='font-weight:600'>/ders-ozeti</b> <span style='color:#666;font-size:22px'>&nbsp; Notları 5 maddelik özete çevirir</span></div>
<div style='padding:18px 30px'><b style='font-weight:600'>/eposta-tonu</b> <span style='color:#666;font-size:22px'>&nbsp; Kısa, kibar, imzalı e-posta yazar</span></div>
<div style='padding:18px 30px'><b style='font-weight:600'>/haftalik-plan</b> <span style='color:#666;font-size:22px'>&nbsp; Görevleri güne böler</span></div></div>
<div class=inp>/<span style='border-right:3px solid #0b57d0'>&nbsp;</span><div class=tools><span>＋</span><span>Araçlar</span></div></div>"""
# 2) Canvas: chat + document panel
cv=top+"""<div style='position:absolute;left:0;top:76px;bottom:0;width:560px;padding:30px;font-size:22px;line-height:1.5'>
<div style='background:#e9eef6;border-radius:22px;padding:18px 22px;margin-left:60px'>İklim değişikliği ödevim için 5 slaytlık sunu hazırla</div>
<div style='margin-top:26px;color:#444'>Sunu taslağını Canvas'ta oluşturdum. Sağdaki panelden düzenleyebilirsin.</div>
<div style='margin-top:20px;border:2px solid #dadce0;border-radius:16px;padding:16px 18px'>▤ <b style='font-weight:600'>İklim Değişikliği · Sunu</b></div></div>
<div class=inp style='left:30px;right:1070px;bottom:40px;font-size:22px'>Gemini'a sorun<div class=tools><span>＋</span><span style='background:#d3e3fd;border-radius:16px;padding:0 12px;color:#041e49'>Canvas</span></div></div>
<div style='position:absolute;left:560px;top:76px;right:0;bottom:0;background:#f0f4f9;padding:26px'>
<div style='display:flex;justify-content:space-between;font-size:22px;color:#444;margin-bottom:18px'><b style='font-weight:600;color:#1f1f1f'>İklim Değişikliği · Sunu</b><span>Oluştur &nbsp; Paylaş ve dışa aktar</span></div>
<div style='display:grid;grid-template-columns:1fr 1fr;gap:20px'>"""+"".join(f"<div style='background:#fff;border-radius:14px;height:250px;padding:24px;box-shadow:0 2px 8px rgba(0,0,0,.08)'><div style='font-size:14px;color:#0b57d0'>{i}/5</div><div style='font-size:26px;font-weight:700;margin:10px 0'>{t}</div>"+"".join("<div style='height:11px;background:#e3e3e3;margin:12px 0;width:%d%%'></div>"%w for w in (95,80,88))+"</div>" for i,t in [(1,'İklim neden değişiyor?'),(2,'Sera gazları'),(3,'Türkiye’de etkileri'),(4,'Neler yapabiliriz?')])+"</div></div>"
# 3) Deep Research report
dr=top+"""<div style='position:absolute;left:0;top:76px;bottom:0;width:560px;padding:30px;font-size:22px;line-height:1.5'>
<div style='background:#e9eef6;border-radius:22px;padding:18px 22px;margin-left:60px'>Elektrikli araç almak mantıklı mı? Türkiye için şarj, fiyat ve vergi açısından araştır</div>
<div style='margin-top:24px;color:#444'>Araştırma tamamlandı.</div>
<div style='margin-top:14px;border:2px solid #dadce0;border-radius:16px;padding:16px 18px'>🔎 <b style='font-weight:600'>Deep Research</b><div style='font-size:18px;color:#666;margin-top:6px'>Web sitesi aranıyor · yüzlerce kaynak · birkaç dakika</div></div></div>
<div style='position:absolute;left:560px;top:76px;right:0;bottom:0;background:#f0f4f9;padding:26px'>
<div style='background:#fff;border-radius:14px;height:100%;padding:40px 50px;box-shadow:0 2px 8px rgba(0,0,0,.08)'>
<div style='font-size:34px;font-weight:700'>Türkiye'de Elektrikli Araç: Kapsamlı Rapor</div>
<div style='font-size:18px;color:#666;margin:10px 0 26px'>Deep Research · kaynaklar raporun sonunda</div>
<div style='font-size:24px;font-weight:600;margin:18px 0 10px'>1. Şarj altyapısı</div>"""+"".join("<div style='height:12px;background:#e3e3e3;margin:13px 0;width:%d%%'></div>"%w for w in (98,92,95,70))+"""
<div style='font-size:24px;font-weight:600;margin:24px 0 10px'>2. Toplam sahip olma maliyeti</div>"""+"".join("<div style='height:12px;background:#e3e3e3;margin:13px 0;width:%d%%'></div>"%w for w in (96,90,60))+"""
<div style='font-size:24px;font-weight:600;margin:24px 0 10px'>3. Vergi ve teşvikler</div>"""+"".join("<div style='height:12px;background:#e3e3e3;margin:13px 0;width:%d%%'></div>"%w for w in (94,85))+"</div></div>"
for n,b,l,r in [("bec",bec,420,120),("canvas",cv,0,0),("dr",dr,0,0)]:
    open(n+".html","w").write(BASE%(W,H,l,r,b))
    subprocess.run(["python3","/home/claude/tugpiksel-studio/studio/scripts/mock.py",n+".html","../"+n+".png","--w",str(W),"--h",str(H)],check=True)
