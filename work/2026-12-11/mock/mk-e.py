import subprocess
S='/home/claude/tugpiksel-studio/studio/scripts/mock.py'
W,H=1179,1100
CSS="""*{margin:0;padding:0;box-sizing:border-box}body{width:1179px;height:1100px;overflow:hidden;background:#fff;font-family:-apple-system,'Inter',sans-serif}
.sb{height:120px;display:flex;justify-content:space-between;align-items:flex-end;padding:0 80px 18px;font-weight:600;font-size:46px}
.hd{display:flex;flex-direction:column;align-items:center;padding:10px 0 26px;border-bottom:2px solid #eee;background:#F8F8F8}
.av{width:130px;height:130px;border-radius:50%;background:linear-gradient(#A7ADB8,#868C98);color:#fff;font-size:56px;font-weight:600;display:flex;align-items:center;justify-content:center}
.nm{font-size:40px;margin-top:12px;color:#111}.bk{position:absolute;left:40px;top:150px;color:#007AFF;font-size:80px}
.tm{text-align:center;color:#8E8E93;font-size:34px;margin:34px 0 20px}
.bub{margin:0 60px;max-width:880px;background:#E9E9EB;border-radius:44px;padding:30px 40px;font-size:50px;line-height:1.32;color:#000}
.ln{color:#007AFF;text-decoration:underline}.warn{margin:26px 60px 0;color:#8E8E93;font-size:32px}"""
msgs={
'm1':('K','KARGO','SMS · Bugün 10:42','Gönderiniz gümrükte bekletilmektedir. 49,90 TL gümrük ücretini 24 saat içinde ödemezseniz iade edilecektir: <span class=ln>link.örnek/k7f2</span>'),
'm2':('E','e-DEVLET','SMS · Bugün 09:15','Adınıza 1.850 TL vergi iadesi tanımlanmıştır. Başvurunuzu bugün tamamlamak için: <span class=ln>link.örnek/v3a9</span>'),
'm3':('B','BANKA','SMS · Dün 22:07','Hesabınız güvenlik nedeniyle askıya alınmıştır. Kartınızı tekrar kullanmak için bilgilerinizi doğrulayın: <span class=ln>link.örnek/b2c1</span>'),
'm4':('?','+90 5•• ••• •• 47','Bugün 14:03','Anne bu benim yeni numaram, eski telefon bozuldu. Acil bir ödeme yapmam lazım, akşam geri veririm, yardım eder misin?'),
'm5':('?','+44 7••• ••••21','Bugün 11:30','Evden çalışarak günde 1.000 TL! Tek yapman gereken YouTube videolarını beğenmek, ödemen anında hesabına. Detay için yaz.'),
}
for k,(a,n,t,b) in msgs.items():
    h=f"<html><head><meta charset=utf-8><style>{CSS}</style></head><body><div class=sb><span>9:41</span><span>●●● 100%</span></div><div class=bk>‹</div><div class=hd><div class=av>{a}</div><div class=nm>{n}</div></div><div class=tm>{t}</div><div class=bub>{b}</div><div class=warn>Örnek mesaj · dolandırıcılık</div></body></html>"
    open(k+'.html','w').write(h); subprocess.run(['python3',S,k+'.html',k+'.png','--w',str(W),'--h',str(H)],check=True,capture_output=True)
from PIL import Image
sh=Image.new('RGB',(5*360,336),'gray')
for i,k in enumerate(msgs):
    im=Image.open(k+'.png');im.thumbnail((355,336));sh.paste(im,(i*360,0))
sh.save('/tmp/claude-0/me.png');print('ok')
