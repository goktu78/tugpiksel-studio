CSS="""*{box-sizing:border-box;margin:0;padding:0}body{width:1200px;height:900px;font-family:'Inter','Segoe UI',sans-serif;overflow:hidden;position:relative}"""
def page(b,bg): return f"<html><head><meta charset=utf-8><style>{CSS}</style></head><body style='background:{bg}'>{b}</body></html>"
rows=[("1","Soru-cevap","Notlarını sınav sorusu + cevap kartlarına çevirir"),("2","Feynman tekniği","Konuyu en basit dille anlatır, boşlukları gösterir"),("3","Deneme sınavı","10 soruluk test, cevap anahtarı en sonda"),("4","Hata analizi","Yanlışlarının sebebini ve eksik konuyu bulur"),("5","Tekrar planı","3 günlük, saat saat tekrar programı")]
h="<div style='position:absolute;left:60px;top:40px;right:60px;background:#fff;border-radius:22px;box-shadow:0 12px 40px rgba(0,0,0,.25);padding:34px 46px'><div style='font-size:24px;color:#2348e6;font-weight:700;letter-spacing:2px;margin-bottom:6px'>SINAVA ÇALIŞIRKEN</div><div style='font-size:42px;font-weight:800;color:#111;margin-bottom:18px'>5 bedava prompt</div>"
for n,a,d in rows:
    h+=f"<div style='display:flex;align-items:center;gap:22px;padding:13px 0;border-top:1px solid #eee'><div style='width:52px;height:52px;border-radius:12px;background:#2348e6;color:#fff;font-weight:800;font-size:26px;display:flex;align-items:center;justify-content:center'>{n}</div><div style='flex:1'><div style='font-size:30px;font-weight:700;color:#111'>{a}</div><div style='font-size:20px;color:#666;margin-top:2px'>{d}</div></div></div>"
h+="</div>"
open('e_list.html','w').write(page(h,'#dfe6f7'))
def chat(user,ans):
    b="<div style='position:absolute;inset:0;background:#fff'></div><div style='position:absolute;left:0;right:0;top:0;height:70px;background:#fff;border-bottom:1px solid #e3e6ee;display:flex;align-items:center;padding:0 40px;font-size:24px;font-weight:600;color:#333'>Sohbet</div>"
    b+=f"<div style='position:absolute;right:60px;top:100px;max-width:820px;background:#2348e6;color:#fff;border-radius:26px 26px 6px 26px;padding:20px 28px;font-size:25px;line-height:1.4'>{user}</div>"
    b+=f"<div style='position:absolute;left:60px;top:300px;right:60px;background:#f4f6fb;border-radius:26px 26px 26px 6px;padding:26px 34px;font-size:23px;line-height:1.5;color:#222'>{ans}</div>"
    b+="<div style='position:absolute;left:60px;right:60px;bottom:30px;height:70px;background:#fff;border:1px solid #d6dbe8;border-radius:40px;display:flex;align-items:center;padding:0 30px;color:#999;font-size:24px'>Mesaj yaz…</div>"
    return b
u="Aşağıdaki notlardan <b>10 soruluk deneme sınavı</b> hazırla. Cevap anahtarını en sona koy. [notlarını yapıştır]"
a=("<b>Deneme Sınavı · Hücre Bölünmesi</b><br>1. Mitozun hangi evresinde kromozomlar hücrenin ortasında dizilir?<br>&nbsp;&nbsp;A) Profaz&nbsp;&nbsp;B) Metafaz&nbsp;&nbsp;C) Anafaz&nbsp;&nbsp;D) Telofaz<br>2. Mayoz sonunda kaç hücre oluşur?<br>&nbsp;&nbsp;A) 1&nbsp;&nbsp;B) 2&nbsp;&nbsp;C) 4&nbsp;&nbsp;D) 8<br>3. …<br><br><span style='color:#2348e6;font-weight:700'>Cevap anahtarı en sonda ↓</span>")
open('e_quiz.html','w').write(page(chat(u,a),'#fff'))
u2="Bu konuyu <b>Feynman tekniğiyle</b> anlat: on iki yaşındaki birine anlatır gibi, sonra anlamadığım yeri bulmam için bana üç soru sor."
a2="Fotosentezi bir mutfak gibi düşün: bitki güneş ışığını ocak gibi kullanır, sudan ve havadaki karbondioksitten kendi şekerini pişirir…<br><br><b>Şimdi sen anlat:</b><br>1. Bitki şekeri hangi iki malzemeden yapıyor?<br>2. Işık olmasa ne olur?<br>3. Oksijen nereden çıkıyor?"
open('e_feyn.html','w').write(page(chat(u2,a2),'#fff'))
