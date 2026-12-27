import subprocess
MOCK="/home/claude/tugpiksel-studio/studio/scripts/mock.py"
BASE="""<html><head><meta charset=utf-8><style>*{box-sizing:border-box;margin:0;padding:0}body{width:1600px;height:1000px;font-family:-apple-system,'Inter',sans-serif;background:linear-gradient(135deg,#5b7bd5,#9a6fc9);overflow:hidden;position:relative;color:#1d1d1f}
.win{position:absolute;left:110px;top:90px;width:1380px;height:820px;background:#fff;border-radius:22px;box-shadow:0 30px 80px rgba(0,0,0,.35);overflow:hidden;display:flex;flex-direction:column}
.tb{height:76px;background:#f6f6f6;border-bottom:1px solid #ddd;display:flex;align-items:center;padding:0 26px;gap:12px;font-size:24px;font-weight:600}
.dot{width:18px;height:18px;border-radius:50%}
.body{flex:1;display:flex}.sb{width:270px;background:#f0f0f3;padding:24px 18px;font-size:21px;color:#333}.sb div{padding:9px 10px}.sb .h{font-size:16px;color:#888;font-weight:600;padding-top:18px}
.grid{flex:1;display:grid;grid-template-columns:repeat(5,1fr);gap:30px;padding:40px;align-content:start}
.f{text-align:center;font-size:18px}.ic{width:110px;height:130px;margin:0 auto 10px;border-radius:10px}
.sel .ic{outline:4px solid #0a84ff;outline-offset:4px}.sel span{background:#0a84ff;color:#fff;border-radius:5px;padding:2px 8px}
.pb{height:44px;border-top:1px solid #ddd;background:#fafafa;font-size:18px;display:flex;align-items:center;padding:0 20px;gap:10px;color:#444}
</style></head><body>%s</body></html>"""
files=[("Rapor.pdf","#e5484d"),("Tatil.jpg","#f5a623"),("Sunum.key","#0a84ff"),("Notlar.txt","#8e8e93"),("Bütçe.numbers","#30a46c"),("Fatura.pdf","#e5484d"),("Logo.png","#bf5af2"),("Video.mov","#5e5ce6"),("Taslak.pages","#ff9f0a"),("Kod.zip","#636366")]
def finder(sel=None,pathbar=False,extra="",title="Belgeler"):
    g="".join(f"<div class='f {'sel' if n in (sel or []) else ''}'><div class=ic style='background:linear-gradient(160deg,{c},#fff 140%)'></div><span>{n}</span></div>" for n,c in files)
    pb=("<div class=pb>💽 Macintosh HD  ›  📁 Kullanıcılar  ›  🏠 ayse  ›  📁 Belgeler  ›  📁 Proje 2027</div>" if pathbar else "")
    return ("<div class=win><div class=tb><span class=dot style='background:#ff5f57'></span><span class=dot style='background:#febc2e'></span><span class=dot style='background:#28c840'></span><span style='margin-left:30px'>‹ ›  "+title+"</span></div>"
      "<div class=body><div class=sb><div class=h>Sık Kullanılanlar</div><div>🕘 Son Kullanılanlar</div><div>🖥 Masaüstü</div><div>📄 Belgeler</div><div>⬇ İndirilenler</div><div class=h>Konumlar</div><div>☁ iCloud Drive</div></div><div class=grid>"+g+"</div></div>"+pb+"</div>"+extra)
ql=finder(["Tatil.jpg"],extra="<div style='position:absolute;left:380px;top:150px;width:840px;height:700px;background:#2b2b2b;border-radius:18px;box-shadow:0 30px 90px rgba(0,0,0,.5);overflow:hidden'><div style='height:56px;color:#ddd;font-size:20px;display:flex;align-items:center;justify-content:center'>Tatil.jpg</div><div style='height:644px;background:linear-gradient(#f9c58d,#f7a072 40%,#3d6f93 55%,#2a4f6e 75%,#e8c99b 76%)'></div></div>")
go=finder(extra="<div style='position:absolute;left:400px;top:170px;width:800px;background:#ececec;border-radius:16px;box-shadow:0 30px 90px rgba(0,0,0,.45);padding:30px 34px'><div style='font-size:22px;font-weight:600;margin-bottom:18px'>Klasöre Git</div><div style='background:#fff;border:3px solid #0a84ff;border-radius:10px;padding:16px 18px;font-size:24px;font-family:Menlo,monospace'>~/Library/Application Support|</div><div style='font-size:19px;padding:14px 8px;color:#333;background:#d8e8ff;border-radius:8px;margin-top:12px'>📁 ~/Library/Application Support</div><div style='font-size:19px;padding:10px 8px;color:#555'>📁 ~/Library/Preferences</div></div>")
pb=finder(["Rapor.pdf"],pathbar=True,title="Proje 2027")
mv=finder(["Rapor.pdf","Fatura.pdf"],title="Proje 2027")
nf=finder(title="Proje 2027").replace("<div class=grid>","<div class=grid><div class='f sel'><div class=ic style='background:linear-gradient(160deg,#5ac8fa,#1e88e5)'></div><span>Yeni Klasör</span></div>",1)
for n,b in [("ql",ql),("go",go),("pb",pb),("mv",mv),("nf",nf)]:
    open(n+".html","w").write(BASE.replace("%s",b))
    subprocess.run(["python3",MOCK,n+".html","../"+n+".png","--w","1600","--h","1000"],check=True)
# list card
L="""<html><head><meta charset=utf-8><style>*{box-sizing:border-box;margin:0}body{width:1600px;height:1000px;background:#f5f5f7;font-family:-apple-system,'Inter',sans-serif;padding:60px 90px}
h1{font-size:54px;margin-bottom:34px}.r{display:flex;align-items:center;gap:30px;background:#fff;border-radius:22px;padding:24px 34px;margin-bottom:22px;box-shadow:0 4px 14px rgba(0,0,0,.06)}
.k{display:flex;gap:10px}.k span{min-width:70px;text-align:center;background:#1d1d1f;color:#fff;border-radius:12px;padding:12px 16px;font-size:30px;font-weight:700}.d{font-size:34px;color:#333}</style></head><body><h1>Finder'ı hızlandıran 5 kısayol</h1>"""
for ks,d in [(["Boşluk"],"Göz At (önizleme)"),(["⇧","⌘","G"],"Klasöre Git"),(["⌥","⌘","P"],"Yol çubuğu"),(["⌥","⌘","V"],"Kopyaladığını buraya taşı"),(["⌃","⌘","N"],"Seçilenlerle yeni klasör")]:
    L+="<div class=r><div class=k>"+"".join(f"<span>{k}</span>" for k in ks)+f"</div><div class=d>{d}</div></div>"
open("liste.html","w").write(L+"</body></html>")
subprocess.run(["python3",MOCK,"liste.html","../liste.png","--w","1600","--h","1000"],check=True)
