CSS = """*{box-sizing:border-box;margin:0;padding:0}body{width:1280px;height:800px;font-family:'Segoe UI','Inter',sans-serif;overflow:hidden;position:relative;background:url(lake2.jpg) center/cover}
.dim{position:absolute;left:0;top:0;width:1280px;height:800px;background:rgba(0,0,0,.5)}
.sel{position:absolute;left:300px;top:190px;width:680px;height:430px;background:url(lake2.jpg) -300px -190px/1280px 800px;border:2px dashed #fff}
.sel.rec{border:3px solid #e81123}
.win{position:absolute;inset:40px 60px 30px 120px;background:#fff;border-radius:10px;box-shadow:0 10px 40px rgba(0,0,0,.4);overflow:hidden;color:#1b1b1b}
.tb{position:absolute;left:50%;top:44px;transform:translateX(-50%);display:flex;align-items:center;gap:14px;background:#f9f9f9;border-radius:10px;padding:10px 14px;box-shadow:0 8px 30px rgba(0,0,0,.35);font-size:18px;color:#1b1b1b}
.btn{background:#005fb8;color:#fff;border-radius:6px;padding:9px 26px;font-weight:600}
.ib{width:42px;height:42px;border-radius:6px;display:flex;align-items:center;justify-content:center;font-size:22px;background:#fff;border:1px solid #ddd}
.ib.on{background:#dbe9f8;border-color:#9cc3ec}
.tm{font-variant-numeric:tabular-nums;font-weight:600;font-size:20px;padding:0 6px}
.dot{width:12px;height:12px;border-radius:6px;background:#e81123}
.stop{display:flex;align-items:center;gap:8px;background:#fff;border:1px solid #ddd;border-radius:6px;padding:8px 16px;font-weight:600}.stop i{width:14px;height:14px;background:#e81123;border-radius:2px}
"""
def page(body): return f"<html><head><meta charset=utf-8><style>{CSS}</style></head><body>{body}</body></html>"
MIC = "🎙"
open('r_select.html','w').write(page(f"<div class=dim></div><div class=sel></div><div class=tb><div class='ib on' title=Mikrofon>{MIC}</div><div class=btn>Başlat</div><div class=ib>✕</div></div>"))
open('r_rec.html','w').write(page(f"<div class=dim></div><div class='sel rec'></div><div class=tb><div class=dot></div><div class=tm>00:12</div><div class='ib on'>{MIC}</div><div class=ib>❚❚</div><div class=stop><i></i>Durdur</div><div class=ib>🗑</div></div>"))
EXP = """<div class=win><div style='height:46px;background:#f3f3f3;display:flex;align-items:center;padding:0 16px;font-size:14px;gap:10px'><span style='background:#fff;border-radius:8px 8px 0 0;padding:12px 18px;margin-top:8px'>📁 Ekran Kayıtları</span></div>
<div style='height:54px;display:flex;align-items:center;gap:12px;padding:0 16px;border-bottom:1px solid #e5e5e5;font-size:15px'><span>←</span><span>→</span><span>↑</span><div style='flex:1;background:#f3f3f3;border-radius:6px;padding:8px 14px'>Bu Bilgisayar › Videolar › <b>Ekran Kayıtları</b></div></div>
<div style='display:flex;height:100%'><div style='width:230px;border-right:1px solid #eee;padding:16px;font-size:15px;line-height:2.2;color:#333'>🏠 Giriş<br>🖼 Galeri<br>🖥 Masaüstü<br>⬇ İndirilenler<br>📄 Belgeler<br>🖼 Resimler<br><span style='background:#e5f0fb;border-radius:4px;padding:2px 6px'>🎬 Videolar</span></div>
<div style='flex:1;padding:24px;display:flex;gap:26px;flex-wrap:wrap;align-content:flex-start'>
<div style='width:230px;text-align:center;font-size:14px'><div style='height:140px;border-radius:6px;background:url(lake2.jpg) center/cover;position:relative;border:3px solid #0067c0'><span style='position:absolute;left:8px;bottom:8px;background:rgba(0,0,0,.6);color:#fff;border-radius:4px;padding:2px 6px;font-size:12px'>▶ 0:24</span></div><div style='margin-top:8px;background:#cce4f7;border-radius:4px;padding:4px'>Ekran Kaydı 2026-12-20 113045.mp4</div></div>
<div style='width:230px;text-align:center;font-size:14px'><div style='height:140px;border-radius:6px;background:url(lake.jpg) center/cover;position:relative'><span style='position:absolute;left:8px;bottom:8px;background:rgba(0,0,0,.6);color:#fff;border-radius:4px;padding:2px 6px;font-size:12px'>▶ 1:02</span></div><div style='margin-top:8px;padding:4px'>Ekran Kaydı 2026-12-18 214410.mp4</div></div>
</div></div></div>"""
open('r_folder.html','w').write(page(EXP))
