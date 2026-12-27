import subprocess
MOCK="/home/claude/tugpiksel-studio/studio/scripts/mock.py"
BASE="""<html><head><meta charset=utf-8><style>*{box-sizing:border-box;margin:0;padding:0}body{width:1080px;height:2340px;font-family:'Inter',Roboto,sans-serif;background:#fff;overflow:hidden;position:relative;color:#1f1f1f}
.sb{height:110px;display:flex;justify-content:space-between;align-items:center;padding:0 60px;font-size:40px;font-weight:600}
.top{display:flex;align-items:center;gap:30px;padding:24px 50px 30px;font-size:52px;font-weight:500}
.nav{position:absolute;bottom:0;left:0;right:0;height:230px;background:#f3f6fc;display:flex;justify-content:space-around;align-items:center;font-size:36px;color:#444}
.nav div{text-align:center}.nav .ic{width:130px;height:66px;border-radius:40px;margin:0 auto 12px;display:flex;align-items:center;justify-content:center;font-size:44px}
.nav .on .ic{background:#d3e3fd}.nav .on{font-weight:700;color:#041e49}
.tile{border-radius:36px;overflow:hidden}
.btn{display:inline-block;background:#0b57d0;color:#fff;border-radius:60px;padding:34px 70px;font-size:44px;font-weight:600}
</style></head><body>%s</body></html>"""
sb="<div class=sb><span>12:58</span><span>▾ ◢ ▮</span></div>"
def nav(on):
    it=[("🖼","Fotoğraflar"),("▦","Koleksiyonlar"),("⌕","Ara")]
    return "<div class=nav>"+"".join(f"<div class={'on' if n==on else ''}><div class=ic>{i}</div>{n}</div>" for i,n in it)+"</div>"
cols=["#f6b26b","#93c47d","#6fa8dc","#c27ba0","#ffd966","#76a5af"]
alb="".join(f"<div><div class=tile style='height:300px;background:linear-gradient(135deg,{c},#fff)'></div><div style='font-size:40px;margin-top:20px'>{n}</div><div style='font-size:32px;color:#666'>{k} öge</div></div>" for c,n,k in zip(cols,["Tatil 2026","Kediler","Ekran görüntüleri","Aile","Doğum günü","Belgeler"],[248,96,1204,532,73,41]))
util="".join(f"<div style='flex:1;background:#f0f4f9;border-radius:36px;padding:40px 30px;font-size:40px;{'outline:0px' if n!='Kilitli' else ''}'><div style='font-size:60px;margin-bottom:14px'>{i}</div>{n}</div>" for i,n in [("☆","Favoriler"),("🔒","Kilitli"),("🗄","Arşiv")])
coll=sb+"<div class=top>Koleksiyonlar</div><div style='display:grid;grid-template-columns:1fr 1fr;gap:40px 36px;padding:10px 50px'>"+alb+"</div><div style='display:flex;gap:28px;padding:50px 50px'>"+util+"</div>"+nav("Koleksiyonlar")
lock=sb+"<div class=top>← Kilitli Klasör</div><div style='text-align:center;padding:220px 90px 0'><div style='font-size:220px'>🔒</div><div style='font-size:62px;font-weight:600;margin:60px 0 40px'>Kilitli Klasör</div><div style='font-size:42px;color:#444;line-height:1.45'>Hassas fotoğraf ve videolarınızı, cihazınızın ekran kilidiyle korunan bir klasörde saklayın. Bu öğeler fotoğraf ızgarasında, aramalarda ve albümlerde görünmez.</div><div style='margin-top:120px'><span class=btn>Kilitli Klasör oluştur</span></div></div>"
# Lens text select on a note photo
note="""<div style='margin:60px 70px;background:#fffdf3;border-radius:20px;box-shadow:0 10px 40px rgba(0,0,0,.25);padding:80px 70px;transform:rotate(-2deg);font-family:Georgia,serif;font-size:50px;line-height:1.7;color:#333'>
<div style='font-size:62px;font-weight:700;margin-bottom:30px'>Ev Wi-Fi</div>
Ağ adı: <span style='background:rgba(66,133,244,.45)'>EvAgi_5G</span><br>Şifre: <span style='background:rgba(66,133,244,.45)'>Kedi2026!Mavi</span><br><br>Kargo takip no:<br><span style='background:rgba(66,133,244,.45)'>TR 4821 7730 19</span></div>"""
lens=("<div style='background:#111;height:2340px;color:#fff'>"+sb.replace("<div class=sb>","<div class=sb style='color:#fff'>")+
 "<div style='display:flex;justify-content:space-between;padding:20px 50px;font-size:46px'><span>✕</span><span style='font-weight:600'>Google Lens</span><span>⋮</span></div>"
 "<div style='padding-top:120px'>"+note+"</div>"
 "<div style='position:absolute;bottom:0;left:0;right:0;background:#fff;color:#1f1f1f;border-radius:50px 50px 0 0;padding:50px 60px 90px'>"
 "<div style='display:flex;gap:24px;justify-content:center;margin-bottom:46px;font-size:38px'><span style='padding:20px 44px;border-radius:40px;border:2px solid #ccc'>Ara</span><span style='padding:20px 44px;border-radius:40px;background:#d3e3fd;font-weight:700'>Metin</span><span style='padding:20px 44px;border-radius:40px;border:2px solid #ccc'>Çeviri</span></div>"
 "<div style='display:flex;gap:30px;justify-content:center'><span class=btn>⧉ Metni kopyala</span><span class=btn style='background:#e8eaed;color:#1f1f1f'>Dinle</span></div></div></div>")
def doc(i):
    return f"<div style='height:300px;background:#fff;border:2px solid #ddd;border-radius:14px;padding:22px;font-size:24px;color:#555;box-shadow:0 4px 10px rgba(0,0,0,.08)'><div style='font-weight:800;color:#1f1f1f;font-size:30px;background:#fde293;display:inline-block;padding:2px 8px'>FATURA</div><div style='margin-top:14px;height:10px;background:#eee'></div><div style='margin-top:12px;height:10px;width:70%;background:#eee'></div><div style='margin-top:12px;height:10px;width:85%;background:#eee'></div><div style='margin-top:40px;font-size:26px'>Toplam: {[349,1280,87,612,215,99,450,1890,73][i]},00 TL</div></div>"
search=(sb+"<div style='margin:20px 50px;background:#f0f4f9;border-radius:70px;padding:36px 50px;font-size:46px;display:flex;gap:24px'><span>⌕</span><span>\"fatura\"</span><span style='margin-left:auto;color:#666'>✕</span></div>"
 "<div style='padding:20px 54px 30px;font-size:38px;color:#444'>Fotoğraflardaki metinde tam eşleşmeler</div>"
 "<div style='display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px;padding:0 50px'>"+"".join(doc(i) for i in range(9))+"</div>"+nav("Ara"))
def scene(obj):
    s=("<div style='position:relative;margin:0 0;height:1300px;overflow:hidden;background:linear-gradient(#f9c58d 0%,#f7a072 35%,#c86b85 55%)'>"
     "<div style='position:absolute;left:600px;top:380px;width:220px;height:220px;border-radius:50%;background:#ffe8a3;box-shadow:0 0 120px #ffd27a'></div>"
     "<div style='position:absolute;left:0;right:0;top:640px;height:330px;background:linear-gradient(#3d6f93,#2a4f6e)'></div>"
     "<div style='position:absolute;left:560px;top:640px;width:300px;height:330px;background:linear-gradient(rgba(255,220,150,.55),rgba(255,220,150,0))'></div>"
     "<div style='position:absolute;left:0;right:0;top:960px;bottom:0;background:linear-gradient(#e8c99b,#d9b483)'></div>")
    if obj:
        s+=("<div style='position:absolute;left:250px;top:800px;width:150px;height:250px;background:#4a8f3c;border-radius:14px 14px 6px 6px'></div>"
            "<div style='position:absolute;left:236px;top:780px;width:178px;height:40px;background:#3b7430;border-radius:12px'></div>"
            "<div style='position:absolute;left:270px;top:880px;width:110px;height:14px;background:#6fb85e'></div>"
            "<div style='position:absolute;left:180px;top:720px;width:290px;height:400px;border:8px dashed #fff;border-radius:50%'></div>")
    return s+"</div>"
def edit(obj,label):
    return ("<div style='background:#111;height:2340px;color:#fff'>"+sb.replace("<div class=sb>","<div class=sb style='color:#fff'>")+
     "<div style='display:flex;justify-content:space-between;padding:20px 50px 60px;font-size:44px'><span>✕</span><span style='font-weight:600'>Sihirli Silgi</span><span> </span></div>"
     "<div style='padding-top:180px'>"+scene(obj)+"</div>"
     f"<div style='position:absolute;bottom:120px;left:0;right:0;display:flex;justify-content:space-between;padding:0 70px;font-size:44px'><span style='color:#a8c7fa'>Seçimi kaldır</span><span class=btn style='background:{'#a8c7fa' if obj else '#a8c7fa'};color:#041e49'>{label}</span></div></div>")
for n,b in [("coll",coll),("lock",lock),("lens",lens),("search",search),("before",edit(True,"Sil")),("after",edit(False,"Bitti"))]:
    open(n+".html","w").write(BASE.replace("%s",b))
    subprocess.run(["python3",MOCK,n+".html","../"+n+".png","--w","1080","--h","2340"],check=True)
