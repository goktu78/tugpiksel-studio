import subprocess
lines = "".join('<div style="height:22px;background:#cfcfcf;margin:26px 0;width:%d%%"></div>' % w for w in [100,92,97,85,100,70,95,88,100,60,93])
html=f"""<html><head><meta charset=utf-8><style>*{{margin:0;padding:0;box-sizing:border-box}}body{{width:1080px;height:2340px;background:#111;font-family:Inter,sans-serif;overflow:hidden;position:relative}}</style></head><body>
<div style="position:absolute;left:0;top:160px;width:1080px;height:1700px;background:linear-gradient(135deg,#8a6a4a,#6b4f36)"></div>
<div style="position:absolute;left:190px;top:420px;width:700px;height:920px;background:#fbfbf8;transform:rotate(-4deg);padding:60px 50px;box-shadow:0 20px 40px rgba(0,0,0,.4)"><div style="font-size:40px;font-weight:700;margin-bottom:30px">KİRA SÖZLEŞMESİ</div>{lines}</div>
<div style="position:absolute;left:190px;top:420px;width:700px;height:920px;border:10px solid #4c8df6;transform:rotate(-4deg);background:rgba(76,141,246,.12)"></div>
<div style="position:absolute;left:0;right:0;top:60px;text-align:center;color:#fff;font-size:40px">Otomatik çekim</div>
<div style="position:absolute;left:465px;bottom:190px;width:150px;height:150px;border-radius:50%;border:12px solid #fff;background:#fff3"></div>
</body></html>"""
open("cam.html","w").write(html)
subprocess.run(["python3","/home/claude/tugpiksel-studio/studio/scripts/mock.py","cam.html","../cam.png","--w","1080","--h","2340"],check=True)
