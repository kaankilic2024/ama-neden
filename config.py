# -*- coding: utf-8 -*-
"""
Merkezi ayar dosyasi. Degistirmek istedigin her sey burada.
"""
import os
import sys
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# ---------------------------------------------------------------- KLASORLER
KOK = Path(__file__).parent
OUTPUT_DIR = KOK / "output"
DATA_DIR = KOK / "data"
ASSETS_DIR = KOK / "assets"
MUSIC_DIR = ASSETS_DIR / "music"
SFX_DIR = ASSETS_DIR / "sfx"

for _d in (OUTPUT_DIR, DATA_DIR, ASSETS_DIR, MUSIC_DIR, SFX_DIR):
    _d.mkdir(parents=True, exist_ok=True)

FIKIR_GECMISI = DATA_DIR / "fikir_gecmisi.json"

# ---------------------------------------------------------------- API
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")

# Secili modelin ucretsiz kotasi kapanirsa sirayla bunlar denenir.
# (Google zaman zaman eski modellerin ucretsiz katmanini kaldiriyor.)
GEMINI_YEDEK_MODELLER = [
    "gemini-3.6-flash",
    "gemini-flash-latest",
    "gemini-3.5-flash",
    "gemini-2.5-flash-lite",
]

# Yeni modeller cevap yazmadan once "dusunuyor"; bu da token sinirindan
# dusuyor. Butceyi sinirlamak cevaba yer birakir ve maliyeti azaltir.
# None yaparsan sinir konmaz (modelin varsayilani kullanilir).
GEMINI_DUSUNME_BUTCESI = 512
GEMINI_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    "{model}:generateContent"
)
GEMINI_MODEL_LISTESI_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models"
)

# ---------------------------------------------------------------- KANAL KIMLIGI
KANAL_ADI = "Ama Neden?"
KANAL_TANIMI = (
    "Yetiskinler icin merak kanali. Her video tek bir soruya cevap verir: "
    "neden boyle? Konular farkli alanlardan gelir (uzay, doga, cografya, "
    "teknoloji, is dunyasi) ama hepsi ayni seyi yapar: gunluk hayatta fark "
    "edilmeyen bir seyi alip 'aslinda neden oyle' diye acikla. "
    "Ton merakli ve anlasilir; ders verir gibi degil, ilginc bir sey kesfetmis "
    "bir arkadas gibi. Her video izleyiciye 'hic dusunmemistim' dedirtmeyi "
    "hedefler."
)

# TEMA ROTASYONU
# Her gun farkli bir alandan konu secilir; boylece cesitlilik olur ama
# hepsi ayni "neden" sorusuna cevap verdigi icin kitle tutarli kalir.
# Haftanin gunune gore secilir (0=Pazartesi).
TEMALAR = {
    0: ("uzay", "uzay, gezegenler, yildizlar, evren"),
    1: ("doga", "hayvanlar, bitkiler, doga olaylari"),
    2: ("cografya", "ulkeler, sehirler, iklim, yeryuzu sekilleri"),
    3: ("teknoloji", "gunluk nesneler, makineler, nasil calisir"),
    4: ("cokus", "batan sirketler, biten donemler, kaybolan seyler"),
    5: ("insan", "vucut, beyin, davranis, aliskanliklar"),
    6: ("karisik", "tum alanlardan serbest secim"),
}

# Gorsellerin ortak stili (Ingilizce)
GORSEL_STIL = (
    "high quality digital illustration, clean modern style, "
    "cinematic composition, dramatic lighting, rich colors, "
    "clear focal subject, depth of field, "
    "no text, no letters, no watermark"
)

# ---------------------------------------------------------------- VIDEO TIPLERI
VIDEO_TIPLERI = {
    "shorts": {
        "ad": "Shorts (dikey)",
        "genislik": 1080,
        "yukseklik": 1920,
        "en_boy": "9:16",
        "hedef_saniye": 45,
        "kompozisyon": "vertical 9:16 framing, subject fills most of the frame, "
                       "no large empty space at the bottom",
        "sahne_sayisi": (5, 7),
        "sahne_kelime": (10, 15),   # olculen hiza gore kalibre edildi
        "konu_tipleri": [
            "neden boyle sorusu",
            "fark edilmeyen bir detayin sebebi",
            "yaygin bir yanlis bilginin duzeltilmesi",
            "gunluk bir nesnenin arkasindaki sebep",
            "sasirtici bir 'aslinda' bilgisi",
        ],
        # NOT: "sayma oyunu" bilerek cikarildi. Gorsel ureticiler nesne sayisini
        # dogru cizemiyor (5 meyve isteyip 12 meyve cizebiliyor) ve bu cocuga
        # yanlis bilgi verir. Adim 3-5 bittikten sonra, gorselleri kodla yan yana
        # dizen bir yontemle geri eklenecek.
    },
    "uzun": {
        "ad": "Uzun video (yatay)",
        "genislik": 1920,
        "yukseklik": 1080,
        "en_boy": "16:9",
        "hedef_saniye": 240,
        "kompozisyon": "horizontal 16:9 cinematic framing, balanced composition",
        "sahne_sayisi": (20, 26),
        "sahne_kelime": (14, 20),   # olculen hiza gore kalibre edildi
        "konu_tipleri": [
            "bir seyin neden oyle oldugunun detayli aciklamasi",
            "bir sistemin nasil calistigi",
            "bir seyin neden bittigi veya coktugu",
            "yaygin bir inanisin arkasindaki gercek",
            "bir olgunun zincirleme sebepleri",
            "iki sey arasindaki beklenmedik baglanti",
        ],
    },
}

# ---------------------------------------------------------------- SERI / YEREL
# Her calistirmanin 1. videosu bu serinin bir bolumu olur (yerel konu).
# Baslik sonuna " | Bizde Neden? #12" gibi bolum numarasi eklenir.
SERI_ADI = "Bizde Neden?"
SERI_ETIKETI = "#BizdeNeden"
YEREL_GOREV = (
    "Konu Turkiye'de gunluk hayatta karsilasilan bir seyin sebebi olsun: "
    "Turk aliskanliklari, yemek ve icecek kulturu, sehirler, cografya, "
    "gelenekler. Ornekler: 'Cay neden ince belli bardakta icilir?', "
    "'Evlere neden terlikle girilir?', 'Istanbul'da neden bu kadar kedi var?'. "
    "Bugunun alani bu video icin zorunlu degil. Dogruluk kurallari aynen gecerli; "
    "siyasi, dini veya etnik tartisma konularina girme."
)

# Gunluk uretim plani: kac tane hangi tipte
GUNLUK_PLAN = {"shorts": 3, "uzun": 0}

# ---------------------------------------------------------------- DOGRULUK
# Senaryoda "dunyanin ilk", "tam 3.472 kisi", "12 Mart 1453" gibi kanitlanmasi
# zor iddialar kalirsa otomatik olarak yumusatilir. Boylece her videoyu elle
# kontrol etme ihtiyaci azalir.
IDDIA_YUMUSAT = True

# ---------------------------------------------------------------- GORSEL
# Agustos 2026: Pollinations ve Gemini ucretsiz AI gorsel uretimini kapatti.
# Bu yuzden stok fotograf kaynagina gecildi.
#   "pexels" -> gercek fotograf (ucretsiz, sinirsiz)
#   "ai"     -> Pollinations (kredi gerekiyor, POLLINATIONS_TOKEN ile)
GORSEL_KAYNAGI = os.getenv("GORSEL_KAYNAGI", "pexels")

# https://www.pexels.com/api/ adresinden ucretsiz alinir
PEXELS_ANAHTARI = os.getenv("PEXELS_ANAHTARI", "")
PEXELS_SONUC_SAYISI = 15      # kac sonuc arasindan secilsin

# ---------------------------------------------------------------- GORSEL URETIMI
# Pollinations.ai - API anahtari gerektirmez, ucretsizdir.
POLLINATIONS_URL = "https://image.pollinations.ai/prompt"
GORSEL_MODEL = os.getenv("GORSEL_MODEL", "flux")

# Pollinations Agustos 2026'da kredi sistemine gecti. Ucretsiz kullanim icin
# https://auth.pollinations.ai adresinden token almak gerekiyor.
POLLINATIONS_TOKEN = os.getenv("POLLINATIONS_TOKEN", "")

# Alternatif gorsel kaynaklari (hangisinin calistigini gormek icin:
# python kaynak_tara.py)
HF_TOKEN = os.getenv("HF_TOKEN", "")                    # Hugging Face - AI gorsel
PIXABAY_ANAHTARI = os.getenv("PIXABAY_ANAHTARI", "")    # stok fotograf
GORSEL_DENEME = 5           # basarisiz gorsel kac kez tekrar denensin
GORSEL_BEKLEME = 3          # gorseller arasi bekleme (saniye)
GORSEL_ZAMAN_ASIMI = 110    # tek gorsel icin en fazla bekleme (saniye)
                            # (sunucu takilirsa erken vazgecip tekrar dene)

# Seed, goruntunun kompozisyonunu belirler.
#   "sahne_basi" -> her sahnede farkli seed. Kadraj ve aci degisir, video
#                   canli olur. Karakter tutarliligi prompta birakilir.
#   "sabit"      -> tum sahnelerde ayni seed. Karakter daha tutarli olur ama
#                   butun kareler ayni kompozisyonda cikar (video donuk gorunur).
SEED_MODU = os.getenv("SEED_MODU", "sahne_basi")

# ---------------------------------------------------------------- SESLENDIRME
# Iki secenek var:
#   "gemini"  -> Gemini TTS. Daha fazla ses karakteri, daha dogal tonlama.
#                Kelime zamanlari tahmin edilir (karaoke altyazi biraz daha az hassas).
#   "edge"    -> edge-tts (Emel / Ahmet). Kelime zamanlarini tam verir.
# Gemini basarisiz olursa otomatik olarak edge-tts'e dusulur.
SES_MOTORU = os.getenv("SES_MOTORU", "gemini")

GEMINI_SES_MODELI = os.getenv("GEMINI_SES_MODELI", "gemini-2.5-flash-preview-tts")
GEMINI_SES_YEDEK_MODELLER = ["gemini-3.1-flash-tts-preview"]

GEMINI_SESI = os.getenv("GEMINI_SESI", "Kore")

# Gemini'nin dakikalik istek limitine takilmamak icin sahneler arasi bekleme.
# Uzun videolarda (20+ sahne) bu olmadan limit doluyor.
SES_ARASI_BEKLEME = float(os.getenv("SES_ARASI_BEKLEME", "4"))

GEMINI_SES_SECENEKLERI = [
    ("Aoede", "havadar, yumusak"),
    ("Charon", "derin, bilgilendirici"),
    ("Kore", "kararli, net"),
    ("Puck", "neseli, canli"),
    ("Leda", "genc, parlak"),
    ("Fenrir", "heyecanli"),
]

# Gemini'ye metinden once verilen yonerge: nasil okumasi gerektigini soyler.
GEMINI_SES_YONERGE = (
    "Asagidaki metni Turkce olarak, merakli ve samimi bir tonla oku. "
    "Ilginc bir sey kesfetmis de anlatiyormus gibi. Ders verir gibi degil, "
    "sohbet eder gibi. Sorulari gercekten merak ediyormus gibi vurgula. "
    "Sadece metni oku, baska hicbir sey soyleme:"
)


# edge-tts (Microsoft nöral sesler) - ucretsiz, anahtar gerektirmez.
# Turkce'de iki nöral ses var: Emel (kadin), Ahmet (erkek).
# Hiz ve perde ayariyla bunlardan farkli karakterler cikarabiliyoruz.
#
# Hepsini dinlemek icin:  python main.py --ton-dene
SES_TONLARI = {
    "belgesel": {
        "ses": "tr-TR-AhmetNeural", "hiz": "-3%", "perde": "-2Hz",
        "aciklama": "Sakin, guven veren anlatici - belgesel hissi (onerilen)",
    },
    "belgesel_kadin": {
        "ses": "tr-TR-EmelNeural", "hiz": "-3%", "perde": "-2Hz",
        "aciklama": "Sakin kadin anlatici",
    },
    "sohbet": {
        "ses": "tr-TR-AhmetNeural", "hiz": "+5%", "perde": "+0Hz",
        "aciklama": "Samimi, arkadas anlatimi",
    },
    "sohbet_kadin": {
        "ses": "tr-TR-EmelNeural", "hiz": "+5%", "perde": "+3Hz",
        "aciklama": "Samimi kadin anlatimi",
    },
    "hizli": {
        "ses": "tr-TR-AhmetNeural", "hiz": "+14%", "perde": "+5Hz",
        "aciklama": "Hizli tempo - Shorts icin dikkat cekici",
    },
    "hizli_kadin": {
        "ses": "tr-TR-EmelNeural", "hiz": "+14%", "perde": "+8Hz",
        "aciklama": "Hizli tempo, kadin ses",
    },
}

SES_TONU = os.getenv("SES_TONU", "sohbet")

_ton = SES_TONLARI.get(SES_TONU, SES_TONLARI["belgesel"])
SES_ADI = os.getenv("SES_ADI", _ton["ses"])
SES_HIZI = os.getenv("SES_HIZI", _ton["hiz"])
SES_PERDESI = os.getenv("SES_PERDESI", _ton["perde"])


def _hiz_carpani(hiz: str) -> float:
    """'+10%' -> 1.10. Konusma hizi tahminini duzeltmek icin."""
    try:
        return 1 + int(hiz.replace("%", "")) / 100
    except Exception:
        return 1.0


# Olculen temel konusma hizi (-5% ayarinda 1.65 kelime/sn idi).
# Secilen tona gore otomatik olceklenir.
KELIME_HIZI = round(1.65 / _hiz_carpani("-5%") * _hiz_carpani(SES_HIZI), 2)

# edge-tts dosyalarin basina/sonuna ~1 sn sessizlik ekliyor. Bu, sahne
# aralarinin gereginden uzun olmasina yol aciyor; kirpip kendi bosluğumuzu
# (SAHNE_ARASI_BOSLUK) koyuyoruz.
SESSIZLIK_KIRP = True
SESSIZLIK_ESIGI = "-50dB"

# edge-tts cumle aralarinda ~1.1 sn susuyor. Cocuk videosunda bu cok uzun;
# duraklamalari bu degere indiriyoruz. Cok kucultursen konusma bogucu olur.
CUMLE_ARASI_DURAKLAMA = 0.45   # saniye

# ---------------------------------------------------------------- MONTAJ
FPS = 30
X264_KALITE = 23            # kucuk sayi = daha kaliteli, daha buyuk dosya (18-28)
X264_HIZI = "veryfast"      # ultrafast / veryfast / fast / medium / slow
ZOOM_MIKTARI = 0.12         # Ken Burns yakinlasma orani (%12)
ZOOM_ON_OLCEK = 1.3         # titremeyi azaltmak icin gorseli buyutme carpani
# IKI KARELI HAREKET
# Her sahne icin ayni seed ile iki gorsel uretilir (ayni yer, farkli poz) ve
# aralarinda gecis yapilir; karakter hareket ediyormus gibi gorunur.
# Kapatirsan gorsel uretimi iki kat hizlanir ama video daha donuk olur.
# Stok fotograf modunda ikinci poz anlamsiz (ayni sahnenin farkli pozu
# arsivde bulunmaz). AI moduna donulurse tekrar acilabilir.
IKI_KARE = os.getenv("IKI_KARE", "0") == "1"
POZ_GECIS_SURESI = 0.9      # pozlar arasi gecis suresi (saniye)
POZ_GECIS_KONUMU = 0.45     # gecis sahnenin neresinde basliyor (0-1)

# KARAOKE ALTYAZI
# Kelimeler konusmayla senkron ekranda belirir. 5-8 yas icin okuma destegi,
# ayrica sesi kapali izleyenleri tutar.
ALTYAZI_GOM = True
# Yazi tipi isletim sistemine gore secilir; GitHub Actions (Linux) uzerinde
# Verdana bulunmadigi icin orada DejaVu Sans kullanilir.
_varsayilan_yazi = "Verdana" if sys.platform == "win32" else "DejaVu Sans"
ALTYAZI_YAZI_TIPI = os.getenv("ALTYAZI_YAZI_TIPI", _varsayilan_yazi)
ALTYAZI_BOYUT_ORANI = 0.042         # yetiskin icerigi icin daha kucuk
ALTYAZI_KONUM = 0.86                # 0=ust, 1=alt
ALTYAZI_RENK = "&H00FFFFFF"         # beyaz (ASS formati: &HAABBGGRR)
ALTYAZI_KENAR_RENGI = "&H00202020"  # koyu gri kenarlik
ALTYAZI_KELIME_SAYISI = 5           # bir parcada en fazla kac kelime
ALTYAZI_ASGARI_SURE = 0.45          # bir parca en az kac saniye ekranda kalsin

SAHNE_ARASI_BOSLUK = 0.4    # her sahnenin sonuna eklenen sessizlik (saniye)
SON_SAHNE_BOSLUK = 0.15     # son sahnede daha kisa (Shorts basa donuyor)
GECICI_DOSYALARI_SIL = True

# Arka plan muzigi: assets/music klasorune telifsiz mp3 koyarsan otomatik kullanilir
MUZIK_KULLAN = True
MUZIK_SESI = 0.13           # 0.05-0.20 arasi; konusmayi bastirmamali

# YouTube sesi -14 LUFS'a normalize eder. Kendi videomuz bunun altinda kalirsa
# diger videolardan kisik duyulur.
# Sahne gecislerinde calan yumusak "ciiink" sesi. Dosya indirmene gerek yok,
# kod kendisi uretiyor. Video daha canli hissettirir.
SFX_KULLAN = True
SFX_SESI = 0.18            # 0.10-0.60 arasi; belgesel tonda hafif olmali
SFX_TEPE_GENLIK = 0.5      # uretilen efektin genligi (0-1)

# Efekt secenekleri: chime, pop, whoosh, arp, sparkle, marimba
# Hepsini dinlemek icin:  python main.py --efektler
# Kendi sesini kullanmak istersen assets/sfx/gecis.wav olarak kaydet;
# dosya varsa kod uretmez, seninkini kullanir.
SFX_TIPI = os.getenv("SFX_TIPI", "pop")

SES_NORMALIZE = True
HEDEF_SES_SEVIYESI = -15    # LUFS

# ---------------------------------------------------------------- YOUTUBE
# OAuth dosyalari (bkz. YUKLEME_KURULUM.md)
CLIENT_SECRET = DATA_DIR / "client_secret.json"   # Google Cloud'dan indirilen
TOKEN_DOSYASI = DATA_DIR / "youtube_token.json"   # otomatik olusur, PAYLASMA

YOUTUBE_KATEGORI_ID = "27"          # 27 = Education (tarih icin uygun)
# "public" = herkese acik, "unlisted" = link ile, "private" = sadece sen
# Ilk haftalarda "private" birakip her videoyu izlemek daha guvenli olur.
YOUTUBE_GIZLILIK = os.getenv("YOUTUBE_GIZLILIK", "public")
COCUKLAR_ICIN = False                # yetiskin icerigi
YOUTUBE_DIL = "tr"
ALTYAZI_YUKLE = True

# Her videonun aciklamasinin sonuna eklenir (kanal tanitimi, uyari vb.)
ACIKLAMA_SONU = ""

# ---------------------------------------------------------------- INSTAGRAM (Buffer)
# Test 22.12.2026 basarili. False yapilirsa gunluk akis Instagram'a dokunmaz.
INSTAGRAM_ACIK = True
BUFFER_API_KEY = os.getenv("BUFFER_API_KEY", "").strip()
INSTAGRAM_HESABI = "ama.neden00"     # Buffer'da birden fazla Instagram olabilir; bot sadece buna yukler
INSTAGRAM_SAAT_ARALIGI = 3           # ilk video hemen, digerleri 3'er saat arayla
INSTAGRAM_YZ_ETIKETI = True          # ses ve metin yapay zeka: Instagram'da belirtilir

# ---------------------------------------------------------------- GENEL
# Sahne basina kelime hedefleri, secilen ses tonunun hizina gore hesaplanir.
# Ton degistiginde bu degerler kendiliginden guncellenir.
for _tip in VIDEO_TIPLERI.values():
    _s_min, _s_max = _tip["sahne_sayisi"]
    _ortalama_sahne = (_s_min + _s_max) / 2
    _kelime_ort = _tip["hedef_saniye"] * KELIME_HIZI / _ortalama_sahne
    _tip["sahne_kelime"] = (round(_kelime_ort * 0.8), round(_kelime_ort * 1.2))

MOCK = os.getenv("MOCK", "0") == "1"   # API'siz test modu
LOG_SEVIYESI = os.getenv("LOG_SEVIYESI", "INFO")
