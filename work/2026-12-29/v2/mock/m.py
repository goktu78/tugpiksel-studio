import subprocess
CSS="""*{box-sizing:border-box;margin:0;padding:0}body{width:1280px;height:620px;background:#faf9f5;font-family:'Inter',sans-serif;color:#1f1e1d;position:relative;overflow:hidden}
.side{position:absolute;left:0;top:0;bottom:0;width:64px;border-right:1px solid #e8e6dc;background:#f5f4ee}
.main{position:absolute;left:64px;right:0;top:0;bottom:0}
.u{margin:40px 0 0 auto;width:620px;background:#f0eee6;border-radius:18px;padding:18px 22px;font-size:23px;line-height:1.45}
.file{margin:30px 0 0 auto;width:320px;border:1px solid #ddd9cc;border-radius:12px;padding:14px 16px;font-size:20px;background:#fff;display:flex;gap:12px;align-items:center}
.ic{width:36px;height:44px;background:#d97757;border-radius:6px;color:#fff;font-size:12px;font-weight:700;display:flex;align-items:center;justify-content:center}
.a{font-family:Georgia,serif;font-size:24px;line-height:1.55;margin-top:28px}
.a li{margin:10px 0 10px 26px}
.inp{position:absolute;left:180px;right:180px;bottom:30px;background:#fff;border:1px solid #ddd9cc;border-radius:22px;padding:20px 24px 56px;font-size:18px;color:#999;box-shadow:0 2px 10px rgba(0,0,0,.05)}
.mdl{position:absolute;right:70px;bottom:16px;font-size:15px;color:#555}
.send{position:absolute;right:16px;bottom:12px;width:40px;height:34px;border-radius:10px;background:#d97757}
.plus{position:absolute;left:18px;bottom:14px;font-size:22px;color:#777}
.wrap{width:940px;margin:0 auto}
.mark{background:#fde7df;border-bottom:2px solid #d97757}
"""
def page(body): return "<html><head><meta charset=utf-8><style>"+CSS+"</style></head><body><div class=side></div><div class=main>"+body+"</div></body></html>"
inp="<div class=inp>%s<span class=plus>+</span><span class=mdl>Sonnet 5.6 ⌄</span><span class=send></span></div>"
ask=page("<div class=wrap><div class=file><div class=ic>PDF</div><div><b>kira_sozlesmesi.pdf</b><br><span style='color:#888'>12 sayfa</span></div></div><div class=u>Bu belgedeki hataları ve birbiriyle çelişen yerleri listele, sayfa numarasıyla.</div></div>"+inp%"Claude'a yanıt verin…")
ans=page("<div class=wrap><div class=u style='margin-top:24px'>Bu belgedeki hataları ve birbiriyle çelişen yerleri listele, sayfa numarasıyla.</div><div class=a>Belgede üç sorun buldum:<ol><li><span class=mark>Sayfa 2 ve 9:</span> kira bedeli bir yerde 18.000 TL, diğerinde 16.000 TL yazıyor.</li><li><span class=mark>Sayfa 4:</span> bitiş tarihi başlangıç tarihinden önce yazılmış.</li><li><span class=mark>Sayfa 7:</span> \"Madde 12'ye göre\" deniyor ama belgede Madde 12 yok, numaralar 11'de bitiyor.</li></ol></div></div>"+inp%"Claude'a yanıt verin…")
for n,h in [("ask",ask),("ans",ans)]:
    open(n+".html","w").write(h)
    subprocess.run(["python3","/home/claude/tugpiksel-studio/studio/scripts/mock.py",n+".html","../"+n+".png","--w","1280","--h","620"],check=True)
