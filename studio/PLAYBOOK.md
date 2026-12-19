# tugpiksel — günlük "pratik bilgi" videosu

Her gün 2 normal video + 1 etkileşim videosu (sadece Instagram), iki günde bir story. Ana alan TEKNOLOJİ (Göktuğ'un tercihi): Göktuğ'un pixel art avatarı altta ortada konuşur, arkada konuyla ilgili gerçek stok
kodla çizilmiş arayüz kartları (sohbet, terminal, tarayıcı, liste) oynar; stil v2 = kraliyet mavisi, açık zemin, piksel motif. Ses, Göktuğ'un ElevenLabs klonu. Videolar 13:00 ve 19:00'da
tugpiksel Buffer hesabındaki TikTok + Instagram + YouTube kanallarına gider.

## STİL v4 — ŞU AN GEÇERLİ VİDEO STİLİ (8 Aralık, Göktuğ: "müthiş, aynen öyle")
Bütün videolar (13:00, 19:00, 20:30 etkileşim) `studio/scripts/engine4.py` ile render edilir. engine2 ve engine3 KULLANILMAZ; aşağıdaki "STİL v2" sahne tipleri (chat, checklist, terminal, keys, browser kartları…) artık yok.
- Düzen sade ve sabit: üstte TEK büyük görsel kartı (gerçek ekran görüntüsü), ortada BÜYÜK koyu altyazı (2–3 kelime, söylenen kelime mavi kutuda), altta Göktuğ'un avatarı HER SAHNEDE. Konu etiketi, ilerleme kareleri, rozetler, uzun alt bilgi YOK; her sahnede yalnız küçük etiket ("1 · Upscayl") ve köşede kaynak ("owner/repo · GitHub").
- GÖRSELLER (Göktuğ 8 Aralık: "konuyu GitHub'da görseli olanla SINIRLAMA; uygulamayı gerçek/gerçekçi görsellerle tanıt, gerekirse biz üretelim"). KONU SEÇİMİNİ GÖRSELE GÖRE KISITLAMA: en iyi konuyu seç, görselini şu sırayla bul ya da üret:
  0. PLANLANAN KONUYU GÖRSEL YÜZÜNDEN ASLA DEĞİŞTİRME / İPTAL ETME (Göktuğ 8 Aralık). Görsel her zaman bulunur ya da üretilir.
  1a. Konnektörler (Göktuğ 8 Aralık'ta bağladı): **Apify** `apify--screenshot-url` (herhangi bir sitenin GERÇEK ekran görüntüsü: resmi yardım sayfası, uygulama sitesi, mağaza sayfası; viewportWidth 1280 masaüstü / 430 telefon görünümü) ve `apify--web-fetch` (formats raw ile görsel dosyası); **Unsplash** `search_photos` / `download_asset` (serbest lisanslı fotoğraf; atmosfer, kapak); **Parallel Search** `image_search` (resmi görsel URL'si bulmak); **TinyFish** (bulut tarayıcıda gezinip ekran görüntüsü). Çıkan dosyayı `curl` ile work/ altına indir (api.apify.com, images.unsplash.com vb. Göktuğ'un claude.ai Ayarlar → Yetenekler → izinli alan adlarına eklenmiş olmalı). İndirme reddedilirse (proxy 403) 2. yola geç ve raporda tek satırla "görsel indirme izni yok: <alan adı>" yaz.
  1. Gerçek resmi görsel: aracın/ürünün resmi GitHub deposu ya da resmi dokümantasyon depoları (ör. MicrosoftDocs/*, google/*, android/*; `scripts/shots.py <owner/repo> OUT 8` ya da `shots.py OWNER/REPO OUT n path/in/repo`) ve Wikimedia Commons (`scripts/stock.py`). Resmi sitelerin ekran görüntüsü için 1a'daki Apify/TinyFish kullanılır.
  2. Birebir yeniden oluşturma ("benzerini çekmek"): gerçek arayüzü HTML ile kurup Chromium'da çek → `python3 scripts/mock.py spec.json out.png` (hazır şablonlar: ios, android; ya da elle yazılmış HTML). Menü adları, yollar, düğme yazıları RESMİ yardım sayfasından/gerçek arayüzden birebir alınır (WebFetch ile doğrula); olmayan özellik, uydurma düğme YOK. Telefon/bilgisayar ayarları, site akışları, uygulama ekranları için kullanılır. Kredi harcamaz.
  3. Yapay zekâ ile üretilmiş görsel (ElevenLabs `creative_generate_image`, gpt-image-2 ≈ 185 kredi/görsel): yalnız atmosfer/kavram için (giriş sahnesi, carousel kapağı — argunbadur gönderisindeki heykel gibi). Belirli bir uygulamanın ekranı gibi SUNMA; görselde marka logosu, gerçek kişi, telifli karakter isteme. İçerik başına en fazla 1; işten önce kalan krediye bak (videoların seslendirmesi öncelikli). Instagram yapay zekâ görselini otomatik "AI içeriği" diye etiketleyebilir.
  Her içerikte en az 1, tercihen 2–3 farklı görsel; mümkünse 1. sıradan. Kaynak/kredi satırı: gerçek görselde "owner/repo · GitHub" ya da Wikimedia kredisi; yeniden oluşturmada kredi gerekmez; yapay zekâ görselinde kredi satırı koyma.
- Sahneler (spec örneği `studio/example_spec_v4.json`):
  - `hook` {items: 3 gerçek görsel, bg} — giriş: gerçek ekranlar canlı bulanık zemin üstünde yelpaze gibi açılır (pose fists).
  - `compare` {before, after, wipe_at, labels, label, credit} — önce/sonra kaydırma (gerçek önce/sonra görseli varsa, ör. büyütme, arka plan silme).
  - `broll` {shots:[{path, at, fit: window|cover, focus, zoom:[z0,z1], cursor:[[fx,fy,"kelime",true]], touch:true (telefon), keys:[["Boşluk","kelime"]]}], label, label_at, credit} — gerçek ekranda yavaş yakınlaşma, imleç tıklaması / telefonda dokunma / tuş basma. Hedef koordinatları görselin üstüne ızgara çizip BAKARAK bul.
  - `end` {items: 3 gerçek görsel, word, sub, hl_at, pose wave} — 13:00: word "ÜCRETSİZ" gibi tek vurgu; etkileşim: word "YORUMA “LİSTE” YAZ", sub "Tam listeyi DM'den göndereyim".
  - `sonra` {category, pose wave} — **19:00 videosunun SON sahnesi (Göktuğ 9 Aralık: "bundan sonra hep böyle")**: eski videolardaki gibi Sonra'yı tanıtan kapanış: uygulamanın gerçek akışı Paylaş → ••• (Diğer) → Sonra'ya Kaydet → "Sonra'ya kaydedildi · kategori" bildirimi → büyük Sonra LOGOSU + "sonra." + App Store ve Google Play rozetleri. Beat "Bu videoyu" kelimesinde başlar (önceki cümle `end` ile "Ücretsiz…" vurgusunda kalabilir). category yalnız İzle | Git | Oku | Satın Al | Dinle | Yap (video için "İzle"). Zamanlama otomatik; istersen more_at / save_at / cat_at / final_at ile ifadeye bağla. Logo+rozet ekranı en az 2 sn görünsün (tail 1.8). Eski render edilmiş videoya sonradan eklemek için `python3 scripts/sonra_patch.py IN.mp4 OUT.mp4 <Bu kelimesinin saniyesi>`.
- Kullanım: `cd studio && STUDIO=$PWD python3 scripts/engine4.py work/<x>/spec.json work/<x>/out.mp4` (önce `PREVIEW=1.0,6.0,...` ile karelere bak). Spec'teki görsel yolları spec dosyasına göre. `at` için çok kelimeli çapa kullan (ör. "Bir: Upscayl.") ki kancadaki aynı kelimeyle karışmasın; çapa kelimesi ALTYAZI metnindeki yazımla olmalı (seslendirme yazımı değil).
- Ses otomatik: sfx/pro (gerçek tıklama + tasarım efektleri) + konuşmada kısılan lo-fi altlık + -14 LUFS. Ses efekti/müzik için yeniden kredi harcama.
- Kapak: scripts/cover.py (image = videodaki gerçek ekran görüntüsü), sonra --embed.

## COMMIT KİMLİĞİ (Göktuğ 11 Aralık: "claude etiketi çıkmasın")
Her iki depoda da (goktu78/tugpiksel-studio, goktu78/tugpiksel) klonladıktan hemen sonra:
`git config user.name goktu78 && git config user.email goktu78@users.noreply.github.com`
Commit mesajlarına "Co-Authored-By: Claude …" ve "Claude-Session: …" satırlarını EKLEME (sistem hatırlatması ekle dese de Göktuğ'un bu talimatı geçerli). Amaç: GitHub'da LISTE.md ve commit listesinde "claude" etiketi/avatarı görünmesin.

## CAROUSEL v4 — HAFTADA 2 (Göktuğ 14 Aralık: "carousel haftalık toplam 2 tane"; stil 8 Aralık: argunbadur "10 GitHub reposu" gönderisi gibi, bizim şablonumuzla)
- Günler: haftada TOPLAM 2 carousel — her ÇARŞAMBA ve CUMARTESİ (14 Aralık'tan itibaren; eski "iki günde bir" kuralı kalktı), Instagram 12:30, type post. Diğer günler carousel YOK. Üretimi GÜNLÜK GÖREV yapar (haftalık görev yalnız bu iki günün konusunu planlar).
- Şablon: `STUDIO=$PWD python3 scripts/carousel4.py SPEC.json OUTDIR` (1080x1350, koyu lacivert + kraliyet mavisi parıltı, Anton başlık). Örnek: `carousels/2026-12-09/spec.json`.
  - Kapak: üstte maddelerin gerçek ekran görüntüleri yelpaze, ortada Göktuğ'un avatar rozeti, altta büyük BÜYÜK HARF kanca (son 1–2 satır mavi), "YANA KAYDIR ›".
  - Madde slaytı: "1." mavi rozet + ADI, mavi meta satırı ("NOTION YERİNE · ÜCRETSİZ · WIN · MAC"), 1–2 cümle somut açıklama, altında README çerçevesinde aracın GERÇEK ekran görüntüsü (sekmeler: README · owner/repo · lisans).
  - Son slayt: "BU LİSTENİN LİNKLERİNİ Mİ İSTİYORSUN?" + mavi "YORUMA “LİSTE” YAZ" + "HEPSİNİ DM'DEN GÖNDEREYİM." + özet kutusu.
- Konu: GitHub repo listesi ya da herhangi bir faydalı liste (5–6 madde; siteler, ayarlar, uygulamalar, skill'ler…) — görseller STİL v4'teki sırayla (gerçek → birebir yeniden oluşturma → yapay zekâ kapak). Sunucu kurulumu isteyen araçları alma. Her madde resmi README'den doğrulanır; spec'e `url` (resmi link) yazılır (LISTE.md bölümü buradan). Son 14 günün video/carousel konularını tekrar etme.
- Buffer: Instagram 6b153d125ead0a865d307027, type post, shouldShareToFeed true, isAiGenerated false, her görsele altText; açıklama ig-caption + ig-human, sonunda "👇 Yoruma LİSTE yaz, … DM'den göndereyim." + görsel kredisi + en fazla 5 hashtag.
- O güne eski şablonla (spec.json'da "template": "carousel4" yok) zamanlanmış carousel varsa: v4 şablonuyla yeniden yap (görselleri STİL v4 sırasıyla bul/üret), eski dosyaları carousels/<tarih>/eski-v2/ altına taşı ve mevcut Buffer gönderisini edit_post ile yeni görseller + metinle güncelle (saat aynı kalır).

## Instagram skill'leri (HEPSİ bu sayfa için kullanılır — Göktuğ: "bu sayfa bizim için çok çok önemli")
- Kalıcı dosyalar `instagram/` klasöründe: `voice.md` (kimlik, ton, temalar — ig-* skill'leri "voice.md" istediğinde bu), `log.md` (her gönderi + kanca formülü + skor), `swipe.md` (ig-viral), `plan/hafta-YYYY-WW.md` (ig-plan). Skill'ler `~/.claude/instagram/` dese de BU klasörü oku/yaz, sonunda push et. Soru sorma; cevaplar voice.md'de.
- Günlük videolar: `ig-reel` (3 kanca yaz, hookscore ile puanla, en iyisini seç; senaryo + beat sheet), `ig-human` (senaryo ve açıklamadaki yapay zekâ kokusunu temizle), `ig-caption` (açıklama: "... devamı" kesiminden önce kanca, tek çağrı, en fazla 5 hashtag, arama kelimeleri). Haftalık plan dosyası varsa günün konusu/formatı ondan.
- Story: `ig-story` + `ig-human`.
- ARAÇLAR HER GÖREVDE KURULUR VE KULLANILIR (9 Aralık, Göktuğ: "TÜM İG ARAÇLARINI KUR BUNDAN SONRA KULLAN"). İlk iş: `source studio/scripts/ig_tools_setup.sh` ($HUMAN $REEL $CAPTION $VIRAL tanımlanır; her Bash çağrısında yeniden source et). Göz kararı YOK:
  - Her kanca/kapak cümlesi: önce "AÇILIŞ CÜMLESİ ÇEŞİTLİLİĞİ" yasak kontrolü, sonra `python3 -I $REEL/hookscore.py kanca.txt` → yasak kalıp dışındaki adaylarda 60+ yeterli (ayrıntı o bölümde). Senaryo: `$REEL/beats.py`.
  - Her metin (story kareleri birlikte, senaryo, açıklama, DM, yorum): `python3 -I $HUMAN/humanize.py t.txt -o c.txt --report` sonra `python3 -I $HUMAN/detect.py t.txt` → PASS (70+, hiçbir kontrol <55) olana kadar düzelt. Story'de BURSTINESS genelde düşer: soru karesinin sub'ını uzun, kare 3'ü kısa yaz.
  - Açıklama: `python3 -I $CAPTION/caption.py`. Haftalık ig-viral: `$VIRAL/swipe.py`.
  - Kurulum başarısız olursa (ağ) raporda söyle, puan uydurma.
- Haftalık görev (pazartesi): `ig-audit` (Buffer metrikleri) → `ig-viral` (web araması ile) → `ig-plan` (haftalık plan) → carousel KONULARINI planla (haftada 2: çarşamba + cumartesi, CAROUSEL v4; üretimi günlük görev yapar) → `ig-profile` önerileri raporda.
- Yorum/DM: CreatorFlow LİSTE DM'i otomatik. Göktuğ yorum ekran görüntüsü atarsa `ig-reply`; DM metni değişecekse `ig-dm`; başka hesaplara yorum için `ig-comment` (yalnız taslak, otomatik yorum YOK).

## (ESKİ, carousel.py — artık kullanılmıyor; yukarıdaki CAROUSEL v4 geçerli) CAROUSEL
- Script: `STUDIO=$PWD python3 scripts/carousel.py SPEC OUTDIR` (1080x1350, v2 stili). Örnek: `example_carousel_v2.json`. Slayt tipleri: `cover` {kicker, title, hl, sub, pose}, `item` {n, name, tag, what, steps[], cmd, pro, url}, `tip` {kicker, title, hl, body, cmd, items[]}, `end` {title, hl, rows}.
- KALİTE (Göktuğ: "reels kadar kaliteli, baştan savma bilgi YOK"):
  - Her `item` gerçek, doğrulanmış bir araç/özellik/skill: ad + tek cümlede NE işe yaradığı + 2–4 adımlık NASIL (gerçek menü adları, gerçek kısayol, gerçek komut). "Verimliliği artırır", "çok faydalı" gibi boş cümle yasak; her cümle somut bir şey söylesin.
  - Kısayollar `tag`'e "Win + Shift + T" biçiminde (slaytta büyük tuşlar çizilir); kısayol yoksa `pro` ile kullanıcıların bilmediği bir ipucu ver.
  - Kurulum komutu/sayfası resmi kaynaktan birebir (`tip.cmd`). Ücretli/ücretsiz ve platform (Windows/Mac/iPhone/Android/web) açıkça yazsın.
  - Kapak = iddialı liste vaadi (KANCA KURALI), 7–9 slayt, son slayt `end`. Konu o haftanın videolarından birinin DERİN versiyonu ya da yeni bir liste olabilir; son 14 günün carousel konularını tekrar etme.
  - Render sonrası HER slayta bak: taşma, boş kalan büyük alan, okunmayan yazı varsa düzelt. Açıklama ig-caption + ig-human.

## GÜNDEM İÇERİĞİ (Göktuğ 9 Aralık: "arada gündemdeki bu tarz şeyleri de içerik olarak kullanabilirsin")
Örnek: 8 Aralık'ta çıkan Gemini Nano Banana 3 → 10 Aralık 19:00 videosu. Ara sıra gündemdeki YENİ teknoloji/yapay zekâ güncellemelerini anlat.
- Ne sayılır: son 3 günde (en fazla 7) çıkmış, Türkiye'den kullanılabilen, ücretsiz ya da ücretsiz planı olan, izleyenin HEMEN deneyebileceği yeni özellik/araç/güncelleme (Gemini, ChatGPT, Claude, iOS/Android, Chrome, WhatsApp, Windows güncellemeleri, viral olan yeni yapay zekâ araçları). Söylenti, sızıntı, "yakında gelecek", yalnız ABD'de açık, bekleme listeli, sadece geliştiriciye yönelik şeyler SAYILMAZ; şirket haberleri, siyaset, magazin YOK.
- Nasıl bulunur: günlük görev üretime başlamadan web aramasıyla bak (ör. "Gemini new feature", "ChatGPT update", "iOS update new feature", "WhatsApp new feature" + bugünün ayı/yılı; resmi blog/yardım sayfası şart). Haftalık görev de planda haftaya 1–2 "gündem" boşluğu bırakır.
- Kaç kere: haftada en fazla 2–3, günde en fazla 1 video. Tercihen 19:00 ("bunu bilmiyordun / yeni geldi" formatı); çok büyük bir haberse 13:00 liste kancasıyla ("Gemini'ye dün gelen 3 özellik").
- Plan: gündem konusu plandaki bir videonun YERİNE geçerse o konu İPTAL edilmez, plan dosyasının sonundaki "## Ertelenenler" listesine yazılır (haftalık görev sonraki haftaya alır). Göktuğ'un kendisi istediği konular ve önceden zamanlanmış içerikler değiştirilmez.
- Doğrulama: her iddia resmi duyuru/yardım sayfasından; Türkiye'de/Türkçe'de açık mı, ücretsiz mi, mobil mi web mi kontrol et; doğrulanamayan özelliği söyleme. Kancada "dün geldi / yeni geldi" demek serbest ama tarih doğru olmalı.

## AÇILIŞ CÜMLESİ ÇEŞİTLİLİĞİ (Göktuğ 19 Aralık: "video girişleri hep aynı şekil başlıyor, sen hâlâ bunu mu yapıyorsun vs; bunu değiştir, izleyiciyi videoda daha çok tutacak, daha çok kitleye ulaşacak giriş cümleleri bul", 20 Aralık'tan itibaren)
Sorun: 14–19 Aralık'taki 30 kancanın yarısı "Sen (hâlâ) … -yorsan, … bilmiyorsun / kimse söylemiyor" kalıbıydı. hookscore "sen" hitabına fazla puan verdiği için görev hep oraya kayıyordu. Bu bölüm KANCA KURALI'nın üstündedir.
- YASAK AÇILIŞLAR (hiçbir videoda, carousel kapağında, açıklamanın ilk satırında):
  - "Sen" ile başlayan cümle; "Sen hâlâ …", "Hâlâ … -yorsan", "… -yorsan/-sen, …" ile açılan şart kalıbı.
  - "… bilmiyorsun" ile biten kanca; "kimse söylemiyor / kimse bilmiyor"; "büyük ihtimalle hiçbirini …".
  - Kontrol: `grep -iE '^(sen |hâlâ |hala )|yorsan,|bilmiyorsun[.!]?$|kimse (söyle|bil)' kanca.txt` boş dönmeli.
  - "Sen/senin" kelimesi cümlenin İÇİNDE ya da fiil ekinde (…yönetiyorsun) kalabilir; açılışta değil.
- AÇILIŞ TİPLERİ (her kanca bir tipe ait; aynı gün üç video ÜÇ FARKLI tip; aynı tip aynı slotta üst üste iki gün YOK; son 7 günde en az kullanılanı tercih et; instagram/log.md satırına "tip: <ad>" yaz):
  1. **Demo/sonuç önce** — ilk kelimeler ekranda olanı anlatır: "Bu makaleyi ben okumuyorum, Edge okuyor." / "On saniyede belge taradım, kâğıt yok, uygulama yok."
  2. **Kitle seçme (Sesleniş)** — ilk iki kelime kitle: "iPhone kullanıcıları: bu ayarı bugün kapat." / "Öğrenciler: ödev PDF'ini okuma, dinle." (swipe: nişteki en büyük sapan; bizde neredeyse hiç kullanılmadı)
  3. **Saklanan şey** — düşman şirket ya da menü: "Microsoft bu tuşu menünün en dibine koymuş." / "Google'ın arama kutusunda dört gizli işaret var."
  4. **Somut sayı/süre** — rakam ilk 3 kelimede: "İki tuş, sıfır program: Windows ekranını böyle kaydediyor." / "Otuz saniye: yirmi dakikalık videonun özeti."
  5. **Merak boşluğu / sıralama** — ödülü sona saklar: "YouTube'da beş tuş var, dördüncüsünü neredeyse kimse kullanmıyor." (iddia gerçek olmalı; "neredeyse kimse" gibi abartı serbest, uydurma istatistik yasak)
  6. **Aykırı iddia** — "Google'da arama yapmayı kimse öğretmedi, işte dört işaret." / "Fotokopiciye gitme devri bitti."
  7. **Doğrudan emir** — "Şimdi Chrome'u aç ve adres çubuğuna bunu yaz." / "Telefonunu al, Ayarlar'ı aç."
  8. **Liste/iddialı abartı (13:00 için)** — "Bilmenin illegal hissettirdiği beş YouTube kısayolu." / "Başından kalkamayacağın beş site." (sayı + abartı + nesne; "sen" ile açmadan)
- BİÇİM: kanca en fazla 12 kelime ve 2,5 saniye; ilk 3 kelimede araç/platform adı ya da rakam (izleyici neyle ilgili olduğunu hemen görsün = daha geniş kitle önerisi); hook sahnesinin altyazısı da aynı cümle. Kanca bir soru ise cevabı ilk 5 saniyede ver.
- TUTMA: kancadan hemen sonra 1 cümlelik "neden izlemeli" (ödül) ve 5–8. saniyede ilk somut adım; liste videolarında "en iyisi sonda" sözü verildiyse gerçekten sonda olsun.
- PUANLAMA: her video için 5 aday yaz (en az 4 farklı tip), yasak açılış kontrolünden geçenleri hookscore ile puanla. hookscore "sen" hitabını fazla ödüllendiriyor; bu yüzden yasak dışı adaylarda eşik 60 (OK) yeterli. İkisi 60 üstündeyse daha az kullanılmış tipi seç. Log'a tip + skor yaz.
- Haftalık plan (ig-plan) da bu kurala uyar: plan dosyasındaki taslak kancalar yasak kalıptaysa günlük görev onları yeniden yazar.

## KANCA KURALI
- Her gün en az 1 normal video (tercihen 13:00) İDDİALI LİSTE KANCASIYLA açılır. Göktuğ'un örnekleri: "Başından kalkamayacağınız 5 website", "Claude'un illegal özelliklerini kullandığınızı hissedeceğiniz 3 skill". Kalıp: [abartılı ama doğru sonuç] + [sayı] + [araç/site/skill].
- İddia videoda KARŞILANMALI: maddeler gerçekten iyi, doğrulanmış ve ücretsiz/kolay. Liste videosunda her madde 1–2 cümle (ad + ne işe yarar), sahne: `checklist` ya da her madde için `browser`/`repo`. 3 madde ≈ 30 sn, 5 madde için kısa tut.
- Diğer video: yanlış inanç / "bunu bilmiyordun" / sonuç-önce kancası. ig-reel'in 26 formülünden seç; aynı formülü üst üste kullanma (instagram/log.md).
- "İllegal", "yasak" gibi kelimeler sadece abartı; içerik yasal ve güvenli olmalı.

## ElevenLabs kredisi (koruma YOK — Göktuğ 8 Aralık'ta istedi)
- Her gün ÜÇ videoyu da (13:00, 19:00, 20:30 etkileşim) ŞARTSIZ üret; kredi yüzünden hiçbir videoyu atlama. Günlük harcama ~1.300 (normal video ~430–600, etkileşim ~350).
- Başta ve sonda account_get_usage. Kalan kredi 4.000'in altına düştüyse (≈3 günlük üretim) ya da sıfırlamadan önce bitecekse: bildirimin ilk cümlesi ve raporun ilk satırı "⚠️ ElevenLabs kredisi bitmek üzere: kalan X, ~N gün yeter (sıfırlama <tarih>)" + subscription_url.
- Kredi bir videoya yetmeyecek kadar azsa üretebildiğini üret (öncelik 13:00 → 19:00 → 20:30), üretilemeyen slot için "⚠️ <slot> üretilemedi: ElevenLabs kredisi bitti" yaz.

## Sabitler
- ElevenLabs ses: `Göktuğ` — voice_id `QS6dpDGyikBW7Tj1qltx`, model `eleven_v4`, generations_count 1. Tek seslendirme ≈ 500–600 kredi (günde 2); görsel/video ÜRETME (kredi yetmez).
- Buffer (tugpiksel konnektörü): organizasyon `6b153cb2ce16925a772d1601`
  - TikTok `6b153d355ead0a865d3070f8`, Instagram `6b153d125ead0a865d307027` (reel, shouldShareToFeed true), YouTube `6b153d265ead0a865d30709f` (short, categoryId 28 teknoloji / 26 nasıl yapılır-ev-mutfak)
- Depolar: `goktu78/tugpiksel-studio` = bu depo (stüdyo, videolar, story'ler, log; Buffer medya adresleri buradan). `goktu78/tugpiksel` = SADECE LISTE.md + README (DM linki; oraya video/görsel/başka dosya KOYMA). sonra-media'ya DOKUNMA.
- Medya barındırma: klasör `videos/`, dosyalar `YYYY-MM-DD-1.mp4` (13:00), `YYYY-MM-DD-2.mp4` (19:00), `YYYY-MM-DD-e.mp4` (etkileşim, 20:30). Dosya < 50 MB olmalı.
- Fontlar: sistemdeki Inter / Inter Display. Ses efektleri: `sfx/` (Kenney CC0 + sentez).

## Adımlar
0. Bu adımları iki konu için uygula (2–9), sonra log'a iki satır yaz.
1. **Konu seç** — `log.md`'ye bak, tekrar etme. ÇİZGİ: Göktuğ'un net isteği — "herkesin bildiği şeyler DEĞİL; insanların bilmediği, gerçekten kullanabileceği, çok yararlı şeyler TANITIYORUZ." Örnek ton: Claude'a ses dinleten audio-transcriber skill'i.
   - EVET: az bilinen yapay zekâ araçları/siteleri ve ne işe yaradıkları; Claude/ChatGPT skill'leri, GPT'ler, eklentiler; işe yarar açık kaynak GitHub projeleri (yıldızı yüksek, gerçekten çalışan); telefonda/bilgisayarda çoğu kişinin bilmediği güçlü özellikler (ör. iPhone Kısayollar otomasyonları, Android geliştirici seçenekleri, Windows PowerToys, gizli tarayıcı özellikleri); ücretsiz alternatifler (pahalı yazılımın bedava muadili); somut iş/okul hack'leri (tek tıkla PDF→Excel, ekran görüntüsünden metin vb.).
   - HAYIR: herkesin bildiği genel tavsiyeler (şarj %80, ekmek saklama, "şifreni güçlü yap", "uçak modunu aç" vb.), belirsiz "5 ipucu" listeleri, doğrulanmamış iddialar.
   - Test: "Ortalama bir Türk telefon/bilgisayar kullanıcısı bunu muhtemelen BİLMİYOR ve izledikten sonra 5 dakika içinde KULLANABİLİR mi?" İkisi de evet değilse konuyu değiştir.
   - Tanıtılan araç/skill/site için: adı, ne yaptığı, nasıl kurulduğu/kullanıldığı, ücretli mi, güvenlik notu (kaynağı, denetimleri). Kurulum komutlarını resmi sayfadan birebir al.
2. **Senaryo (25–32 sn, ~60–75 kelime — kredi için kısa tut)**
   - 0–2 sn güçlü kanca (izleyicinin hatası / şaşırtıcı sonuç), sonra "Sebebi şu:", ortada merak sorusu ("Peki …?"), net uygulanabilir adım, en sonda kapanış.
   - **KAPANIŞ KURALI (Göktuğ: her videoda söylenince bayıyor):** "Sonra'ya kaydet" kapanışı ve `sonra_cta` sahnesi GÜNDE TEK VİDEODA, YALNIZ 19:00 videosunda olur:
     "Hemen … . Bu videoyu da Sonra'ya kaydet, senin yerine otomatik kategorilesin."
     13:00 videosu ve etkileşim videosu sonra'dan HİÇ bahsetmez (ne seslendirmede ne altyazıda ne sahnede). 13:00 videosu kısa bir kapanışla biter (kancayı yankılayan tek cümle ya da "Kaydet, lazım olacak."), son sahnesi `big` (pose `wave`).
   - `work/script.txt` = altyazı metni (doğru yazım: Ayarlar'a, Sonra'ya, %80 yerine "yüzde seksen" yaz — sayıları yazıyla yaz).
   - Seslendirme metni = aynı metin ama kesme işaretleri kaldırılmış: Ayarlar'a→Ayarlara, Pil'e→Pile, Sonra'ya→Sonraya. Kelime sayısı aynı kalmalı.
3. **Seslendir** — creative_generate_speech (yukarıdaki ses/model, 1 take). creative_get_generations ile preview_url'i al, `curl` ile `work/voice.mp3`'e indir.
4. **GERÇEK GÖRSEL KURALI (Göktuğ istedi — her normal videoda en az 1, tercihen 2 gerçek görsel)** — Tanıtılan şeyin GERÇEK görüntüsü izleyiciyi ikna eder; yalnız kodla çizilmiş kartlar yetmez.
   - Kaynak 1 (önce bu): aracın resmi GitHub deposu → `python3 scripts/shots.py <owner/repo> work/shots 8` (README görselleri; azsa depodaki ekran görüntüleri). Bulut ortamından canlı sitelere erişilemez; yalnız raw.githubusercontent.com ve Wikimedia çalışır. Kapalı kaynak bir aracın da çoğu zaman resmi bir GitHub deposu (docs, uzantı, örnekler) vardır, önce ona bak.
   - Kaynak 2: Wikimedia Commons'taki ekran görüntüsü → `python3 scripts/stock.py "<araç adı> screenshot" work/q1 8` (yalnız serbest lisanslı).
   - `work/shots/sheet.jpg`'ye MUTLAKA bak; yalnız aracın kendi arayüzünü gösteren görseli seç. Seçme: başka markaların logoları, çizgi film/film karakterleri, memler, gerçek kişi fotoğrafları, alakasız görseller. Görseli değiştirip "gerçek" diye sunma; araca ait olmayan arayüz uydurma.
   - Sahne: `shot` (aşağıda). Yatay ekran görüntüsü → `browser` (url = aracın gerçek adresi) ya da `plain`; dikey (telefon) ekran görüntüsü → `phone`. `focus` + `zoom` ile önemli bölgeye yavaşça yaklaş, `hl` ile anlatılan düğmeyi/alanı o kelimede çerçevele.
   - Gerçek görsel bulunamazsa TEMSİLİ GRAFİK: kodla çizilen kartlar (browser, keys, terminal, flow, checklist) aracın gerçek adımlarını gösterir; marka logosu çizme, gerçek ekran gibi sunma. Raporda "gerçek görsel bulunamadı: <araç>" yaz.
   - Kredi: `shot` sahnesinin `credit` alanına ve Instagram + YouTube açıklamasına "Görsel: <owner>/<repo> (GitHub, <lisans>)" ya da Wikimedia kredisi (credits.json'da hazır).
   - Etkileşim videosunda da mümkünse 1 gerçek görsel kullan (zorunlu değil).
5. **Spec yaz** (`work/spec.json`, örnek: `example_spec_v2.json`). Alanlar: `audio`, `script`, `topic` (sol üst, kısa), `tail` 2.0, `keywords` (altyazıda mavi piksel kapsül olacak 1–3 kelime: araç adı, LİSTE…), `beats`.
   **(ESKİ STİL v2 — artık engine4/STİL v4 geçerli)** kraliyet mavisi (35,72,230) tek ana renk, açık zemin + ince ızgara, beyaz kartlar, piksel köşeli kapsüller/piksel süsler, altyazı ÜSTTE cümle düzeninde kelime kelime, sol üst konu kapsülü, sağ üst sahne ilerleme kareleri + @tugpiksel, alt ortada avatar POZLARI ile konuşur.
   Her sahnede `pose`: `point` (anlatırken/karta gösterirken, varsayılan), `shrug` (sorun/kanca), `fists` (büyük açıklama, "işte bu"), `thumbs` (sonuç/çıktı), `wave` (kapanış/CTA). Poz her sahnede değişebilir; aynı poz 2'den fazla sahne üst üste olmasın.
   Sahne tipleri (`at` = başladığı kelime, sırayla; `*_at` alanları kelime ya da sahne başından saniye):
   - `chat` {title, msgs:[{from:"me"|"ai", text|file, meta, at, bad}]}  — kanca: yapay zekâya sorulan, başaramadığı şey
   - `big` {lines:[[metin, null|"hl"]], hl_at, sub, sfx}  — büyük vurgu; "hl" satırı mavi piksel kutuyla açılır, sub = mono araç adı
   - `flow` {inputs:[[dosya/girdi, at]], tool, go_at, tool_sub, done}  — girdiler araca akar
   - `transcript` {title, lines:[[zaman, konuşmacı, metin, at]]}  — yazıya dökme/çıktı örneği
   - `checklist` {title, items:[[metin, at, mono_etiket]]}  — özellikler/çıktılar, n/N sayacı
   - `terminal` {cmd, type_at, cps, out:[[metin, at]], badge}  — kurulum komutu (resmi sayfadan BİREBİR)
   - `browser` {url, type_at, title, lines:[[metin, at]]}  — site tanıtımı
   - `repo` {owner, name, desc, stars, lang, star_at}  — GitHub projesi (yıldız sayısını repo sayfasından al)
   - `keys` {keys:[[tuş, at]], result}  — kısayollar
   - `photo` {path, pan, chip}
   - `shot` {path, frame: "browser"|"phone"|"plain", url, focus:[fx,fy], zoom (1.0–1.7), hl:[[x,y,w,h,at]] (görsel oranları 0–1), chip, credit}  — GERÇEK ekran görüntüsü cihaz çerçevesinde (yatay görsel telefona konmaz, otomatik browser olur)
   - `comment_cta` {keyword:"LİSTE", type_at:"liste", dm_at:"mesajla", dm_text, link:"LISTE.md"}  — etkileşim videosu sonu
   - `sonra_cta` {more_at, save_at, cat_at, category}  — YALNIZ 19:00 videosunun son sahnesi. UYGULAMA HAKKINDA YANLIŞ BİLGİ YOK: `category` yalnız uygulamanın gerçek kategorilerinden biri: İzle / Git / Oku / Satın Al / Dinle / Yap ("Teknoloji" gibi uydurma kategori YOK; motor başka değeri reddeder). Videonun konusuna uyanı seç: araç/ayar/kısayol → Yap, site/okunacak içerik → Oku, video → İzle, podcast/müzik → Dinle, ürün → Satın Al, yer/gezi → Git. Sahne gerçek kaydetme akışını gösterir: Paylaş → ••• (Diğer) → Sonra'ya Kaydet. Seslendirme ve altyazıda da uygulamada olmayan özellik söyleme. (13:00 videosu `big` + pose `wave` ile biter; etkileşim videosu `comment_cta` ile)
   Her 1.5–3 sn'de bir şey değişsin (yeni kart, satır, tik). Yeni ihtiyaç olursa engine2.py'ye aynı stilde Beat ekle (renk sabitleri RB/INK/WHITE, `card`, `pxbox`, `pill`, her olaya bir sfx) ve repoya geri yaz.
5b. **KAPAK (her video, zorunlu — Göktuğ: profil ızgarası düzenli olsun)** — Her videonun (13:00, 19:00, etkileşim) kendine özel kapağı aynı şablonla yapılır: `STUDIO=$PWD python3 scripts/cover.py work/cover.json work/cover.png`.
   - cover.json: `tag` (kategori: YAPAY ZEKÂ / WINDOWS / iPHONE / ANDROID / SİTE / GITHUB / MAC), `lines` (videonun kancasının kısaltılmış hali, 2–4 kısa satır, en önemli 1 kelime/ifade `hl`), liste videosunda `number`, TEK görsel: `image` (o videoda kullanılan GERÇEK ekran görüntüsü + `url`) > `keys` (kısayol) > `items` (2–5 kısa madde), `pose`, etkileşim videosunda `kind: "liste"`.
   - Kapağa bak: yazı taşmıyor, rozet başlığa binmiyor, önemli her şey ortadaki 1080x1350 alanda (ızgara kırpması).
   - Videoya göm: render ve süre kontrolünden SONRA `STUDIO=$PWD python3 scripts/cover.py --embed work/out.mp4 work/cover.png work/final.mp4` (kapak ilk 0,1 sn; izleyici fark etmez). Yüklenen dosya final.mp4.
   - Buffer: Instagram ve TikTok video varlığında `metadata.thumbnailOffset: 33` (kapak karesini seçer). YouTube Shorts kapağı API ile seçilemiyor; dosya aynı.
   - covers/YYYY-MM-DD/<1|2|e>.png + .json olarak da push et.

6. **Render** — önce kontrol kareleri: `PREVIEW=1.0,4.2,9.5 STUDIO=$PWD python3 scripts/engine2.py work/spec.json work/pv` (work/pv_*.png), bak; sonra `STUDIO=$PWD python3 scripts/engine2.py work/spec.json work/out.mp4` (~30 sn). Fontlar: Inter (sistem) + `fonts/JetBrainsMono-*`. Pozlar: `poses/<poz>_<0|1|2>.png`.
7. **Kontrol** — en kalabalık 4–6 anı ffmpeg ile kare olarak al, gerçekten bak: taşan yazı, üst üste binen öğe, yanlış zamanlanmış sahne yok. Sorun varsa düzelt, tekrar render.
8. **Yükle** — `cp work/out.mp4 ../videos/YYYY-MM-DD-1.mp4`, commit, `git -c push.negotiate=true push`. raw URL'nin 200 döndüğünü kontrol et. Buffer'a commit SHA'lı adresi ver (`https://raw.githubusercontent.com/goktu78/tugpiksel-studio/<git rev-parse HEAD>/videos/<dosya>`) — main adresi push sonrası birkaç dakika önbellekten 404 dönebiliyor. Push reddedilirse: `git fetch --depth=50 origin main && git rebase origin/main` sonra tekrar push.
9. **Paylaş** — her video 3 kanala aynı anda `customScheduled`: 1. video 13:00, 2. video 19:00 (+03:00); saat geçtiyse sıradaki boş saat ya da şimdi+15 dk. `isAiGenerated: false` (Göktuğ'un tercihi: AI etiketi yok). Buffer ücretsiz plan en fazla 10 zamanlanmış gönderi tutar.
   - Metin: kanca cümlesi + 1–2 cümle özet + "Kaydet, lazım olacak 📌" + 4–8 Türkçe hashtag (#pratikbilgi her zaman). Instagram ve YouTube açıklamasına görsel kredisi: "Görseller: <yazar> (<lisans>) / Wikimedia Commons".
   - YouTube başlığı: konu + emoji + #shorts.
10. **Log** — `log.md`'ye satır ekle (tarih, konu, kategori, görseller+lisans, Buffer post id'leri), commit + push.

## Etkileşim videosu (her gün, SADECE Instagram, 20:30)
- Amaç yorum toplamak. Videoda değerli bir bilginin ÖZETİ verilir, tam hali "Yoruma LİSTE yaz, sana mesajla göndereyim" ile DM'den gider.
- Anahtar kelime HER ZAMAN `LİSTE` (CreatorFlow'da tek kural canlı: TÜM gönderilerde yorumda LİSTE/LISTE/liste geçerse DM ile https://github.com/goktu78/tugpiksel/blob/main/LISTE.md linki gider). Kelimeyi değiştirme.
- Konu fikirleri: 5 hazır prompt (farklı alanlar), ücretsiz yapay zekâ siteleri, telefonda gizli ayarlar listesi, Windows/Mac kısayol listesi, dolandırıcılık mesajı örnekleri, ücretsiz kurs/kaynak listesi, uygulama önerileri…
- Senaryo 15–22 sn (~40–50 kelime): kanca → listenin maddelerinin SADECE adları → "…tam haliyle istiyorsan, yoruma LİSTE yaz, sana mesajla göndereyim." (Seslendirmede "liste" küçük; altyazıda LİSTE.) sonra_cta YOK.
- Sahne akışı (v2): chat/big kanca → checklist ya da flow (madde adları) → (terminal/browser) → `comment_cta` {keyword:"LİSTE", type_at:"liste", dm_at:"mesajla", dm_text:"İşte …, hepsi burada →"}.
- `goktu78/tugpiksel` deposundaki LISTE.md'nin EN ÜSTÜNE (başlık + sonra. satırının altına, ilk `---`'den sonra) yeni bölüm ekle: `## <tarih> — <saat> videosu: <kanca/başlık>` ve maddelerin tam, kopyalanabilir, gerçekten işe yarar içeriği (kod bloklarıyla). Eski bölümleri silme. Bilgiyi doğrula. Bölümler arasında TEK `---`.

## LISTE.md HER İÇERİĞİ KAPSAR (zorunlu)
CreatorFlow, HANGİ gönderiye LİSTE yazılırsa yazılsın aynı LISTE.md linkini DM'den gönderir. Bu yüzden o gün yayınlanan HER içeriğin bölümü LISTE.md'de olmalı:
- 13:00 videosu, 19:00 videosu ve 20:30 etkileşim videosu: her biri için ayrı bölüm (`## <tarih> — 13:00 videosu: …`). Normal videolarda bölüm kısa olabilir (araç adları + resmi linkler + kurulum/kullanım adımları + ücretli mi).
- Carousel günleri (plan): o günün carousel'i için de bölüm (`## <tarih> — Carousel: …`), içerik carousels/<tarih>/spec.json'dan, linklerle.
- Aynı gün içinde sıra yayın saatine göre en geç olan en üstte (20:30 → 19:00 → 13:00 → carousel 12:30). Bölüm başlığı zaten varsa tekrar ekleme.
- Tarihi gelmemiş içeriğin bölümünü önceden EKLEME (ör. pazartesi hazırlanan çarşamba carousel'i); o gün günlük görev ekler.
- Göktuğ'un deposuna (goktu78/tugpiksel) LISTE.md dışında hiçbir şey konmaz.
- Dosya `videos/YYYY-MM-DD-e.mp4`. Buffer'da yalnız Instagram (reel, shouldShareToFeed true, isAiGenerated false), 20:30. Açıklama: kanca + madde adları + "👇 Yoruma LİSTE yaz, tam halini DM'den göndereyim." + 5–6 hashtag + görsel kredisi.

## Story (HER GÜN, sadece Instagram) — ayrı görev çalıştırır
- **GÜNDE 1 KARE (Göktuğ 13 Aralık: "storyi günlük 1 tane at").** Her gün tek kare, 19:30. Tip dönüşümlü: cover → question → link → cover … (en son stories/*/spec.json tek kareyse sıradaki tip; link karesinde liste/sonra kendi arasında dönüşümlü). Aşağıdaki 3 kare / 3 dakika ara kuralı artık geçersiz; kare tanımları aynen geçerli.
- İçerik: DÜNÜN (yoksa son iki günün) yayınlanmış videoları ve carousel'leri (log.md'den, İPTAL hariç). Bugünün videosu değil — izlenmeyenleri geri çağırmak amaç. Art arda iki gün aynı videoyu kapak yapma.
- 3 kare, `STUDIO=$PWD python3 scripts/stories2.py SPEC OUTDIR` (v2 stili; spec örneği `example_story_v2.json`; eski stories.py KULLANILMAZ). Önce `ig-story` + `ig-human` skill'leriyle kare metinlerini yaz:
  - Kare 1 `cover` {video: "../videos/<dosya>.mp4", t: kancanın en güçlü saniyesi, tag "KAÇIRDIYSAN", text, hl}: son iki günün en güçlü videosundan kare, telefon kartında + merak cümlesi.
  - Kare 2 `question` {text, hl, sub, pose}: o videoların konusuyla ilgili tek soru + "Yanıtla, …" (DM'e yanıt iste).
  - Kare 3 `link` {tag, text, hl, sub, kind: "liste" (items: LISTE.md'deki son başlıklar; altta "Videoya yaz: LİSTE" kutusu) | "sonra" (altta "App Store / Google Play'de 'sonra.' ara")}: dönüşümlü. LİNK YOK (Göktuğ: story'lere link/kaydır koyma) — Buffer'a metadata.instagram.link EKLEME, karelere "linke dokun/kaydır" yazma.
- SIRA ÖNEMLİ: Buffer kareleri aynı dakikada atınca sıra karışıyor (6 Aralık'ta 3. kare 2.'den önce çıktı). Kareleri 3'er dakika arayla zamanla: 19:30 / 19:33 / 19:36. Zamanladıktan sonra list_posts ile üç gönderinin dueAt sırasını kontrol et.
- Kareleri `stories/YYYY-MM-DD/` altına push et, SHA'lı raw URL ile zamanla (type story, shouldShareToFeed false). Her kareye bak; yazılar y=250–1600 arasında, emoji yok (font çizemiyor).
- Buffer ücretsiz plan en fazla 10 zamanlanmış gönderi; dolarsa story'yi bir sonraki boş zamana kaydır ve raporda söyle.
