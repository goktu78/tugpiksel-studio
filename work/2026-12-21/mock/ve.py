CSS="""*{box-sizing:border-box;margin:0;padding:0}body{width:1200px;height:900px;font-family:'Inter','Segoe UI',sans-serif;overflow:hidden;position:relative}"""
def page(b,bg): return f"<html><head><meta charset=utf-8><style>{CSS}</style></head><body style='background:{bg}'>{b}</body></html>"
rows=[("1","Kısaca:","Cevabı tek paragrafa indirir"),("2","Tablo yap:","Karşılaştırmayı tabloya döker"),("3","Beş yaşındaymışım gibi anlat:","Zor konuyu en basit hale getirir"),("4","Adım adım:","Yapılacakları numaralı sıraya koyar"),("5","Karşı görüşü de yaz:","Tek taraflı cevabı dengeler"),("6","Önce bana soru sor:","Eksik bilgiyi önce senden ister")]
h="<div style='position:absolute;left:60px;top:40px;right:60px;background:#fff;border-radius:22px;box-shadow:0 12px 40px rgba(0,0,0,.25);padding:34px 46px'><div style='font-size:24px;color:#2348e6;font-weight:700;letter-spacing:2px;margin-bottom:6px'>MESAJIN BAŞINA YAZ</div><div style='font-size:42px;font-weight:800;color:#111;margin-bottom:18px'>6 kısa kalıp</div>"
for n,a,d in rows:
    h+=f"<div style='display:flex;align-items:center;gap:22px;padding:12px 0;border-top:1px solid #eee'><div style='width:50px;height:50px;border-radius:12px;background:#2348e6;color:#fff;font-weight:800;font-size:25px;display:flex;align-items:center;justify-content:center'>{n}</div><div style='flex:1'><div style='font-size:28px;font-weight:700;color:#111;font-family:monospace'>{a}</div><div style='font-size:19px;color:#666;margin-top:2px'>{d}</div></div></div>"
h+="</div>"
open('e_list.html','w').write(page(h,'#dfe6f7'))
def chat(user,ans,bg='#f4f6fb'):
    b=f"<div style='position:absolute;inset:0;background:{bg}'></div><div style='position:absolute;left:0;right:0;top:0;height:70px;background:#fff;border-bottom:1px solid #e3e6ee;display:flex;align-items:center;padding:0 40px;font-size:24px;font-weight:600;color:#333'>Sohbet</div>"
    b+=f"<div style='position:absolute;right:60px;top:110px;max-width:760px;background:#2348e6;color:#fff;border-radius:26px 26px 6px 26px;padding:22px 30px;font-size:27px;line-height:1.4'>{user}</div>"
    b+=f"<div style='position:absolute;left:60px;top:230px;right:60px;background:#fff;border-radius:26px 26px 26px 6px;padding:28px 34px;font-size:23px;line-height:1.5;color:#222;box-shadow:0 4px 18px rgba(0,0,0,.06)'>{ans}</div>"
    b+="<div style='position:absolute;left:60px;right:60px;bottom:36px;height:74px;background:#fff;border:1px solid #d6dbe8;border-radius:40px;display:flex;align-items:center;padding:0 30px;color:#999;font-size:24px'>Mesaj yaz…</div>"
    return b
long=("Telefon seçerken dikkat edilmesi gereken pek çok faktör vardır. Öncelikle bütçenizi belirlemeniz önemlidir. Ardından kamera kalitesi, batarya ömrü, işlemci performansı, ekran boyutu ve depolama alanı gibi özellikleri değerlendirmelisiniz. Ayrıca markanın yazılım güncelleme politikası, satış sonrası destek hizmetleri ve kullanıcı yorumları da kararınızı etkileyebilir. Kamera konusunda megapiksel tek başına belirleyici değildir; sensör boyutu, görüntü işleme yazılımı ve optik sabitleme de önemlidir. Batarya için mAh değerinin yanında şarj hızına da bakmak gerekir…")
open('c_before.html','w').write(page(chat("A telefonu mu B telefonu mu?",long),'#fff'))
tbl=("<div style='font-weight:600;margin-bottom:14px'>Kısa karşılaştırma:</div><table style='width:100%;border-collapse:collapse;font-size:24px'>"
 "<tr style='background:#eef2ff;color:#2348e6;font-weight:700'><td style='padding:12px'>Özellik</td><td style='padding:12px'>A</td><td style='padding:12px'>B</td></tr>"
 "<tr><td style='padding:12px;border-top:1px solid #eee'>Kamera</td><td style='padding:12px;border-top:1px solid #eee'>Gece daha iyi</td><td style='padding:12px;border-top:1px solid #eee'>Gündüz iyi</td></tr>"
 "<tr><td style='padding:12px;border-top:1px solid #eee'>Batarya</td><td style='padding:12px;border-top:1px solid #eee'>1,5 gün</td><td style='padding:12px;border-top:1px solid #eee'>1 gün</td></tr>"
 "<tr><td style='padding:12px;border-top:1px solid #eee'>Güncelleme</td><td style='padding:12px;border-top:1px solid #eee'>5 yıl</td><td style='padding:12px;border-top:1px solid #eee'>3 yıl</td></tr></table>"
 "<div style='margin-top:14px;color:#666;font-size:20px'>Örnek değerler</div>")
open('c_after.html','w').write(page(chat("<b>Tablo yap:</b> A telefonu mu B telefonu mu?",tbl),'#fff'))
ask=("Önce birkaç soru: <br>1. Bütçen ne kadar?<br>2. En çok neyi kullanıyorsun: kamera, oyun, sosyal medya?<br>3. iPhone mu Android mi tercih?<br><br>Cevaplarına göre iki seçeneği karşılaştırayım.")
open('c_ask.html','w').write(page(chat("<b>Önce bana soru sor:</b> Hangi telefonu almalıyım?",ask),'#fff'))
