import subprocess
BASE="""<html><head><meta charset=utf-8><style>*{box-sizing:border-box;margin:0;padding:0}body{width:1080px;height:2340px;font-family:'Inter',Roboto,sans-serif;background:%s;overflow:hidden;position:relative;color:#0f0f0f}
.sb{height:110px;display:flex;justify-content:space-between;align-items:center;padding:0 60px;font-size:40px;font-weight:600}
.star{display:inline-block;width:56px;height:56px;background:conic-gradient(#4285f4,#9b72cb,#d96570,#4285f4);clip-path:polygon(50%% 0,62%% 38%%,100%% 50%%,62%% 62%%,50%% 100%%,38%% 62%%,0 50%%,38%% 38%%);vertical-align:middle}
</style></head><body>%s</body></html>"""
thumb="""<div style='height:608px;background:linear-gradient(135deg,#c0583a,#e9a23b);position:relative;display:flex;align-items:center;justify-content:center;color:#fff;font-size:70px;font-weight:800;text-shadow:0 4px 12px rgba(0,0,0,.4)'>MERCİMEK KÖFTESİ<div style='position:absolute;right:24px;bottom:20px;background:rgba(0,0,0,.8);font-size:30px;padding:4px 12px;border-radius:8px;font-weight:600;text-shadow:none'>20:14</div></div>"""
yt="""<div class=sb style='background:#000;color:#fff'><span>19:02</span><span>▾ ◢ ▮</span></div>"""+thumb+"""
<div style='padding:34px 40px 10px;font-size:46px;font-weight:700;line-height:1.25'>Fırında mercimek köftesi: 20 dakikada tam tarif</div>
<div style='padding:0 40px;font-size:32px;color:#606060'>Mutfak Defteri · 1,2 Mn görüntüleme</div>
<div style='display:flex;gap:22px;padding:40px;font-size:34px;font-weight:600'>"""+"".join(f"<div style='background:#f2f2f2;border-radius:50px;padding:22px 36px'>{t}</div>" for t in ["👍 48 B","👎","↗ Paylaş","⤓ İndir"])+"""</div>
<div style='position:absolute;left:0;right:0;bottom:0;height:1180px;background:#fff;border-radius:40px 40px 0 0;box-shadow:0 -10px 40px rgba(0,0,0,.25);padding:30px 50px'>
<div style='width:120px;height:12px;border-radius:6px;background:#ccc;margin:0 auto 40px'></div>
<div style='font-size:48px;font-weight:700;margin-bottom:50px'>Paylaş</div>
<div style='display:flex;gap:56px;font-size:30px;text-align:center'>"""+"".join(f"<div><div style='width:150px;height:150px;border-radius:50%%;background:{c};margin-bottom:16px;display:flex;align-items:center;justify-content:center;color:#fff;font-size:60px'>{i}</div>{t}</div>" for i,c,t in [("⧉","#606060","Kopyala"),("✉","#25d366","WhatsApp"),("◎","#c13584","Instagram"),("✈","#0088cc","Telegram")])+"""</div></div>"""
gem_top="""<div class=sb><span>19:03</span><span>▾ ◢ ▮</span></div><div style='display:flex;align-items:center;gap:20px;padding:20px 50px 30px;font-size:48px'>☰ &nbsp;<span class=star></span> Gemini</div>"""
inp="""<div style='position:absolute;left:40px;right:40px;bottom:70px;background:#f0f4f9;border-radius:60px;padding:40px 50px;font-size:40px;color:#444'>Gemini'a sorun<div style='margin-top:30px;font-size:46px'>＋ &nbsp; ⚙</div></div>"""
user=lambda t:f"<div style='margin:30px 50px 30px 220px;background:#e9eef6;border-radius:44px;padding:36px 44px;font-size:40px;line-height:1.4'>{t}</div>"
paste=gem_top+user("<span style='color:#0b57d0'>youtube.com/watch?v=mk20</span><br>özetle")+"""
<div style='margin:40px 50px;border:3px solid #e3e3e3;border-radius:30px;display:flex;overflow:hidden'><div style='width:300px;background:linear-gradient(135deg,#c0583a,#e9a23b)'></div><div style='padding:26px;font-size:32px'><b>Fırında mercimek köftesi: 20 dakikada tam tarif</b><div style='color:#666;margin-top:10px'>YouTube · Mutfak Defteri</div></div></div>
<div style='margin:20px 50px;font-size:40px;line-height:1.5'><span class=star style='width:44px;height:44px'></span><b style='display:block;margin-top:20px'>Videonun özeti</b>"""+"".join(f"<div style='margin:18px 0 18px 10px'>• {t}</div>" for t in ["Mercimek önce haşlanıp suyunu çekiyor.","Bulgur sıcak mercimekle demlendiriliyor.","Soğan ve salça kısık ateşte kavruluyor.","Köfteler 200 derecede 15 dakika pişiyor.","Servis: marul, limon ve nar ekşisi."])+"</div>"+inp
q=gem_top+user("Malzemeleri listele")+"""<div style='margin:30px 50px;font-size:40px;line-height:1.5'><span class=star style='width:44px;height:44px'></span><b style='display:block;margin-top:20px'>Videodaki malzemeler</b>"""+"".join(f"<div style='margin:16px 0 16px 10px'>• {t}</div>" for t in ["1 su bardağı kırmızı mercimek","1 su bardağı ince bulgur","1 büyük kuru soğan","1 yemek kaşığı domates salçası","1 tatlı kaşığı pul biber, kimyon","Yarım demet maydanoz","Zeytinyağı, tuz"])+"</div>"+inp
for n,bg,b in [("share","#fff",yt),("paste","#fff",paste),("ask","#fff",q)]:
    open(n+".html","w").write(BASE%(bg,b))
    subprocess.run(["python3","/home/claude/tugpiksel-studio/studio/scripts/mock.py",n+".html","../"+n+".png","--w","1080","--h","2340"],check=True)
