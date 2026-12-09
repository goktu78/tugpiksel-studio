#!/usr/bin/env bash
# ig-* araçlarını kurar (humanize, detect, hookscore, beats, caption, swipe). Kaynak: ig-human SKILL.md kurulum bloğu.
# Kullanım: source studio/scripts/ig_tools_setup.sh  -> $HUMAN $REEL $CAPTION $VIRAL tanımlı olur
IG="${TMPDIR:-/tmp}/ig-agent-skill"
if [ ! -f "$IG/.ready-all" ]; then
  rm -rf "$IG"
  git clone -q https://github.com/Jakeschincariol/instagram-agent-skill "$IG" \
    && git -C "$IG" checkout -q d03c56bb598be770c60b201f94237e5d1a4268a6 \
    && python3 -I - "$IG/skills" <<'PY' && touch "$IG/.ready" "$IG/.ready-all"
import json, pathlib, re, sys
root = pathlib.Path(sys.argv[1]); TRL = "ÇĞİÖŞÜÂÎÛçğıöşüâîû"; MARK = "# --- TR PATCH ---"
W_OLD = 'WORD_RE = re.compile(r"[A-Za-z0-9$%\'’-]+")'
W_NEW = 'WORD_RE = re.compile(r"[A-Za-z' + TRL + '0-9$%\'’-]+")'
IS_TR = r'''
_TR_STOP = {"ve", "bir", "bu", "şu", "için", "ile", "çok", "ama", "gibi", "daha", "ben", "sen", "biz", "siz", "da",
    "de", "ki", "ne", "mi", "mı", "mu", "mü", "değil", "var", "yok", "kadar", "sonra", "önce", "her", "artık", "bunu",
    "şunu", "nasıl", "neden", "kimse", "hiç", "olan", "olarak", "diye", "eğer", "şey", "bile", "sadece"}
def is_tr(text):
    w = re.findall(r"[A-Za-zÇĞİÖŞÜçğıöşü]+", text)
    if not w:
        return False
    hits = sum(1 for x in w if x.lower() in _TR_STOP or re.search(r"[çğışöüÇĞİŞÖÜ]", x))
    return hits >= 1 and hits / len(w) >= 0.12
'''

def patch(path, fn):
    p = root / path
    s = p.read_text(encoding="utf-8")
    if MARK not in s:
        s2 = fn(s)
        if s2 == s or MARK not in s2:
            raise SystemExit(f"TR patch could not be applied to {path}")
        p.write_text(s2, encoding="utf-8")

def rep(s, old, new):
    if old not in s:
        raise SystemExit(f"TR patch anchor missing: {old[:50]!r}")
    return s.replace(old, new, 1)

# ---------- ig-reel: hookscore.py + beats.py ----------
def reel_hook(h):
    h = rep(h, W_OLD, W_NEW)
    h = rep(h, 'PROPER_RE = re.compile(r"(?<!^)\\b[A-Z][a-z]{2,}\\b")', 'PROPER_RE = re.compile(r"(?<!^)\\b[A-ZÇĞİÖŞÜ][a-zçğıöşü]{2,}\\b")')
    block = MARK + r'''
SPOKEN_NUMBERS |= {"sıfır", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz", "yirmi", "otuz",
    "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan", "yüz", "bin", "milyon", "milyar", "düzine", "yarım", "iki katı"}
MONEY_WORDS |= {"lira", "tl", "dolar", "euro", "kuruş", "maaş", "kira", "kâr", "kar", "ciro", "gelir", "fiyat", "fiyatı"}
STAKES |= {"kimse", "kimsenin", "asla", "hiç", "hiçbir", "hiçbiri", "hiçbirine", "hiçbirini", "yanlış", "hata", "hatası",
    "hatayı", "kaybettim", "kaybettin", "kaybediyorsun", "kayıp", "bedava", "ücretsiz", "değil", "yok", "ama", "ancak",
    "fakat", "sadece", "bile", "hâlâ", "hala", "zaten", "yerine", "olmadan", "yasak", "sır", "sırrı", "gizli", "gerçek",
    "gerçekten", "aslında", "pişman", "bırak", "sil", "unut", "boşa", "israf", "yalan", "tehlike", "uyarı", "en",
    "kötü", "berbat", "batırdım", "kovuldum", "kazandım", "kazandıran", "kurtardı", "bitirdi", "durdur"}
WEAK_OPENERS += ["merhaba", "selam", "selamlar", "arkadaşlar", "bugün", "evet", "şimdi", "aslında", "yani", "işte",
    "hepinize", "bu videoda", "bir şey", "biliyor musun", "biliyor muydunuz"]
IMPERATIVES |= {"bırak", "sil", "kaydet", "dene", "izle", "oku", "kullan", "yap", "yaz", "gönder", "başla", "kopyala",
    "çal", "unut", "durdur", "bak", "koy", "asla", "sakın"}
DEALBREAKERS += [
    (re.compile(r"(?i)^\s*(?:merhaba|selam(?:lar)?|herkese merhaba|hey arkadaşlar|arkadaşlar)\b"),
     "Selamlama. Akışa kimse selamlanmaya gelmedi."),
    (re.compile(r"(?i)\b(?:bu videoda|bugünkü videoda|size (?:\S+\s+){0,3}göstereceğim|anlatacağım)\b"),
     "Video girizgâhı. Sil ve doğrudan sonuçla aç."),
    (re.compile(r"(?i)^\s*(?:kaydırmayı bırak|geçme)\b"),
     "\"Kaydırmayı bırak\" ile açılıyor. Dikkat istemek, onu hak etmediğini gösterir."),
]
_NEG_TR = re.compile(r"\w+(?:m[ıiuü]yor|mad[ıi]|m[ae]z|m[ae]d[ıi]k)\w*", re.IGNORECASE)
_orig_stakes = check_stakes
def check_stakes(text):
    score, detail = _orig_stakes(text)
    if score < 100 and _NEG_TR.search(text.lower()):
        score = 100.0 if score >= 70 else 70.0
        detail += " (+ Türkçe olumsuzluk eki)"
    return score, detail
_orig_address = check_address
def check_address(text):
    orig = _orig_address(text)
    if orig[0] >= 100:
        return orig
    low = text.lower()
    if re.search(r"(?:^|\W)(?:sen|senin|sana|seni|siz|sizin|size|sizi)(?:\W|$)|\w+(?:s[ıiuü]n|s[ıiuü]n[ıiuü]z)(?:\W|$)", low):
        return 100.0, "izleyiciye konuşuyor (sen/siz)"
    if orig[0] >= 90:
        return orig
    w = [x.lower() for x in words(text)]
    if w and w[0] in IMPERATIVES:
        return 90.0, f"emir kipiyle açılıyor (\"{w[0]}\")"
    if orig[0] < 70 and re.search(r"(?:^|\W)(?:ben|benim|bana|beni|biz|bizim)(?:\W|$)|\w+(?:d[ıiuü]m|t[ıiuü]m|yorum)(?:\W|$)", low):
        return 70.0, "birinci şahıs, izleyici yok"
    return orig
'''
    return rep(h, 'CHECKS = ["LENGTH"', block + '\nCHECKS = ["LENGTH"')

def reel_beats(b):
    b = rep(b, W_OLD, W_NEW)
    b = rep(b, '(?<!^)\\b[A-Z][a-z]{2,}\\b', '(?<!^)\\b[A-ZÇĞİÖŞÜ][a-zçğıöşü]{2,}\\b')
    b = rep(b, 'HOOK_WINDOW = 3.0', MARK + '''
STOPWORDS |= {"ve", "bir", "bu", "şu", "o", "da", "de", "ki", "ile", "için", "ama", "gibi", "çok", "daha", "ben", "sen",
    "biz", "siz", "ne", "mi", "mı", "mu", "mü", "her", "en", "var", "yok", "olan", "diye", "kadar", "sonra", "önce"}
HOOK_WINDOW = 3.0''')
    return rep(b, '    loop = sorted(pretty(w) for w in first & last)\n',
               '    loop = sorted(pretty(w) for w in first & last)\n'
               '    if not loop:\n'
               '        loop = sorted({w for w in first for v in last if len(w) >= 5 and len(v) >= 5 and w[:5] == v[:5]})\n')

# ---------- ig-human: slop.json + humanize.py + detect.py ----------
TR_WORDS = [  # (bulunacak, yerine, aile)  Türkçe yapay zekâ / şablon dili
 ("günümüzün hızla değişen dünyasında", "bugün", "openers"), ("hızla değişen dünyamızda", "bugün", "openers"),
 ("hızla değişen dünyada", "bugün", "openers"), ("günümüz dijital çağında", "bugün", "openers"),
 ("dijital çağda", "bugün", "openers"), ("kabul edelim", "", "openers"), ("işin aslı şu", "", "openers"),
 ("şöyle düşünün", "", "openers"), ("herkesin bildiği gibi", "", "openers"), ("hepimiz bunu yaşadık", "", "openers"),
 ("sizlerle paylaşmaktan heyecan duyuyorum", "", "openers"), ("sizlerle paylaşmaktan mutluluk duyuyorum", "", "openers"),
 ("lafı daha fazla uzatmadan", "", "openers"), ("sözü fazla uzatmadan", "", "openers"), ("lafı uzatmadan", "", "openers"),
 ("kemerlerinizi bağlayın", "", "openers"), ("acı gerçek şu", "", "openers"), ("kaydırmayı bırak", "", "openers"),
 ("bu videoda size göstereceğim", "", "openers"), ("bugünkü videoda", "", "openers"), ("sonuna kadar izleyin", "", "openers"),
 ("sonuna kadar izle", "", "openers"), ("buna inanamayacaksınız", "", "openers"), ("buna inanamayacaksın", "", "openers"),
 ("kimse bundan bahsetmiyor", "az kişi bunu yapıyor", "openers"), ("bu her şeyi değiştirdi", "bu işe yaradı", "openers"),
 ("bu senin işaretin", "", "openers"), ("gelin birlikte bakalım", "", "openers"), ("hadi başlayalım", "", "openers"),
 ("hazırsanız başlayalım", "", "openers"), ("bunu bir düşünün", "", "closers"), ("seçim sizin", "", "closers"),
 ("üzerine düşünmeye değer", "", "closers"), ("gelecek burada", "", "closers"), ("yorumlarda buluşalım", "", "closers"),
 ("bunu tekrar okuyun", "", "closers"), ("sonra için kaydet", "", "closers"), ("kaydetmeyi unutmayın", "", "closers"),
 ("kaydetmeyi unutma", "", "closers"), ("gerisi tarih oldu", "", "closers"), ("gerisi tarih", "", "closers"),
 ("bu konuda bana güvenin", "", "closers"), ("bunu kaçırmayın", "", "closers"),
 ("daha fazlası için takip et", "", "closers"), ("daha fazlası için takipte kalın", "", "closers"),
 ("takip etmeyi unutmayın", "", "closers"), ("beğenmeyi unutmayın", "", "closers"),
 ("ihtiyacı olan birini etiketle", "", "closers"), ("bunu ihtiyacı olan biriyle paylaş", "", "closers"),
 ("yorumlarda bana bildirin", "", "closers"), ("düşüncelerinizi yorumlarda paylaşın", "", "closers"),
 ("bunun yanı sıra", "ayrıca", "connectives"), ("buna ek olarak", "ayrıca", "connectives"),
 ("ek olarak", "ayrıca", "connectives"), ("bununla birlikte", "yine de", "connectives"),
 ("sonuç olarak", "yani", "connectives"), ("özetlemek gerekirse", "kısaca", "connectives"),
 ("nihayetinde", "sonunda", "connectives"), ("söz konusu olduğunda", "konusunda", "connectives"),
 ("geniş bir yelpazede", "birçok", "connectives"), ("geniş bir yelpaze", "birçok çeşit", "connectives"),
 ("belirtmekte fayda var ki", "", "connectives"), ("belirtmek gerekir ki", "", "connectives"),
 ("şunu belirtmek isterim ki", "", "connectives"), ("altını çizmek gerekir ki", "", "connectives"),
 ("bu bağlamda", "burada", "connectives"), ("derinlemesine dalalım", "bakalım", "verbs"),
 ("derinlemesine inceleyelim", "bakalım", "verbs"), ("derinlemesine", "detaylı", "verbs"),
 ("potansiyelinizi ortaya çıkarın", "daha iyi kullanın", "verbs"), ("potansiyelini ortaya çıkar", "daha iyi kullan", "verbs"),
 ("potansiyelini açığa çıkar", "daha iyi kullan", "verbs"), ("bir üst seviyeye taşıyın", "büyütün", "verbs"),
 ("bir üst seviyeye taşı", "büyüt", "verbs"), ("bir üst seviyeye taşıyacak", "büyütecek", "verbs"), ("bir sonraki seviyeye taşı", "büyüt", "verbs"),
 ("en üst düzeye çıkar", "artır", "verbs"), ("optimize edin", "iyileştirin", "verbs"), ("optimize et", "iyileştir", "verbs"),
 ("devrim yaratacak", "değiştirecek", "verbs"), ("devrim yarat", "değiştir", "verbs"),
 ("hayatınızı değiştirecek", "işinize yarayacak", "verbs"), ("deneyiminizi zenginleştirin", "işinizi kolaylaştırın", "verbs"),
 ("devrim niteliğinde", "büyük", "adjectives"), ("çığır açan", "yeni", "adjectives"),
 ("oyunun kurallarını değiştiren", "büyük", "adjectives"), ("kritik öneme sahip", "önemli", "adjectives"),
 ("hayati önem taşıyor", "önemli", "adjectives"), ("hayati önem taşır", "önemli", "adjectives"),
 ("büyük önem taşıyor", "önemli", "adjectives"), ("son derece", "çok", "adjectives"),
 ("inanılmaz derecede", "çok", "adjectives"), ("kapsamlı bir rehber", "rehber", "adjectives"),
 ("nihai rehber", "rehber", "adjectives"), ("eksiksiz rehber", "rehber", "adjectives"), ("benzersiz", "farklı", "adjectives"),
 ("sorunsuz bir deneyim", "rahat bir kullanım", "adjectives"), ("kusursuz bir şekilde", "sorunsuz", "adjectives"),
 ("titizlikle", "dikkatle", "adjectives"), ("özenle seçilmiş", "seçilmiş", "adjectives"),
 ("paha biçilmez", "çok değerli", "adjectives"), ("vazgeçilmez", "gerekli", "adjectives"), ("büyüleyici", "ilginç", "adjectives"),
 ("nefes kesici", "çarpıcı", "adjectives"), ("dönüştürücü", "büyük", "adjectives"), ("yenilikçi", "yeni", "adjectives"),
 ("olmazsa olmaz", "gerekli", "adjectives"), ("zahmetsizce", "kolayca", "adjectives"),
 ("gizli cevher", "iyi bir yer", "nouns"), ("gizli sos", "asıl yöntem", "nouns"), ("sihirli formül", "asıl yöntem", "nouns"),
 ("sinerji", "uyum", "nouns"), ("ekosistem", "sistem", "nouns"), ("başarı yolculuğu", "süreç", "nouns"),
 ("dönüşüm yolculuğu", "süreç", "nouns"), ("algoritmayı alt et", "erişim al", "nouns"), ("algoritmayı yen", "erişim al", "nouns"),
 ("bir gecede viral ol", "erişim al", "nouns"), ("kuzey yıldızı", "hedef", "nouns"),
]
TR_STRUCT = [
 ("tr-not-just", r"(?i)\bsadece [^.!?\n]{2,60} değil,? (?:aynı zamanda|ayrıca|bir de)\b", "\"Sadece X değil, aynı zamanda Y\"",
  "Asıl söylemek istediğin tek şeyi söyle. Hazırlık yarısını sil."),
 ("tr-isnt-about", r"(?i)\bmesele [^.!?\n]{2,60} değil[.!,]\s*mesele\b", "\"Mesele X değil. Mesele Y.\"",
  "Y ile başla. Ters çevirme numarası yapay zekâ izi."),
 ("tr-result", r"(?im)^\s*(?:sonuç|işin güzel tarafı|en güzel kısmı|işin püf noktası|peki sonra)\?\s*$",
  "Tek kelimelik retorik soru satırı", "Cevabı satırın içinde ver, sahne kurma."),
 ("tr-learned", r"(?i)\bişte (?:öğrendiklerim|öğrendiğim \w+)\b", "\"İşte öğrendiklerim\"", "Dersi söyle, duyuruyu atla."),
 ("tr-triad", r"(?i)\b\w+, \w+ ve \w+\.", "Üçlü sıralama (X, Y ve Z.)", "İki ya da dört öğe. Üç, modelin varsayılan ritmi."),
 ("tr-summary", r"(?im)^\s*(?:sonuç olarak|özetle|kısacası|toparlarsak|özetlemek gerekirse)\b", "Kompozisyon kapanışı",
  "Bir gönderinin sonuç paragrafına ihtiyacı yok."),
 ("tr-bait", r"(?im)\b(?:katılıyor musunuz|katılıyor musun|ne düşünüyorsunuz|ne düşünüyorsun|sizce|yanılıyor muyum)\?\s*$",
  "Refleks etkileşim tuzağı", "Sadece senin sorabileceğin, yukarıdaki somut şeyle ilgili bir soru sor."),
 ("tr-stop-scroll", r"(?im)^\s*(?:kaydırmayı bırak|sakın geçme|geçme|dur bir dakika)\b", "\"Kaydırmayı bırak\" açılışı",
  "Durduran şey iddianın kendisi olmalı. Dikkat istemek, onu hak etmediğini gösterir."),
 ("tr-this-video", r"(?i)\b(?:bu videoda|bugünkü videoda|bugün size|size \S+ göstereceğim)\b", "Video girizgâhı (\"bu videoda size...\")",
  "Sil ve doğrudan sonuçla başla. İlk iki saniye her şeyi belirler."),
 ("tr-follow-bait", r"(?i)\b(?:daha fazlası için takip|takip etmeyi unutma|beğenmeyi unutma|arkadaşını etiketle|birini etiketle|kaydetmeyi unutma)",
  "Refleks takip/etiket tuzağı", "Bu gönderinin gerçekten hak ettiği tek eylemi iste."),
 ("tr-gelin", r"(?i)\bgelin (?:birlikte|beraber) (?:bakalım|inceleyelim|keşfedelim)\b", "\"Gelin birlikte bakalım\"",
  "Davetiye çıkarma, doğrudan göster."),
 ("tr-as-ai", r"(?i)\bbir yapay zek[aâ] (?:modeli )?olarak\b", "Modelin kendinden bahsetmesi", "Cümleyi sil."),
]

def human_slop():
    p = root / "ig-human" / "slop.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    if d.get("tr_patch"):
        return
    for f, r, fam in TR_WORDS:
        (d["phrases"] if " " in f else d["words"]).append({"find": f, "replace": r, "family": fam})
    for i, rx, name, fix in TR_STRUCT:
        d["structures"].append({"id": i, "regex": rx, "name": name, "fix": fix})
    d["tr_patch"] = 1
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")

def human_humanize(s):
    block = MARK + IS_TR + r'''
_orig_match_case = _match_case
def _match_case(src, repl):
    out = _orig_match_case(src, repl)
    if repl and re.search(r"[çğışöüÇĞİŞÖÜ]", repl):
        if src.isupper() and len(src) > 1:
            return repl.replace("i", "İ").upper()
        if src[0].isupper() and repl[0] == "i":
            return "İ" + repl[1:]
    return out
_orig_restore = restore_capitals
def restore_capitals(original, text):
    if not is_tr(original):
        return _orig_restore(original, text)
    starts = re.findall(r"(?:^|[.!?]\s+|\n)\s*([A-Za-zÇĞİÖŞÜçğıöşü])", original)
    if not starts or sum(1 for c in starts if c.isupper()) * 2 < len(starts):
        return text
    up = lambda c: "İ" if c == "i" else c.upper()
    return re.sub(r"(?:^|(?<=[.!?] )|(?<=[.!?]\n)|(?<=\n))\s*([a-zçğıöşü])",
                  lambda m: m.group(0)[:-1] + up(m.group(1)), text)
'''
    return rep(s, "\ndef humanize(text, lex):", "\n" + block + "\n\ndef humanize(text, lex):")

def human_detect(s):
    s = rep(s, 'WORD_RE = re.compile(r"[A-Za-z\']+")', 'WORD_RE = re.compile(r"[A-Za-z' + TRL + '\']+")')
    s = rep(s, 'PROPER = re.compile(r"(?<![.!?]\\s)(?<!^)\\b[A-Z][a-z]{2,}\\b", re.MULTILINE)',
            'PROPER = re.compile(r"(?<![.!?]\\s)(?<!^)\\b[A-ZÇĞİÖŞÜ][a-zçğıöşü]{2,}\\b", re.MULTILINE)')
    s = rep(s, 'NUMBERS = re.compile(r"\\b\\d[\\d,.]*%?\\b|\\$\\d")', 'NUMBERS = re.compile(r"\\b\\d[\\d,.]*%?\\b|\\$\\d|₺\\s?\\d|%\\d")')
    block = MARK + IS_TR + r'''
# Türkçede kısaltma (don't, it's) yok ve özne düşer: sesi günlük dil işaretleri ve şahıs ekleriyle ölç.
class _TrLower:  # Türkçe küçük harf: I->ı, İ->i (re.IGNORECASE ı ile i'yi aynı sayar, "yanı" "yani" olur)
    def __init__(self, rx): self.rx = re.compile(rx)
    def findall(self, t): return self.rx.findall(t.replace("I", "ı").replace("İ", "i").lower())
TR_CASUAL = _TrLower(r"\b(?:ya|yani|bi|abi|abla|valla|vallahi|şey|hani|mesela|bence|resmen|baya|bayağı|falan|"
    r"filan|harbiden|cidden|aynen|hadi|off|of|yaa|be|m[ıiuü](?:s[ıiuü]n|y[ıi]m|s[ıiuü]n[ıiuü]z|y[ıi]z)?)\b")
TR_PERSON = _TrLower(r"\b(?:ben|beni|bana|benim|bende|benden|biz|bizi|bize|bizim|sen|seni|sana|senin|siz|sizi|size|sizin)\b|"
    r"\b\w+(?:d[ıiuü]m|t[ıiuü]m|d[ıiuü]k|t[ıiuü]k|yorum|yoruz|yorsun|yorsunuz|s[ıiuü]n[ıiuü]z|[ae]c[ae]ğ[ıi]m|m[ıiuü]ş[ıiuü]m)\b")
_orig_voice = check_voice
def check_voice(text, lex):
    if not is_tr(text):
        return _orig_voice(text, lex)
    g = globals(); saved = (g["CONTRACTIONS"], g["PRONOUNS"])
    g["CONTRACTIONS"], g["PRONOUNS"] = TR_CASUAL, TR_PERSON
    try:
        score, detail = _orig_voice(text, lex)
    finally:
        g["CONTRACTIONS"], g["PRONOUNS"] = saved
    detail = detail.replace("contractions", "günlük dil işareti").replace("personal pronouns", "şahıs eki/zamiri")
    return score, detail + " (Türkçe mod)"
'''
    return rep(s, 'CHECKS = ["BURSTINESS"', block + '\nCHECKS = ["BURSTINESS"')

# ---------- ig-caption: caption.py ----------
def caption(s):
    s = rep(s, 'HASHTAG_RE = re.compile(r"(?:^|\\s)(#[A-Za-z0-9_]+)")', 'HASHTAG_RE = re.compile(r"(?:^|\\s)(#[A-Za-z' + TRL + '0-9_]+)")')
    s = rep(s, 'CONCRETE_RE = re.compile(r"\\$\\s?\\d|\\b\\d[\\d,.]*\\b|(?<!^)\\b[A-Z][a-z]{2,}\\b", re.MULTILINE)',
            'CONCRETE_RE = re.compile(r"\\$\\s?\\d|₺\\s?\\d|%\\d|\\b\\d[\\d,.]*\\b|(?<!^)\\b[A-ZÇĞİÖŞÜ][a-zçğıöşü]{2,}\\b", re.MULTILINE)')
    block = MARK + r'''
ASKS += [
    (re.compile(r"(?i)\byorum(?:lara|a)\s+[\"“']?\w{2,}[\"”']?\s+(?:yaz|bırak)\b"), "yorumlara anahtar kelime"),
    (re.compile(r"(?i)\b(?:dm|mesaj)\s*(?:'?den\s+)?(?:at|yaz|gönder)\b"), "DM at"),
    (re.compile(r"(?i)\bkaydet\b|\bkaydetmeyi unutma"), "kaydet"),
    (re.compile(r"(?i)\bpaylaş\b|\b\w+(?:na|ne|a|e) gönder\b"), "paylaş/gönder"),
    (re.compile(r"(?i)\btakip et\b"), "takip et"),
    (re.compile(r"(?i)\b(?:link|bağlantı)\w*\s+(?:bio'?(?:da|mda)|profil(?:de|imde)|biyografi(?:de|mde))"), "link bio'da"),
    (re.compile(r"(?i)\b(?:sağa |sola )?kaydır\b"), "kaydır"),
    (re.compile(r"(?i)\bsence\b|\bsizce\b|\bhangisi\b|\byorumlarda (?:söyle|yaz)"), "soruya cevap"),
]
FILLER_TAGS |= {"#keşfet", "#kesfet", "#keşfetteyiz", "#kesfetteyiz", "#keşfetbeniöneçıkar", "#kesfetbeniönecikar",
    "#kesfetbenionecikar", "#keşfetedüş", "#takip", "#takipet", "#takipçi", "#takipci", "#beğen", "#begen", "#beğeni",
    "#begeni", "#reelsturkiye", "#reelstürkiye", "#viraltürkiye", "#instagramturkiye", "#türkiye", "#turkiye"}
def _norm(s):
    return s.replace("İ", "i").replace("I", "i").replace("ı", "i").lower()
'''
    s = rep(s, "\ndef visible_window(", "\n" + block + "\n\ndef visible_window(")
    s = rep(s, "        low = stripped.lower()\n", "        low = _norm(stripped)\n")
    s = rep(s, "        found = [k for k in keywords if k.lower() in low]\n", "        found = [k for k in keywords if _norm(k) in low]\n")
    s = rep(s, "        missing = [k for k in keywords if k.lower() not in low]\n", "        missing = [k for k in keywords if _norm(k) not in low]\n")
    return rep(s, "        in_window = [k for k in found if k.lower() in window.lower()]\n",
               "        in_window = [k for k in found if _norm(k) in _norm(window)]\n")

# ---------- ig-viral: swipe.py ----------
TR_MATCH = {
 1: r"\d[\d.,]*\s*(?:tl\b|lira\b|₺|dolar\b|euro\b)[^.!?]{0,30}\b(?:kaybettim|ödedim|harcadım|yaktım|gitti)|\d[^!?]{0,40}\b(?:mal oldu|patladı)\b|\b(?:kaybettim|ödedim|harcadım)\b[^.!?]{0,25}\d",
 2: r"^\s*(?:sakın|asla|bırak|durdur|yapma|etme)\b|\b\w+(?:mayı|meyi) bırak\b|\b(?:bunu|şunu) (?:yapma|kullanma|alma|söyleme)\b|\b\w{2,}(?:mayın|meyin)\b",
 3: r"\b(?:kimse|hiç kimse)\b[^.!?]{0,60}\b(?:söylemiyor|söylemez|anlatmıyor|anlatmaz|bahsetmiyor|bahsetmez|öğretmiyor|söylemedi|anlatmadı)",
 4: r"\b(?:yerine|yerini aldı)\b[^.!?]*\d[\d.,]*\s*(?:tl\b|lira\b|₺|dolar\b)|\b\w+ (?:tutmak|ödemek|almak) yerine\b",
 5: r"\beskiden\b[^.!?]{0,40}\b(?:sürüyordu|alıyordu)|\bartık (?:sadece )?\d+\s*(?:saniye|dakika|dk|saat)|\b\d+\s*(?:saat|gün)\w*\b[^.!?]{0,30}\b\d+\s*(?:dakika|dk|saniye)",
 6: r"\b\d+\s+(?:gün|hafta|ay|yıl)\s+(?:boyunca|böyle)\b|\b(?:işte|bunlar)\s+(?:gerçek\s+)?(?:rakamlar|sayılar)\w*",
 7: r"\b(?:en büyük|en yaygın|yaygın|büyük) hata\w*|\byanlış (?:yapıyorsun|yapıyorsunuz|yapıyorlar|kullanıyorsun|biliyorsun|biliniyor)\b|\bherkes\b[^.!?]{0,30}\byanlış\b",
 8: r"\b\d+\s*\+?\s*yıl\w*\b[^.!?]{0,40}\b(?:çalıştım|çalışıyorum|yaptım|yapıyorum|sattım|satıyorum|yönettim)\b|\b(?:size|müşteriye) (?:hiç )?(?:söylemediğimiz|göstermediğimiz)\b",
 9: r"^\s*(?:çal|kopyala)\b|\b\w+ (?:çal|kopyala)\s*[.!]?\s*$|\b(?:bunu|şunu|şablonumu|şablonu) (?:çal|kopyala)\b|^\s*(?:işte|bu) (?:birebir|tam olarak) (?:kullandığım|yaptığım)\b",
 10: r"^\s*eğer\b|^\s*(?:\S+\s+){0,5}\S*(?:san|sen|sanız|seniz)\b",
 11: r"\b(?:üç|dört|beş|altı|yedi|sekiz|dokuz|on)\s+(?:\w+\s+)?(?:yol|hata|şey|ipucu|araç|kural|neden|adım|uygulama|kitap|yer)\w*",
 12: r"^\s*[\"“'][^\"”']{5,120}[\"”'][,.]?\s*(?:tamam|peki|haklısın|doğru|olur|işte)",
 13: r"\b(?:önce|öncesi)\b[^.!?]*\b(?:sonra|sonrası)\b|\beskiden böyleydi\b",
 14: r"^\s*(?:tüm|bütün|her)\s+\w+[^.!?]{0,20}[,:]|^\s*\w+(?:cı|ci|cu|cü|çı|çi|çu|çü)(?:lar|ler)\b\s*[,:!]|^\s*(?:dikkat|dinle)\b",
 15: r"\bilk\s+\d+\s+(?:reel|video|gönderi|post|müşteri|ay)\w*",
 16: r"^\s*[\"“']?[^?]{0,110}\b(?:nasıl|neden|niye|ne|hangi|kim|nerede|ne zaman|kaç)\b[^?]{0,110}\?|^[^?]{3,110}\b(?:mı|mi|mu|mü)(?:s[ıiuü]n|y[ıi]m|s[ıiuü]n[ıiuü]z|y[ıi]z)?\?",
 17: r"\b(?:karşılaştır\w*)\b|\b\w+ mı,? \w+ mı\b|\b\w+ mi,? \w+ mi\b|\barasındaki fark\w*",
 18: r"^\s*(?:izle|şuna bak|bak şimdi|bakın|göstereyim|sana göstereyim)\b",
 19: r"\b(?:değişmeden|bitmeden|kapanmadan|kalkmadan)\b|\b20\d\d(?:'?[dt][ae]n)? (?:itibaren|önce)\b",
 20: r"\bihtiyacın yok\b|\bihtiyacınız yok\b|\bçalışmayı bırak\b|\bdert etmeyi bırak\b",
 21: r"^\s*(?:ve (?:o an|tam o sırada|sonra)|sonra (?:bana )?(?:dedi ki|sordu))\b|^\s*(?:ıı+|ee+)\b",
 22: r"^\s*[\w' ]{2,34}\b(?:kazanır|kaybeder|ölüdür|öldü|yanlış|abartılıyor|abartılı|hafife alınıyor|daha iyi)\b",
 23: r"(?:^|\s)%\s?\d",
 24: r"^\s*(?:işte\s+)?(?:bu|bunlar)\s+(?:benim\s+)?(?:yeni|en yeni)\b|^\s*bu (?:minik|küçük|ufak)\b",
 25: r"\b(?:bir|tanıdığım bir|bu) (?:arkadaşım|müşterim|öğrencim|girişimci)\b",
 26: r"^\s*(?:en (?:hızlı|kolay|iyi|kötü|büyük|önemli|ucuz|basit)|tek)\s+\w+|\b(?:en (?:hızlı|kolay|iyi|ucuz)|tek) yol\w*",
}

def swipe(s):
    s = rep(s, W_OLD, W_NEW)
    block = MARK + IS_TR + "\nTR_MATCH = " + json.dumps(TR_MATCH, ensure_ascii=False) + r'''
TR_MATCH = {int(k): re.compile(v, re.IGNORECASE) for k, v in TR_MATCH.items()}
_orig_classify = classify
def classify(hook, formulas):
    if formulas and is_tr(hook):
        for fid, name, pattern in formulas:
            if pattern.search(hook) or (fid in TR_MATCH and TR_MATCH[fid].search(hook)):
                return fid, name
        return None, "unclassified"
    return _orig_classify(hook, formulas)
'''
    return rep(s, "\ndef read_rows(", "\n" + block + "\n\ndef read_rows(")

patch("ig-reel/hookscore.py", reel_hook)
patch("ig-reel/beats.py", reel_beats)
human_slop()
patch("ig-human/humanize.py", human_humanize)
patch("ig-human/detect.py", human_detect)
patch("ig-caption/caption.py", caption)
patch("ig-viral/swipe.py", swipe)
print("instagram tools ready (TR patch applied)")
PY
fi
S="$IG/skills"; REEL="$S/ig-reel"; HUMAN="$S/ig-human"; CAPTION="$S/ig-caption"; VIRAL="$S/ig-viral"
