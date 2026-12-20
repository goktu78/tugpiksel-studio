import sys, os
T = """<html><head><meta charset=utf-8><style>
*{box-sizing:border-box;margin:0;padding:0}body{width:1200px;height:840px;background:#0f0f0f;font-family:'Roboto','Inter',sans-serif;color:#fff;overflow:hidden}
.pl{position:relative;width:1200px;height:675px;background:url(lake.jpg) center/cover}
.sh{position:absolute;left:0;right:0;bottom:0;height:150px;background:linear-gradient(transparent,rgba(0,0,0,.75))}
.pb{position:absolute;left:24px;right:24px;bottom:74px;height:6px;background:rgba(255,255,255,.3);border-radius:3px}
.pb b{position:absolute;left:0;top:0;bottom:0;width:%(p)s%%;background:#f00;border-radius:3px}
.pb i{position:absolute;left:calc(%(p)s%% - 9px);top:-6px;width:18px;height:18px;border-radius:9px;background:#f00}
.cb{position:absolute;left:24px;right:24px;bottom:16px;height:46px;display:flex;align-items:center;gap:26px;font-size:20px}
.ic{width:34px;height:34px;display:flex;align-items:center;justify-content:center;font-size:28px}
.sp{flex:1}.cc{border:2.5px solid #fff;border-radius:5px;font-size:15px;font-weight:700;padding:2px 5px;position:relative}
.cc.on:after{content:'';position:absolute;left:0;right:0;bottom:-9px;height:4px;background:#f00;border-radius:2px}
.ov{position:absolute;left:50%%;top:50%%;transform:translate(-50%%,-50%%);background:rgba(0,0,0,.55);border-radius:60px;padding:16px 30px;font-size:34px;font-weight:500}
.sk{position:absolute;top:0;bottom:0;width:340px;display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:24px;font-weight:500;background:rgba(255,255,255,.12)}
.sk.r{right:0;border-radius:340px 0 0 340px}.sk.l{left:0;border-radius:0 340px 340px 0}.sk span{font-size:40px;letter-spacing:-8px;margin-bottom:8px}
.cap{position:absolute;left:50%%;bottom:110px;transform:translateX(-50%%);background:rgba(8,8,8,.75);padding:6px 14px;font-size:32px;white-space:nowrap}
.big{position:absolute;left:50%%;top:50%%;transform:translate(-50%%,-50%%);width:110px;height:110px;border-radius:55px;background:rgba(0,0,0,.55);display:flex;align-items:center;justify-content:center;font-size:52px}
.info{padding:22px 28px}.info h2{font-size:30px;font-weight:500;margin-bottom:10px}.info p{color:#aaa;font-size:20px}
</style></head><body><div class=pl>%(over)s<div class=sh></div><div class=pb><b></b><i></i></div>
<div class=cb><div class=ic>%(play)s</div><div class=ic>⏭</div><div class=ic>🔊</div><div>%(t)s / 8:24</div><div class=sp></div><div class="cc %(cc)s">CC</div><div class=ic>⚙</div><div class=ic>⛶</div></div></div>
<div class=info><h2>Dağ gölü, sabah sisi · 4K doğa görüntüsü</h2><p>12 B görüntüleme · 3 gün önce</p></div></body></html>"""
S = {
 'p_seek': dict(p=40, t='3:22', play='❚❚', cc='', over="<div class='sk r'><span>▶▶▶</span>10 saniye</div>"),
 'p_frame': dict(p=31, t='2:36', play='▶', cc='', over="<div class=big>▶</div>"),
 'p_speed': dict(p=36, t='3:01', play='❚❚', cc='', over="<div class=ov>1.5x</div>"),
 'p_jump': dict(p=50, t='4:12', play='❚❚', cc='', over=""),
 'p_cc': dict(p=58, t='4:52', play='❚❚', cc='on', over="<div class=cap>Göl, sabahları en sakin hâlinde.</div>"),
}
for k, v in S.items():
    open(k + '.html', 'w').write(T % v)
