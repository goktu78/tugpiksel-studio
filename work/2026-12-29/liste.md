## 29 Aralık 2026 — 20:30 videosu: CV için 5 prompt, başvurun hazır

ChatGPT, Gemini ya da Claude'un ücretsiz sürümüne kopyala-yapıştır yap. Köşeli parantezleri kendi bilgilerinle doldur. Hepsinde aynı kural var: **bilmediği bir şeyi uydurmasın, önce sana sorsun.** CV'ne yazdığın her rakamın arkasında durabilmelisin.

1. **Deneyimini maddeye çevir**
```
Aşağıdaki iş deneyimimi CV maddelerine çevir. Her madde bir eylem fiiliyle başlasın, ne yaptığımı ve sonucunu söylesin, en fazla 2 satır olsun. Sonucu ölçen bir rakam yoksa uydurma; önce bana sor (kaç kişi, yüzde kaç, ne kadar sürede). Deneyimim: [görev, şirket, süre ve ne yaptığını düz cümlelerle yaz]
```
2. **İlana göre uyarla**
```
Aşağıda iş ilanı ve CV'm var. İlanda geçen beceri ve anahtar kelimeleri çıkar, CV'mde hangileri eksik ya da zayıf, tablo halinde göster. Sonra CV'mdeki maddeleri bu ilana göre yeniden sırala ve kelimelerini uyarla. Bende olmayan bir deneyimi ekleme. İlan: [ilan metni] CV: [CV metni]
```
3. **Ön yazı**
```
Bu ilana ön yazı (cover letter) yaz. En fazla 200 kelime, 3 paragraf: 1) neden bu şirket ve bu pozisyon, 2) ilana en çok uyan iki deneyimim, rakamlarıyla, 3) kısa kapanış ve görüşme isteği. "Büyük bir heyecanla" gibi kalıp cümleler kullanma. İlan: [ilan metni] Benim hakkımda: [3–4 madde]
```
4. **LinkedIn özeti**
```
LinkedIn "Hakkında" bölümüm için birinci tekil şahısla, samimi bir özet yaz. İlk cümle ne iş yaptığımı ve kime faydalı olduğumu söylesin (profilde "devamını gör"den önce görünen kısım bu). Sonra 3 somut başarı, en sonda ne tür fırsatlara açık olduğum. En fazla 1.000 karakter. Bilgilerim: [alan, deneyim yılı, 3 başarı, aradığın iş]
```
5. **Mülakat provası**
```
Bu ilan için mülakatçı ol. Bana sırayla 5 soru sor: 2 genel, 2 teknik ya da işe özel, 1 zor soru (ör. en büyük zayıflığın). Her seferinde tek soru sor ve cevabımı bekle. Her cevabımdan sonra 1) neyi iyi söyledim, 2) neyi daha net söyleyebilirdim, 3) daha güçlü bir örnek cevap yaz. İlan: [ilan metni]
```

İpucu: CV'ne kişisel bilgilerini (T.C. kimlik no, adres gibi) yapıştırma; prompta sadece iş deneyimini ver.

---

## 29 Aralık 2026 — 19:00 videosu: Claude'un bedava sürümü yükseltildi, 3 fark

Anthropic 21 Aralık 2026'da **Claude Sonnet 5.6**'yı ücretsiz planın varsayılan modeli yaptı ([duyuru](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6)). Türkiye desteklenen ülkeler arasında ([liste](https://support.claude.com/en/articles/8461763-where-can-i-access-claude)).

1. **Daha akıllı model:** Anthropic'e göre Sonnet 5.5'ten belirgin şekilde daha iyi, ücretsiz hesapta varsayılan.
2. **Daha net cevaplar:** İlk test edenler cevapların daha anlaşılır ve okunması daha kolay olduğunu söylüyor.
3. **Uzun belgede hata yakalama:** Anthropic'in paylaştığı bir dış testte 540 sayfalık şirket belgelerinde saklanan hataların %94'ünü buldu (Sonnet 5.5: %65).

**Nasıl denenir:** [claude.ai](https://claude.ai)'ı aç → ücretsiz hesapla gir → **+** ile belgeni ekle → şunu yaz:
```
Bu belgedeki hataları ve birbiriyle çelişen yerleri, sayfa numarasıyla listele. Emin olmadığın yerleri ayrıca belirt.
```
Ücretsiz planda 5 saatlik ve haftalık kullanım sınırı var ([fiyatlar](https://claude.com/pricing)). Opus 5.6, Claude 3D Builds ve bilgisayar kullanımı ücretli planlarda.

---

## 29 Aralık 2026 — 13:00 videosu: 5 bedava site, sıfır üyelik

1. **PDF24 Tools** — [tools.pdf24.org/tr](https://tools.pdf24.org/tr/): PDF birleştirme, bölme, küçültme (sıkıştırma), Word'e çevirme, OCR, imza… Hepsi ücretsiz ve sınırsız; dosyalar en geç 1 saat sonra sunucudan siliniyor. Dosyanın bilgisayardan çıkmasını istemiyorsan ücretsiz masaüstü sürümü PDF24 Creator.
2. **PairDrop** — [pairdrop.net](https://pairdrop.net): Telefonda ve bilgisayarda aynı siteyi aç, birbirlerini görünce dosyayı sürükle ya da dokun, gönder. Aynı Wi-Fi'de değilsen "Pair devices" ile eşleştir. Üyelik yok, açık kaynak ([GitHub](https://github.com/schlagmichdoch/pairdrop)).
3. **draw.io** — [app.diagrams.net](https://app.diagrams.net): Akış şeması, zihin haritası, organizasyon şeması. Ücretsiz, hesap istemiyor; PNG, SVG, PDF olarak dışa aktarıyor. Masaüstü uygulaması: [drawio.com](https://www.drawio.com).
4. **Diffchecker** — [diffchecker.com](https://www.diffchecker.com): İki metni yan yana yapıştır, eklenen/silinen/değişen her satır renkleniyor. Karşılaştırmak için üyelik gerekmiyor; kaydetmek/paylaşmak için hesap gerekiyor, bazı özellikler Pro'da.
5. **Ninite** — [ninite.com](https://ninite.com): Listeden programları işaretle (Chrome, VLC, 7-Zip, Spotify…) → "Get Your Ninite" → indirdiğin tek dosyayı çalıştır, hepsini arka planda kuruyor; reklam eklentisi kurmuyor. Aynı dosyayı sonra tekrar çalıştırırsan programları güncelliyor. Windows 11/10, ev kullanımı ücretsiz.
