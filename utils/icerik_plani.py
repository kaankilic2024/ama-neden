# -*- coding: utf-8 -*-
"""
ICERIK PLANI
Fikir asamasina kanali buyutmek icin ek yonlendirme saglar:

1) Performans: YouTube'daki gercek izlenme verilerinden en iyi ve en kotu
   giden videolari bulur; yapay zeka bunlardan ders cikarir.
2) Gunluk gorev: Her calistirmada videolara sirayla farkli gorev verilir:
     1. video -> yerel konu + seri bolumu (config.SERI_ADI)
     2. video -> takvime / mevsime uygun konu
     3+ video -> serbest
3) Takvim: Bugunun tarihi, mevsim ve yaklasan ozel gunler.

ONEMLI: Bu moduldeki hicbir sey video uretimini durdurmaz. Bir sorun olursa
(izin yok, internet yok, API hatasi) bos metin doner ve uretim eskisi gibi
devam eder.
"""
import random
from datetime import date, datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

import config
from utils import logger

TR_SAATI = timezone(timedelta(hours=3))

AYLAR = ["", "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz",
         "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]

# ------------------------------------------------------------------ takvim
MEVSIM = {
    1: "kış ortası, kar ve soğuk, yeni yılın başı",
    2: "kışın son haftaları, soğuk günler",
    3: "baharın gelişi, havaların ısınması",
    4: "bahar, çiçeklenme, yağmurlar",
    5: "bahar sonu, piknik ve açık hava",
    6: "yazın başı, okulların kapanması, tatil hazırlığı",
    7: "yaz sıcakları, tatil ve deniz",
    8: "yazın en sıcak günleri, tatil sonu",
    9: "sonbaharın başı, okulların açılması",
    10: "sonbahar, yaprak dökümü, yağmurlar",
    11: "sonbahar sonu, soğukların başlaması",
    12: "kışın başı, uzun geceler, yılbaşı hazırlıkları",
}

# (ay, gun, ad) -- sabit tarihli ozel gunler
SABIT_GUNLER = [
    (1, 1, "Yılbaşı"),
    (2, 14, "Sevgililer Günü"),
    (3, 8, "Dünya Kadınlar Günü"),
    (3, 21, "İlkbaharın başlangıcı"),
    (4, 23, "23 Nisan Ulusal Egemenlik ve Çocuk Bayramı"),
    (5, 19, "19 Mayıs Atatürk'ü Anma, Gençlik ve Spor Bayramı"),
    (6, 21, "Yılın en uzun günü, yazın başlangıcı"),
    (8, 30, "30 Ağustos Zafer Bayramı"),
    (10, 29, "29 Ekim Cumhuriyet Bayramı"),
    (10, 31, "Cadılar Bayramı"),
    (11, 24, "Öğretmenler Günü"),
    (12, 21, "Yılın en uzun gecesi, kışın başlangıcı"),
    (12, 31, "Yılbaşı gecesi"),
]


def _nci_pazar(yil: int, ay: int, n: int) -> date:
    """Ayin n'inci pazar gunu (Anneler / Babalar Gunu icin)."""
    gun = date(yil, ay, 1)
    gun += timedelta(days=(6 - gun.weekday()) % 7)
    return gun + timedelta(weeks=n - 1)


def _ozel_gunler(yil: int) -> List[tuple]:
    gunler = [(date(yil, a, g), ad) for a, g, ad in SABIT_GUNLER]
    gunler.append((_nci_pazar(yil, 5, 2), "Anneler Günü"))
    gunler.append((_nci_pazar(yil, 6, 3), "Babalar Günü"))
    return gunler


def bugun() -> date:
    return datetime.now(TR_SAATI).date()


def takvim_metni(gun: Optional[date] = None, ileri_gun: int = 21) -> str:
    """Bugunun tarihi, mevsimi ve yaklasan ozel gunler (Turkce metin)."""
    gun = gun or bugun()
    yaklasan = []
    for yil in (gun.year, gun.year + 1):          # yil sonunda Ocak'i da gor
        for tarih, ad in _ozel_gunler(yil):
            fark = (tarih - gun).days
            if 0 <= fark <= ileri_gun:
                yaklasan.append((fark, f"{ad} ({tarih.day} {AYLAR[tarih.month]})"))
    yaklasan.sort()
    satirlar = [
        f"Bugün: {gun.day} {AYLAR[gun.month]} {gun.year}",
        f"Mevsim / dönem: {MEVSIM[gun.month]}",
    ]
    if yaklasan:
        satirlar.append("Yaklaşan özel günler: " + ", ".join(a for _, a in yaklasan))
    return "\n".join(satirlar)


# ------------------------------------------------------------------ gorevler
_sira = 0           # bu calistirmada kacinci fikir uretiliyor


def siradaki_gorev() -> str:
    """'yerel', 'takvim' veya 'serbest' dondurur (her cagrida bir sonraki)."""
    global _sira
    gorev = {0: "yerel", 1: "takvim"}.get(_sira, "serbest")
    _sira += 1
    return gorev


def gorev_metni(gorev: str) -> str:
    """Fikir istemine eklenecek gorev aciklamasi."""
    if gorev == "yerel":
        return (
            f"BU VIDEONUN GOREVI: '{config.SERI_ADI}' serisinin yeni bolumu.\n"
            f"{config.YEREL_GOREV}"
        )
    if gorev == "takvim":
        return (
            "BU VIDEONUN GOREVI: Takvime uygun konu.\n"
            f"{takvim_metni()}\n"
            "Konu bu mevsime / doneme veya yaklasan bir ozel gune baglansin; "
            "insanlarin su gunlerde zaten merak edecegi bir sey olsun. "
            "Kanalin tarzini ve dogruluk kurallarini koru."
        )
    return ""


def sonraki_seri_no(gecmis: List[Dict[str, Any]]) -> int:
    """Gecmisteki en buyuk bolum numarasinin bir fazlasi."""
    nolar = []
    for k in gecmis:
        if k.get("seri") == config.SERI_ADI:
            try:
                nolar.append(int(k.get("seri_no", 0)))
            except (TypeError, ValueError):
                pass
    return (max(nolar) if nolar else 0) + 1


# ------------------------------------------------------------------ baslik kaliplari
BASLIK_KALIPLARI = [
    "Soru: \"Neden ...?\" (kisa ve net)",
    "\"Kimse ... Fark Etmiyor\"",
    "\"... Sandığın Gibi Değil\"",
    "\"... Aslında ... İçinmiş\"",
    "\"Bunu Bilen Çok Az: ...\"",
    "\"... Arkasındaki Hikâye\"",
    "\"Eskiden ... Böyleymiş\"",
    "Iki seyi karsilastiran kisa ifade (or. \"Biz ... Sanıyoruz, Ama ...\")",
    "Izleyiciye seslenen soru (or. \"Sen de ... Yapıyor musun?\")",
]


def baslik_kalibi() -> str:
    return random.choice(BASLIK_KALIPLARI)


# ------------------------------------------------------------------ performans
_performans_onbellek: Optional[str] = None


def _videolari_getir(youtube, en_fazla: int = 100) -> List[Dict[str, Any]]:
    kanal = youtube.channels().list(part="contentDetails", mine=True).execute()
    ogeler = kanal.get("items") or []
    if not ogeler:
        return []
    liste_id = ogeler[0]["contentDetails"]["relatedPlaylists"]["uploads"]

    idler, sayfa = [], None
    while len(idler) < en_fazla:
        cevap = youtube.playlistItems().list(
            part="contentDetails", playlistId=liste_id,
            maxResults=50, pageToken=sayfa,
        ).execute()
        idler += [o["contentDetails"]["videoId"] for o in cevap.get("items", [])]
        sayfa = cevap.get("nextPageToken")
        if not sayfa:
            break

    videolar = []
    for i in range(0, len(idler[:en_fazla]), 50):
        cevap = youtube.videos().list(
            part="snippet,statistics", id=",".join(idler[i:i + 50])
        ).execute()
        for v in cevap.get("items", []):
            try:
                yayin = datetime.fromisoformat(
                    v["snippet"]["publishedAt"].replace("Z", "+00:00")
                )
                videolar.append({
                    "baslik": v["snippet"]["title"],
                    "izlenme": int(v.get("statistics", {}).get("viewCount", 0)),
                    "begeni": int(v.get("statistics", {}).get("likeCount", 0)),
                    "yas_gun": (datetime.now(timezone.utc) - yayin).days,
                })
            except Exception:                       # noqa: BLE001
                continue
    return videolar


def performans_metni(en_az_gun: int = 2, en_cok_gun: int = 45,
                     adet: int = 5) -> str:
    """Kanalin en iyi / en kotu giden videolarini metin olarak dondurur.

    Izin yoksa veya bir hata olursa bos metin doner (uretimi etkilemez).
    Sonuc bu calistirma boyunca onbellekte tutulur (tek API cagrisi).
    """
    global _performans_onbellek
    if _performans_onbellek is not None:
        return _performans_onbellek
    _performans_onbellek = ""

    if config.MOCK or not config.TOKEN_DOSYASI.exists():
        return ""

    try:
        from steps import step6_yukle
        *_, build, _, _ = step6_yukle._kutuphaneler()
        izin = step6_yukle._kimlik_al(sessiz=True)
        youtube = build("youtube", "v3", credentials=izin, cache_discovery=False)
        videolar = _videolari_getir(youtube)
    except Exception as e:                          # noqa: BLE001
        logger.uyari(f"Kanal performansi alinamadi ({e}). Onsuz devam ediliyor.")
        return ""

    uygun = [v for v in videolar if en_az_gun <= v["yas_gun"] <= en_cok_gun]
    if len(uygun) < adet * 2:
        logger.bilgi(
            f"Performans icin yeterli video yok ({len(uygun)}). Onsuz devam ediliyor."
        )
        return ""

    uygun.sort(key=lambda v: v["izlenme"], reverse=True)
    en_iyi, en_kotu = uygun[:adet], uygun[-adet:]

    def satir(v):
        return f"- \"{v['baslik']}\" ({v['izlenme']} izlenme, {v['begeni']} begeni)"

    metin = (
        f"KANAL PERFORMANSI (son {en_cok_gun} gun, {len(uygun)} video, gercek veri):\n"
        "En cok izlenenler:\n" + "\n".join(satir(v) for v in en_iyi) + "\n"
        "En az izlenenler:\n" + "\n".join(satir(v) for v in en_kotu) + "\n"
        "Bu verilerden ders cikar: cok izlenenlere benzer TARZDA (konu alani, "
        "merak tipi, baslik yapisi) ama FARKLI bir konu sec. Az izlenenlerin "
        "tarzindan uzak dur. Ayni konuyu tekrarlama."
    )
    logger.bilgi("Kanal performansi alindi:\n" + metin)
    _performans_onbellek = metin
    return metin
