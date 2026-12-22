import json
# --- 19:00 iOS settings (labels: Apple TR 121115 "Aygıt dili ve Siri dili ... aynı dile"; teknoblog: Ayarlar > Genel > Dil ve Bölge)
json.dump({"template":"ios","title":"Dil ve Bölge","back":"Genel","sections":[{"header":"Tercih Edilen Diller","rows":[{"label":"Türkçe","value":"iPhone Dili","icon":None,"chev":False,"hl":True},{"label":"English","value":"","chev":False}]},{"header":"","rows":[{"label":"Bölge","value":"Türkiye","chev":True}]}]},open('dil.json','w'),ensure_ascii=False)
json.dump({"template":"ios","title":"Siri","back":"Ayarlar","sections":[{"header":"","rows":[{"label":"Dil","value":"Türkçe (Türkiye)","chev":True,"hl":True},{"label":"Ses","value":"","chev":True}]}],"footer":"Aygıt dili ve Siri dili aynı dile ayarlanmış olmalıdır."},open('siri.json','w'),ensure_ascii=False)
# --- Safari light/dark (temsili sayfa)
def safari(dark):
    bg='#ffffff' if not dark else '#1c1c1e'; fg='#111' if not dark else '#e8e8ea'; sub='#555' if not dark else '#a5a5ab'; card='#f1f3f7' if not dark else '#2c2c2e'; bar='#f6f6f6' if not dark else '#111113'
    para="".join(f"<p style='font-size:46px;line-height:1.5;color:{sub};margin:0 0 34px'>Bu sayfa kendi karanlık modunu desteklemiyor. Uzun bir yazıyı gece yatakta okurken ekran bembeyaz parlıyor ve göz yoruluyor.</p>" for _ in range(3))
    return f"""<html><head><meta charset=utf-8><style>*{{box-sizing:border-box;margin:0;padding:0}}body{{width:1179px;height:2556px;background:{bg};font-family:-apple-system,'Inter',sans-serif;overflow:hidden;position:relative}}</style></head><body>
<div style='height:150px;display:flex;justify-content:space-between;align-items:flex-end;padding:0 96px 24px;font-weight:600;font-size:50px;color:{fg}'><span>21:47</span><span>●●● ▮</span></div>
<div style='padding:60px 80px'><div style='font-size:34px;color:#2348e6;font-weight:700;letter-spacing:3px;margin-bottom:24px'>ÖRNEK SİTE</div>
<div style='font-size:84px;font-weight:800;color:{fg};line-height:1.15;margin-bottom:40px'>Gece okurken gözün yorulmasın</div>
<div style='height:520px;border-radius:30px;background:{card};margin-bottom:50px'></div>{para}</div>
<div style='position:absolute;left:0;right:0;bottom:0;height:300px;background:{bar};border-top:1px solid {'#ddd' if not dark else '#333'}'>
<div style='position:absolute;left:50px;right:50px;top:40px;height:120px;border-radius:60px;background:{'#e4e4e8' if not dark else '#2c2c2e'};display:flex;align-items:center;justify-content:center;font-size:46px;color:{fg}'><span style='position:absolute;left:44px;font-size:44px;color:{sub}'>☰</span>ornek-site.com</div></div></body></html>"""
open('sf_light.html','w').write(safari(False)); open('sf_dark.html','w').write(safari(True))
