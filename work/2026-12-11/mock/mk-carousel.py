import json, subprocess, os
S='/home/claude/tugpiksel-studio/studio/scripts/mock.py'
W,H=1179,880
specs={
'backtap':{"template":"ios","w":W,"h":H,"title":"Arkaya Dokun","back":"Dokunma","sections":[{"rows":[{"label":"Çift Dokunma","value":"Ekran Resmi","chev":True},{"label":"Üç Kez Dokunma","value":"Yok","chev":True}]}],"footer":"Ekran resmi çekmek, bir kestirmeyi çalıştırmak gibi eylemler için iPhone’un arkasına iki veya üç kez dokunun."},
'sounds':{"template":"ios","w":W,"h":H,"title":"Arka Plan Sesleri","back":"Ses ve Görsel","sections":[{"rows":[{"label":"Arka Plan Sesleri","toggle":True}]},{"rows":[{"label":"Ses","value":"Yağmur","chev":True},{"label":"Sesi Sayaç ile Durdur","chev":True},{"label":"Kilitliyken Sesi Durdur","toggle":False}]}]},
'soundrec':{"template":"ios","w":W,"h":H,"title":"Ses Tanıma","back":"Ses ve Ad Tanıma","sections":[{"rows":[{"label":"Ses Tanıma","toggle":True}]},{"rows":[{"label":"Sesler","chev":True}]}],"footer":"iPhone belirli sesleri (kapı zili, siren veya bebek ağlaması) sürekli dinleyip tanıdığı sesler olduğunda size bildirebilir."},
}
for k,v in specs.items():
    json.dump(v,open(k+'.json','w'),ensure_ascii=False); subprocess.run(['python3',S,k+'.json',k+'.png'],check=True)
base="*{margin:0;padding:0;box-sizing:border-box}body{width:%dpx;height:%dpx;overflow:hidden;font-family:'Inter',-apple-system,sans-serif}"%(W,H)
pages={
'livetext':base+"""body{background:#000}.ph{position:absolute;inset:0;background:url(menu.jpg) center 62%/155% auto}
.br{position:absolute;border:7px solid #FFD60A;width:70px;height:70px}
.btn{position:absolute;right:46px;bottom:46px;width:132px;height:132px;border-radius:30px;background:rgba(30,30,30,.72);display:flex;align-items:center;justify-content:center}
.btn div{width:66px;height:52px;border:6px solid #FFD60A;border-radius:10px;position:relative}.btn div:after{content:'';position:absolute;left:12px;right:12px;top:10px;height:6px;background:#FFD60A;box-shadow:0 12px 0 #FFD60A}
.tip{position:absolute;left:50%;bottom:52px;transform:translateX(-50%);background:rgba(30,30,30,.78);color:#fff;font-size:40px;font-weight:600;padding:22px 40px;border-radius:40px;white-space:nowrap}""",
'subject':base+"""body{background:#000}.ph{position:absolute;inset:0;background:url(dog.jpg) center 58%/100% auto}
.dim{position:absolute;inset:0;background:rgba(0,0,0,.18)}
.menu{position:absolute;left:50%;top:70px;transform:translateX(-50%);display:flex;background:rgba(40,40,42,.92);border-radius:28px;overflow:hidden}
.menu div{color:#fff;font-size:46px;font-weight:500;padding:30px 42px;white-space:nowrap;border-left:2px solid rgba(255,255,255,.18)}.menu div:first-child{border:0}""",
'keyboard':base+"""body{background:#F2F2F7}.note{background:#fff;height:330px;padding:60px 70px;font-size:54px;line-height:1.45;color:#111}
.cur{display:inline-block;width:6px;height:62px;background:#E6A000;vertical-align:-12px;margin:0 2px}
.kb{position:absolute;left:0;right:0;bottom:0;top:330px;background:#C9CCD3;padding:30px 14px}
.r{display:flex;justify-content:center;gap:16px;margin-bottom:26px}.k{width:98px;height:132px;border-radius:14px;background:#D9DCE2}
.sp{width:620px}.w{width:150px}.hint{position:absolute;left:50%;top:470px;transform:translateX(-50%);font-size:40px;color:#555;font-weight:600}""",
'level':base+"""body{background:#30D158;display:flex;align-items:center;justify-content:center;flex-direction:column}
.l{position:absolute;left:0;right:0;top:50%;height:4px;background:rgba(255,255,255,.75)}
.d{font-size:300px;font-weight:300;color:#fff;letter-spacing:-6px;z-index:2}.tab{position:absolute;bottom:50px;color:#fff;font-size:44px;font-weight:600;background:rgba(0,0,0,.18);padding:18px 44px;border-radius:40px}""",
}
bodies={
'livetext':"<div class=ph></div>"+"".join(f"<div class=br style='left:{x}px;top:{y}px;{b}'></div>" for x,y,b in [(150,150,'border-right:0;border-bottom:0'),(959,150,'border-left:0;border-bottom:0'),(150,700,'border-right:0;border-top:0'),(959,700,'border-left:0;border-top:0')])+"<div class=btn><div></div></div>",
'subject':"<div class=ph></div><div class=dim></div><div class=menu><div>Kopyala</div><div>Çıkartma Ekle</div><div>Paylaş…</div></div>",
'keyboard':"<div class=note>Yarın saat on birde <span class=cur></span>buluşalım, yerini sonra yazarım.</div><div class=kb>"+"".join("<div class=r>"+"<div class=k></div>"*n+"</div>" for n in (10,9))+"<div class=r><div class='k w'></div>"+"<div class=k></div>"*7+"<div class='k w'></div></div><div class=r><div class='k w'></div><div class='k sp'></div><div class='k w'></div></div></div>",
'level':"<div class=l></div><div class=d>0°</div><div class=tab>Su Terazisi</div>",
}
for k in pages:
    open(k+'.html','w').write(f"<html><head><meta charset=utf-8><style>{pages[k]}</style></head><body>{bodies[k]}</body></html>")
    subprocess.run(['python3',S,k+'.html',k+'.png','--w',str(W),'--h',str(H)],check=True)
