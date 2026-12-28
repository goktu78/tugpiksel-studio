import subprocess
BASE="""<html><head><meta charset=utf-8><style>*{box-sizing:border-box;margin:0;padding:0}body{width:1080px;height:2340px;font-family:'Inter',sans-serif;background:%s;overflow:hidden;position:relative;color:#111}
.sb{height:110px;display:flex;justify-content:space-between;align-items:center;padding:0 60px;font-size:40px;font-weight:600}
.top{display:flex;align-items:center;gap:30px;padding:30px 50px;font-size:50px;font-weight:600;border-bottom:2px solid #eee}
.u{margin:40px 50px 30px 170px;background:#f0f0f0;border-radius:44px;padding:36px 44px;font-size:40px;line-height:1.45}
.a{margin:20px 50px;font-size:40px;line-height:1.5}
.msg{margin:24px 50px;background:#eef1fd;border-left:10px solid #2348e6;border-radius:24px;padding:36px 40px;font-size:40px;line-height:1.5}
.inp{position:absolute;left:40px;right:40px;bottom:70px;border:3px solid #ddd;border-radius:60px;padding:40px 50px;font-size:40px;color:#888}
</style></head><body>%s</body></html>"""
sb="<div class=sb><span>20:31</span><span>▾ ◢ ▮</span></div>"
items=["Aileye","İş arkadaşına","Uzun zamandır konuşmadığın arkadaşa","Müşteriye","Kısa ve komik"]
liste="<div style='height:100%;background:linear-gradient(160deg,#1b2a6b,#2348e6);padding:230px 90px;color:#fff'><div style='font-size:46px;opacity:.85'>yılbaşı mesajı · kişiye özel</div><div style='font-size:120px;font-weight:800;line-height:1.05;margin:20px 0 80px'>5 bedava<br>prompt</div>"+"".join(f"<div style='display:flex;gap:40px;align-items:center;margin:48px 0;font-size:56px;font-weight:600;line-height:1.15'><div style='flex:none;width:104px;height:104px;border-radius:24px;background:#fff;color:#2348e6;text-align:center;line-height:104px'>{i}</div>{t}</div>" for i,t in enumerate(items,1))+"<div style='margin-top:110px;font-size:44px;opacity:.85'>ChatGPT · Gemini · bedava sürüm</div></div>"
chat=sb+"<div class=top>☰ &nbsp; Yeni sohbet</div><div class=u>Aileme yılbaşı mesajı yazacağım. Annem bu yıl emekli oldu, babam bütün yaz bahçeyle uğraştı. Sıcak, klişe olmayan, üç cümlelik bir mesaj yaz; bu iki detay geçsin.</div><div class=a><b>İşte mesajın:</b></div><div class=msg>Anneciğim, emekliliğinin ilk yılbaşı bu; yeni yılda bütün o ertelediğin kitaplara vaktin olsun. Babacığım, bu yaz bahçeye verdiğin emeği domateslerden biliyoruz, seneye de bol olsun. İyi ki varsınız, yeni yılınız kutlu olsun.</div><div class=a style='color:#666'>İstersen daha kısa ya da daha esprili bir sürüm de yazabilirim.</div><div class=inp>Mesaj yazın</div>"
komik=sb+"<div class=top>☰ &nbsp; Yeni sohbet</div><div class=u>Ece için kısa ve komik bir yılbaşı mesajı yaz. Her sabah alarmı beş kez erteliyor ve hep son dakika geliyor. En fazla iki cümle, kırıcı olmasın.</div><div class=a><b>İşte mesajın:</b></div><div class=msg>Ece, 2027'de dileğim alarmının seni ilk seferde kaldırması; olmazsa da yılbaşı yemeğine en azından tatlıya yetiş. Yeni yılın kutlu olsun, erteleme tuşu ellerinden öper.</div><div class=a style='color:#666'>Daha kısa bir sürüm ister misin?</div><div class=inp>Mesaj yazın</div>"
for n,bg,b in [("liste","#fff",liste),("chat","#fff",chat),("komik","#fff",komik)]:
    open(n+".html","w").write(BASE%(bg,b))
    subprocess.run(["python3","/home/claude/tugpiksel-studio/studio/scripts/mock.py",n+".html","../"+n+".png","--w","1080","--h","2340"],check=True)
