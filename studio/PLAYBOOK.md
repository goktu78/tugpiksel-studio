# tugpiksel — günlük "pratik bilgi" videosu

Her gün 2 normal video + 1 etkileşim videosu (sadece Instagram), iki günde bir story. Ana alan TEKNOLOJİ (Göktuğ'un tercihi): Göktuğ'un pixel art avatarı altta ortada konuşur, arkada konuyla ilgili gerçek stok
fotoğraflar ve kodla çizilmiş hareketli grafikler oynar. Ses, Göktuğ'un ElevenLabs klonu. Videolar 13:00 ve 19:00'da
tugpiksel Buffer hesabındaki TikTok + Instagram + YouTube kanallarına gider.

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
   - 0–2 sn güçlü kanca (izleyicinin hatası / şaşırtıcı sonuç), sonra "Sebebi şu:", ortada merak sorusu ("Peki …?"), net uygulanabilir adım, en sonda:
     "Hemen … . Bu videoyu da Sonra'ya kaydet, senin yerine otomatik kategorilesin."
   - `work/script.txt` = altyazı metni (doğru yazım: Ayarlar'a, Sonra'ya, %80 yerine "yüzde seksen" yaz — sayıları yazıyla yaz).
   - Seslendirme metni = aynı metin ama kesme işaretleri kaldırılmış: Ayarlar'a→Ayarlara, Pil'e→Pile, Sonra'ya→Sonraya. Kelime sayısı aynı kalmalı.
3. **Seslendir** — creative_generate_speech (yukarıdaki ses/model, 1 take). creative_get_generations ile preview_url'i al, `curl` ile `work/voice.mp3`'e indir.
4. **Stok görsel** — `python3 scripts/stock.py "<ingilizce sorgu>" work/q1 8` (Wikimedia Commons, CC0/PD/CC BY/BY-SA). `sheet.jpg`'ye bakıp en iyi 1–3 görseli seç; `credits.json`'dan yazar + lisansı not et. Logo/marka baskın, kötü ya da alakasız görsel kullanma. Yeterli görsel yoksa grafik sahneleriyle devam et.
5. **Spec yaz** (`work/spec.json`, örnek: `example_spec.json`). Alanlar: `audio`, `script`, `topic` (sol üst başlık, kısa), `tail` 2.2, `beats`.
   Sahne tipleri (`at` = sahnenin başladığı kelime, sırayla):
   - `photo` {path, pan:[a,b], py, zoom, chip}
   - `slam` {lines:[[metin, renk|null]], size, icon:"warn", sfx}  — kanca/vurgu
   - `range` {mode:"ends"|"ideal", title, head}  — pil barı tarzı aralık
   - `question` {lines, answer_at, answer, answer_color, answer_sfx}  — damga (varsayılan "HAYIR" kırmızı/wrong; olumlu cevap için örn. "DONDUR", [61,220,151], "confirm")
   - `bars` {title, head, items:[[etiket, alt etiket, 0–1 değer, "bad"|"good"|null, at_kelime|null]], tags:{bad, good}}  — karşılaştırma çubukları
   - `steps` {title, head, items:[[metin, at_kelime]]}  — numaralı adımlar, söylendikçe açılır
   - `keys` {title, head, keys:[[tuş, at_kelime]], result}  — klavye kısayolu, tuşlar söylendikçe basılır
   - `capture` {select_at, copy_at, window, lines}  — ekranda alan seçme + 'Panoya kopyalandı' (ekran/OCR/kopyalama araçları için)
   - `phone` {label, steps:[{title, rows, tap, tap_at}, {title, rows:[[ad,"toggle"]], toggle, toggle_at}]}
   - `chart` {hold_at, top_at}  — gece şarj eğrisi (konuya özel; gerekirse engine.py'ye yeni tip ekle)
   - `cta` {lines, save_at}
   - `sonra_cta` {more_at, save_at, cat_at, category}  — HER videonun son sahnesi. category: İzle / Git / Oku / Satın Al / Dinle / Yap (pratik bilgi için genelde "Yap" ya da "Oku").
   Her 2–4 sn'de sahne değişsin. Konu yeni bir grafik istiyorsa (karşılaştırma, sayaç, liste) engine.py'ye aynı tasarım diliyle yeni Beat sınıfı ekle (renkler INK/PAPER/YEL/RED/GRN, Inter Display, her olaya bağlı bir sfx) ve repo'ya geri yaz.
6. **Render** — `STUDIO=$PWD python3 scripts/engine.py work/spec.json work/out.mp4` (~1 dk). Kelime zamanları `work/out.mp4.json`'da.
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
- Sahne akışı: photo → slam → steps (madde adları) → `comment_cta` {keyword:"LİSTE", type_at:"liste", dm_at:"mesajla", dm_text:"İşte …, hepsi burada →"}.
- `goktu78/tugpiksel` deposundaki LISTE.md'nin EN ÜSTÜNE (başlık + sonra. satırının altına, ilk `---`'den sonra) yeni bölüm ekle: `## <tarih> — <başlık>` ve maddelerin tam, kopyalanabilir, gerçekten işe yarar içeriği (kod bloklarıyla). Eski bölümleri silme. Bilgiyi doğrula.
- Dosya `videos/YYYY-MM-DD-e.mp4`. Buffer'da yalnız Instagram (reel, shouldShareToFeed true, isAiGenerated false), 20:30. Açıklama: kanca + madde adları + "👇 Yoruma LİSTE yaz, tam halini DM'den göndereyim." + 5–6 hashtag + görsel kredisi.

## Story (İKİ GÜNDE BİR, sadece Instagram) — ayrı görev çalıştırır
- İçerik: SON İKİ GÜNÜN yayınlanmış videoları (log.md'den, İPTAL olanlar hariç). Bugünün videosu değil — geçmiş videoları hatırlatıp izlenmeyenlere geri çağırmak amaç.
- 3 kare, `scripts/stories.py SPEC OUTDIR` (spec örneği: `stories/2026-12-06/spec.json`; tipler cover / question / link):
  - Kare 1 `cover`: son iki günün en güçlü videosunun stok fotoğrafı + "Bunu kaçırdıysan…" tarzı merak cümlesi (tag "KAÇIRDIYSAN").
  - Kare 2 `question`: o videoların konusuyla ilgili tek soru + "Yanıtla — …" (DM'e yanıt iste).
  - Kare 3 `link`: dönüşümlü — bir story gününde LISTE.md (en son liste başlığı), diğerinde sonra. uygulaması (App Store https://apps.apple.com/tr/app/id6819872471 / Google Play https://play.google.com/store/apps/details?id=com.goktug.sonra). Buffer `metadata.instagram.link`.
- SIRA ÖNEMLİ: Buffer kareleri aynı dakikada atınca sıra karışıyor (6 Aralık'ta 3. kare 2.'den önce çıktı). Kareleri 3'er dakika arayla zamanla: 19:30 / 19:33 / 19:36. Zamanladıktan sonra list_posts ile üç gönderinin dueAt sırasını kontrol et.
- Kareleri `stories/YYYY-MM-DD/` altına push et, SHA'lı raw URL ile zamanla (type story, shouldShareToFeed false). Her kareye bak; yazılar y=250–1600 arasında, emoji yok (font çizemiyor).
- Buffer ücretsiz plan en fazla 10 zamanlanmış gönderi; dolarsa story'yi bir sonraki boş zamana kaydır ve raporda söyle.
