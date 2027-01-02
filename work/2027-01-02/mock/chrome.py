# Chrome sekme grupları yeniden oluşturmaları (adlar Google Chrome Yardım TR + google.com.tr/chrome/tips)
import subprocess, sys, os
MOCK="/home/claude/tugpiksel-studio/studio/scripts/mock.py"; OUT=sys.argv[1]
CSS="""*{box-sizing:border-box;margin:0;padding:0}body{width:1100px;height:700px;font-family:'Inter','Segoe UI',sans-serif;background:#fff;overflow:hidden;color:#1f1f1f}
.strip{height:58px;background:#dee3eb;display:flex;align-items:flex-end;padding:0 10px;gap:2px}
.tab{height:46px;width:136px;border-radius:12px 12px 0 0;display:flex;align-items:center;gap:10px;padding:0 14px;font-size:16px;white-space:nowrap;overflow:hidden;position:relative}
.tab.on{background:#fff}.tab .f{width:18px;height:18px;border-radius:50%;flex:none}.tab .x{margin-left:auto;color:#555;font-size:14px}
.tab.sm{width:104px}
.gchip{height:32px;border-radius:9px;padding:0 14px;color:#fff;font-weight:600;font-size:16px;display:flex;align-items:center;margin:0 4px 7px 6px}
.gline{position:absolute;left:0;right:0;bottom:0;height:3px}
.bar{height:56px;display:flex;align-items:center;gap:16px;padding:0 18px;font-size:22px;color:#444;border-bottom:1px solid #e3e3e3}
.omni{flex:1;height:40px;border-radius:20px;background:#eef1f5;display:flex;align-items:center;padding:0 18px;font-size:17px;color:#333}
.bm{height:38px;display:flex;align-items:center;gap:10px;padding:0 14px;font-size:15px;border-bottom:1px solid #e3e3e3}
.bmi{display:flex;align-items:center;gap:8px;padding:5px 12px;border-radius:14px}
.pg{padding:50px 90px}.l{height:18px;background:#eceff3;border-radius:9px;margin:16px 0}
.menu{position:absolute;background:#fff;border-radius:10px;box-shadow:0 8px 28px rgba(0,0,0,.25);padding:8px 0;font-size:17px;width:330px}
.menu div{padding:10px 22px}.menu .on{background:#e8eaed}.menu hr{border:none;border-top:1px solid #e3e3e3;margin:6px 0}
.dot{display:inline-block;width:26px;height:26px;border-radius:50%;margin:0 5px}
"""
C={"mavi":"#1a73e8","yesil":"#188038","tur":"#e8710a"}
tabs=[("Uçak bileti - İstanbul Roma","#e37400"),("Roma otelleri","#1a73e8"),("Kolezyum bilet","#d93025"),("Fizik ödevi - PDF","#188038"),("Vikipedi - Newton","#5f6368"),("Dinamik formülü","#9334e6"),("YouTube - Ders 4","#d93025"),("Haritalar - Roma","#188038")]
def tab(t,c,on=False,g=None,sm=False):
    return f"<div class='tab{' on' if on else ''}{' sm' if sm else ''}'><div class=f style='background:{c}'></div>{t}<span class=x>✕</span>"+(f"<div class=gline style='background:{g}'></div>" if g else "")+"</div>"
def page(strip,bm=False,extra=""):
    b="<div class=bm><span class=bmi>▦</span>"+bm+"</div>" if bm else ""
    return (f"<div class=strip>{strip}<div style='padding:0 0 12px 12px;font-size:24px;color:#444'>+</div></div>"
      "<div class=bar>←  →  ⟳<div class=omni>google.com/search?q=roma+gezi+rehberi</div>⋮</div>"+b+
      "<div class=pg><div class=l style='width:40%;height:30px'></div>"+"".join(f"<div class=l style='width:{w}%'></div>" for w in [90,84,88,60,92,70,80,66])+"</div>"+extra)
def s1():  # sağ tık menüsü (Google'ın ipuçları sayfasındaki menü)
    strip="".join(tab(t,c,i==1) for i,(t,c) in enumerate(tabs))
    m=("<div class=menu style='left:230px;top:50px'><div>Sağa yeni sekme</div><div class=on>Sekmeyi yeni gruba ekle</div><div>Sekmeyi başka bir pencereye taşı ›</div><hr>"
       "<div>Yeniden yükle</div><div>Yinele</div><div>Sabitle</div><div>Sitenin sesini kapat</div><hr><div>Kapat</div><div>Diğer sekmeleri kapat</div><div>Sağdaki sekmeleri kapat</div></div>")
    return page(strip,extra=m)
def s2():  # grup oluştu, ad + renk
    g=C["mavi"]
    strip=f"<div class=gchip style='background:{g}'>Tatil</div>"+tab(*tabs[1],True,g)+"".join(tab(t,c) for t,c in [tabs[0]]+tabs[2:])
    m=(f"<div class=menu style='left:10px;top:60px;width:360px'><div><div style='border:2px solid {g};border-radius:6px;padding:8px 12px'>Tatil</div></div>"
       "<div>"+"".join(f"<span class=dot style='background:{c};{'box-shadow:0 0 0 3px #fff,0 0 0 5px '+c if c==g else ''}'></span>" for c in ["#5f6368",g,"#d93025","#f9ab00","#188038","#d01884","#9334e6","#007b83"])+"</div></div>")
    return page(strip,extra=m)
def grouped(drag=False):
    a,b=C["mavi"],C["yesil"]
    strip=(f"<div class=gchip style='background:{a}'>Tatil</div>"+"".join(tab(t,c,i==0,a,True) for i,(t,c) in enumerate([tabs[0],tabs[1],tabs[2],tabs[7]]))+
           f"<div class=gchip style='background:{b}'>Ödev</div>"+"".join(tab(t,c,False,b,True) for t,c in [tabs[3],tabs[4],tabs[5]])+tab(*tabs[6],sm=True))
    return page(strip)
def collapsed():
    a,b=C["mavi"],C["yesil"]
    strip=(f"<div class=gchip style='background:{a}'>Tatil</div><div class=gchip style='background:{b}'>Ödev</div>"+tab(*tabs[6],True))
    return page(strip)
def closemenu():
    a,b=C["mavi"],C["yesil"]
    strip=(f"<div class=gchip style='background:{a}'>Tatil</div><div class=gchip style='background:{b}'>Ödev</div>"+tab(*tabs[6],True))
    m=(f"<div class=menu style='left:10px;top:60px;width:360px'><div><div style='border:2px solid {a};border-radius:6px;padding:8px 12px'>Tatil</div></div>"
       "<div>"+"".join(f"<span class=dot style='background:{c}'></span>" for c in ["#5f6368",a,"#d93025","#f9ab00","#188038","#d01884","#9334e6","#007b83"])+"</div><hr><div class=on>Grubu kapat</div></div>")
    return page(strip,extra=m)
def saved():
    a,b=C["mavi"],C["yesil"]
    strip=tab(*tabs[6],True)
    bm=(f"<span class=bmi style='background:#e8f0fe'><span class=dot style='background:{a};width:14px;height:14px;margin:0'></span>Tatil</span>"
        f"<span class=bmi style='background:#e6f4ea'><span class=dot style='background:{b};width:14px;height:14px;margin:0'></span>Ödev</span>")
    return page(strip,bm=bm)
for n,f in [("c1",s1),("c2",s2),("c3",grouped),("c4",collapsed),("c5",closemenu),("c6",saved)]:
    open(n+".html","w").write(f"<html><head><meta charset=utf-8><style>{CSS}</style></head><body>{f()}</body></html>")
    subprocess.run(["python3",MOCK,n+".html",os.path.join(OUT,n+".png"),"--w","1100","--h","700"],check=True)
