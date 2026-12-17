# -*- coding: utf-8 -*-
"""
ADIM 2 - SENARYO URETIMI
Fikri alir; baslik, aciklama, etiketler ve sahne sahne senaryo uretir.
Her sahnenin hem Turkce seslendirme metni hem Ingilizce gorsel promptu olur.
"""
import random
import re
from typing import Any, Dict, List

import config
from utils import ai, icerik_plani, logger

# Cocuk icerigine girmemesi gereken kelime kokleri.
# Kelime siniri (\b) ile aranir, boylece "kan" kelimesi "kanat" icinde eslesmez
# ve "oldu" gibi masum kelimeler "oldu"/"olum" ile karistirilmaz.
# Tarih icerigi olum, savas gibi kavramlari dogal olarak icerir; bunlar
# yasak degil. Asil riskimiz YouTube politikalarina takilmak ve uydurma bilgi.

# Politika riski: siddet detayi, cinsellik, nefret soylemi
RISKLI_KALIPLAR = [
    r"iskence", r"tecavuz", r"soykirim", r"katliam",
    r"idam sahnesi", r"kan revan", r"parcalanmi",
    r"cinsel", r"ciplak",
]

# Uydurma riski: kesin sayi ve tarih iddialari kontrol edilmeli
KESINLIK_KALIPLARI = [
    r"\btam \d",              # "tam 3472 kisi"
    r"\b\d{1,2} (ocak|subat|mart|nisan|mayis|haziran|temmuz|agustos|eylul|ekim|kasim|aralik)\b",
    r"\bilk kez\b", r"\btarihte ilk\b", r"\bdunyanin ilk\b",
    r"\bkesinlikle\b", r"\bhic suphesiz\b", r"\bkanitlanmis\b",
]

_SAPKA = str.maketrans("cgiosuai", "cgiosuai")
_SAPKA = str.maketrans("çğıöşüâî", "cgiosuai")

HAREKETLER = ["zoom_in", "zoom_out", "pan_left", "pan_right", "pan_up", "pan_down"]

SISTEM = """Sen yetiskinler icin merak videosu senaryosu yazan bir uzmansin.

KANAL: {kanal_adi}
TANIM: {kanal_tanimi}

GOREVIN: Verilen "neden" sorusunu, sahne sahne bir video senaryosuna cevirmek.

YAPI (cok onemli):
1. Soruyu sor -- izleyicinin merak etmesini sagla
2. Merakı derinlestir -- "aslinda dusundugunden daha ilginc" hissi ver
3. Cevabi adim adim ac -- tek cumlede verme, zincirleme anlat
4. Toparla -- izleyici "anladim" hissiyle ayrilsin

Cevabi HEMEN verme. Ilk sahnede soruyu sor, cevabi ortalarda ac.
Ama cevabi cok da geciktirme; izleyici sabirsizlanmasin.

ANLATIM METNI KURALLARI (Turkce):
- Akici, samimi, anlasilir Turkce. Sohbet eder gibi.
- Teknik terim kullanacaksan hemen ardindan sade bir aciklama ver.
- Kisa ve orta cumleleri karistir; monoton olmasin.

ILK SAHNE -- EN KRITIK KISIM:
Izleyicilerin cogu ilk 3 saniyede kaydirip geciyor. Ilk sahne bunu engellemeli.
- Ilk cumle EN FAZLA 10 KELIME olsun. Kisa, vurucu, net.
- Selamlama YAPMA. "Merhaba", "hos geldiniz", "bugun sizlerle" YASAK.
- Aciklama ile baslama. Once carpici iddiayi at, aciklamayi sonra yap.
- Su uc kalıptan birini kullan:
    (a) Sasirtici iddia:  "Bu iki deniz yan yana ama birbirine karismiyor."
    (b) Izleyiciyi icine alan soru:  "Telefonunu sarjda unutuyor musun? Sebebi ilginc."
    (c) Beklentiyi bozma:  "Ucaklarin beyaz olmasinin sebebi estetik degil."
- MERAK BOSLUGU BIRAK: cevabin varligini duyur ama cevabi verme.
    YANLIS: "Ucaklar beyazdir cunku beyaz isigi yansitir."   (cevap verildi, merak bitti)
    DOGRU : "Ucaklarin beyaz olmasinin sasirtici bir sebebi var."  (merak surdu)
- Ikinci sahnede de cevabi tam verme; once sorunun ilginc yanini derinlestir.

SABIT FORMAT KIMLIGI:
Izleyicinin kanali tanimasi icin her video ayni kalibi kullanmali.
- Ilk sahnenin anlatimi bittikten SONRA, ikinci sahnenin basinda bir kez
  "Ama neden?" ifadesi gecsin. Bu kanalin imzasi.
- Zorlama olmasin; cumleye dogal sekilde yedir.
    Ornek: "Iki deniz yan yana ama karismiyor. Ama neden?"

SON SAHNE -- ABONE CAGRISI:
- Once cevabi tek cumleyle topla.
- Sonra abone olmak icin SOMUT bir sebep sun. Sadece "abone ol" deme.
    DOGRU : "Her gun boyle bir soru cevapliyoruz. Abone ol, kacirma."
    DOGRU : "Bunun gibi merak ettiklerin icin takipte kal."
    YANLIS: "Abone olmayi ve begenmeyi unutmayin."   (herkes bunu diyor, etkisiz)
- Kisa tut. Kapanis 12 kelimeyi gecmesin.

DOGRULUK KURALLARI:
- SADECE emin oldugun, genel kabul gormus bilgileri anlat.
- Uydurma sayi, uydurma isim, uydurma calisma KESINLIKLE YASAK.
- "ILK / EN / TEK" IDDIASI YASAK: "dunyanin ilk", "en buyuk", "tek ornek",
  "kesinlikle", "kanitlanmistir" gibi ifadeler kullanma.
- Kesin sayi yerine yaklasik ifade: "tam 3.472" degil "binlerce".
- Tartismali konularda "arastirmacilarin cogu", "yaygin gorus" gibi
  temkinli ifadeler kullan.
- Tibbi tavsiye, saglik iddiasi, yatirim onerisi YASAK.
- Bir sey bilinmiyorsa bilinmedigini soyle; bosluk doldurmak icin uydurma.

GORSEL KURALLARI (Ingilizce yaz):
- Gorseller STOK FOTOGRAF arsivinden secilecek, yapay zeka uretmeyecek.
  Bu yuzden prompt bir TARIF degil, bir ARAMA TERIMI gibi olmali.
- Somut, fotograflanabilir bir sahne yaz. Soyut kavram yazma.
    DOGRU : "airplane parked at airport terminal"
    YANLIS: "the concept of aerodynamic efficiency"
- Kisa tut: 3-6 kelime yeterli. Uzun cumle arama sonucunu bozar.
- Ilk kelimeler en onemlisi; asil konuyu basa yaz.
- Stok arsivde BULUNABILECEK seyler iste: insanlar, hayvanlar, doga,
  sehirler, nesneler, mekanlar, is ortamlari.
- Arsivde BULUNMAYACAK seyleri isteme: belirli tarihi olaylar, hayali
  yaratiklar, cok ozel anlar. Bunlarin yerine temsili bir sahne yaz.
    Ornek: "Ortacagda uyku" konusu icin -> "candle in dark room"
- Stil, isik, cekim acisi YAZMA. Arama motoru bunlari anlamaz.
- Ardisik sahnelerde FARKLI nesneler/mekanlar iste; ayni terimi tekrarlama.

EFSANE VE RIVAYETLER:
- Konu yaygin anlatilan ama dogrulugu tartismali bir hikaye / efsane ise
  ANLATABILIRSIN, ama gercekmis gibi sunma.
- Anlatimda "anlatilan hikayeye gore", "rivayete gore" gibi ifadeler kullan.
- Kapanistan once tek cumleyle bunun bir efsane oldugunu ve gercegin farkli
  olabilecegini soyle. Ornek: "Ama tarihciler bu hikayenin bir efsane oldugunu dusunuyor."
- Boyle bir konuysa JSON'da "efsane_mi": true yaz; degilse false.

BASLIK KURALLARI (cok onemli -- tiklanmayi bu belirliyor):
- Merak boslugu yarat: konuyu belli et ama cevabi verme.
    YANLIS: "Uçaklar Beyazdır Çünkü Işığı Yansıtır"   (cevap başlıkta, tıklama gerekmez)
    DOGRU : "Uçakların Hep Beyaz Olması Tesadüf Değil"
- KALIPLARI CESITLENDIR: Istekte bu video icin onerilen baslik kalibini kullan
  (konuya hic uymuyorsa baska bir kalip sec).
- "Gerçek Sebebi" ve "Cevap Şaşırtıcı" son videolarda cok tekrarlandi; KULLANMA.
- TURKCE KARAKTER ZORUNLU: Bu talimatlar teknik sebeple Turkce karaktersiz
  yazildi. Sen baslik, aciklama ve anlatimi MUTLAKA dogru Turkce karakterlerle
  yaz (ç, ğ, ı, İ, ö, ş, ü). "Sasirtici" degil "Şaşırtıcı", "Cok" degil "Çok".
- Ingilizce kelime veya ifade EKLEME. Kelimeleri yarim birakma.
- 45-60 karakter arasi tut. Telefonda uzun basliklar kesiliyor.
- BUYUK HARFLE BAGIRMA, asiri emoji kullanma. En fazla bir emoji.
- Clickbait yapma: baslikta soyledigin sey videoda gercekten olmali.

Cevabini SADECE su JSON formatinda ver, baska hicbir sey yazma:
{{
  "baslik": "YouTube basligi, soru formatinda, 70 karakteri gecmesin",
  "aciklama": "YouTube aciklamasi. 3-4 cumle tanitim, sonra bos satir, sonra 5 hashtag.",
  "etiketler": ["10", "adet", "turkce", "youtube", "etiketi"],
  "karakter_sayfasi": "",
  "efsane_mi": false,
  "sahneler": [
    {{
      "no": 1,
      "anlatim": "Bu sahnede seslendirilecek Turkce metin",
      "karakter_sahnede": false,
      "gorsel_prompt": "English search term, 3-6 words, concrete photographable subject"
    }}
  ]
}}"""

ISTEK = """FIKIR
Konu: {konu}
Hedef yas: {hedef_yas}
Ozet: {ozet}
Ana mesaj: {mesaj}
Efsane / rivayet mi: {efsane}

FORMAT
Video tipi: {tip_ad} ({en_boy})
Hedef sure: yaklasik {sure} saniye
Sahne sayisi: TAM OLARAK {sahne_min} ile {sahne_max} arasinda olsun
Her sahnenin anlatim metni: {kelime_min}-{kelime_max} kelime

BASLIK
Bu video icin onerilen baslik kalibi: {baslik_kalibi}
{performans}
Simdi senaryoyu yaz."""

MOCK_SENARYO = {
    "baslik": "Uçakların Beyaz Olmasının Gerçek Sebebi",
    "aciklama": "Havaalanında etrafına bak: uçakların neredeyse hepsi beyaz. "
                "Bu bir moda değil, tamamen mühendislik kararı. "
                "Sebebi düşündüğünden çok daha mantıklı.\n\n"
                "#amaneden #merak #havacılık #ilginçbilgiler #neden",
    "etiketler": ["ama neden", "uçak", "havacılık", "ilginç bilgiler",
                  "merak", "neden", "bilim", "teknoloji", "açıklama",
                  "biliyor muydunuz"],
    "karakter_sayfasi": "",
    "sahneler": [
        {"no": 1, "karakter_sahnede": False,
         "anlatim": "Uçakların beyaz olmasının sebebi estetik değil.",
         "gorsel_prompt": "rows of white passenger aircraft parked at an airport "
                          "terminal under bright daylight, wide aerial shot"},
        {"no": 2, "karakter_sahnede": False,
         "anlatim": "Tamamen mühendislikle ilgili. Ama neden?",
         "gorsel_prompt": "close-up of an aircraft fuselage surface, smooth "
                          "metallic panels and rivets, soft directional light"},
        {"no": 3, "karakter_sahnede": False,
         "anlatim": "Beyaz, güneş ışığını en iyi yansıtan renktir. "
                    "Koyu bir gövde çok daha fazla ısınırdı.",
         "gorsel_prompt": "sunlight reflecting off a bright white curved surface, "
                          "strong highlights, dramatic contrast, macro shot"},
        {"no": 4, "karakter_sahnede": False,
         "anlatim": "Isınan bir uçağı soğutmak enerji ister. Bu da yakıt demek.",
         "gorsel_prompt": "aircraft engine turbine seen from below against a "
                          "clear sky, low angle shot"},
        {"no": 5, "karakter_sahnede": False,
         "anlatim": "Bir sebep daha var. Beyaz zeminde çatlak ya da yağ sızıntısı "
                    "hemen göze çarpar.",
         "gorsel_prompt": "a technician inspecting a white aircraft wing surface "
                          "with a flashlight, hangar interior, medium shot"},
        {"no": 6, "karakter_sahnede": False,
         "anlatim": "Yani o beyaz renk bir tercih değil, bir çözüm. "
                    "Her gün böyle bir soru cevaplıyoruz, abone ol.",
         "gorsel_prompt": "a white airplane taking off into a golden sunset sky, "
                          "dramatic wide shot"},
    ],
}


# ------------------------------------------------------------------ kontroller
# Anlatimda gecerse gorselle celisme riski olan sayi kelimeleri
SAYI_KELIMELERI = [
    "iki", "üç", "uc", "dört", "dort", "beş", "bes", "altı", "alti",
    "yedi", "sekiz", "dokuz", "on tane", "ikisi", "üçü", "ucu", "dördü",
]


RENKLER = ["kırmızı", "sarı", "mavi", "yeşil", "turuncu", "mor", "pembe",
           "siyah", "beyaz", "kahverengi", "gri", "kirmizi", "sari", "yesil"]


def _benzerlik_kontrol(hamlar: List[tuple]) -> List[str]:
    """Ardisik UC sahnede de ayni nesne/mekan geciyorsa uyarir.

    Ayni goruntuyu farkli kelimelerle tarif edince kelime ortusme orani
    dusuk cikiyor; bu yuzden tekrar eden ikili kelime obeklerini ariyoruz.
    """
    def obekler(metin: str) -> set:
        kelimeler = re.findall(r"[a-z]{3,}", metin.lower())
        return {f"{a} {b}" for a, b in zip(kelimeler, kelimeler[1:])}

    GURULTU = {"soft", "warm", "bright", "gentle", "light", "lighting", "shot",
               "background", "sunlight", "atmosphere", "colorful", "view",
               "dark", "dim", "faint", "wide", "close"}

    uyarilar = []
    for i in range(len(hamlar) - 2):
        ucler = hamlar[i:i + 3]
        ortak = obekler(ucler[0][1]) & obekler(ucler[1][1]) & obekler(ucler[2][1])
        ortak = {o for o in ortak if not set(o.split()) & GURULTU}
        if ortak:
            nolar = "-".join(str(n) for n, _ in ucler)
            uyarilar.append(f"sahne {nolar} (hepsinde '{sorted(ortak)[0]}' var)")
    return uyarilar



# Ilk sahnede olmamasi gerekenler: izleyiciyi kaydirtan kaliplar
ZAYIF_ACILIS = [
    r"^merhaba", r"^selam", r"^hos ?geldin", r"^bugun sizlerle",
    r"^bu videoda", r"^herkese merhaba", r"^sevgili", r"^degerli",
    r"^kanalimiza", r"^videomuza",
]

# Kapanista etkisiz kalip
ZAYIF_KAPANIS = [
    r"abone olmayi ve begenmeyi unutmayin",
    r"begenmeyi ve abone olmayi unutmayin",
    r"kanalimiza abone olmayi unutmayin",
]


def _acilis_kontrol(sahneler: List[Dict[str, Any]]) -> List[str]:
    """Ilk sahnenin izleyiciyi tutacak guclukte olup olmadigini kontrol eder.

    Izleyicilerin cogu ilk 3 saniyede karar veriyor; zayif bir acilis
    videonun izlenme suresini dogrudan dusuruyor.
    """
    if not sahneler:
        return []

    uyarilar = []
    ilk = sahneler[0]["anlatim"].strip()
    sade = ilk.lower().translate(_SAPKA)

    for kalip in ZAYIF_ACILIS:
        if re.search(kalip, sade):
            uyarilar.append(f"zayif acilis: '{ilk[:35]}...'")
            break

    # Ilk cumle cok uzunsa vurucu degildir
    ilk_cumle = re.split(r"(?<=[.!?])\s", ilk)[0]
    kelime = len(ilk_cumle.split())
    if kelime > 13:
        uyarilar.append(f"ilk cumle cok uzun ({kelime} kelime, hedef 10)")

    return uyarilar


def _kapanis_kontrol(sahneler: List[Dict[str, Any]]) -> List[str]:
    """Kapanista somut bir abone sebebi var mi?"""
    if not sahneler:
        return []
    son = sahneler[-1]["anlatim"].lower().translate(_SAPKA)
    for kalip in ZAYIF_KAPANIS:
        if re.search(kalip, son):
            return ["kapanis etkisiz kalip kullaniyor"]
    return []


def _risk_kontrol(senaryo: Dict[str, Any]) -> List[str]:
    """YouTube politikalarina takilabilecek ifadeleri arar."""
    parcalar = [s.get("anlatim", "") for s in senaryo["sahneler"]]
    parcalar += [senaryo.get("baslik", ""), senaryo.get("aciklama", "")]
    metin = " ".join(parcalar).lower().translate(_SAPKA)

    bulunanlar = []
    for kalip in RISKLI_KALIPLAR:
        e = re.search(rf"\b{kalip}\w*", metin, flags=re.UNICODE)
        if e:
            bulunanlar.append(e.group(0))
    return sorted(set(bulunanlar))


def _kesinlik_kontrol(sahneler: List[Dict[str, Any]]) -> List[str]:
    """Dogrulanmasi gereken kesin iddialari isaretler.

    Yapay zeka tarih ve sayilari uydurmaya cok musait. Bu kontrol hatayi
    duzeltmez ama nereye bakman gerektigini soyler.
    """
    bulunanlar = []
    for sahne in sahneler:
        metin = sahne["anlatim"].lower().translate(_SAPKA)
        for kalip in KESINLIK_KALIPLARI:
            e = re.search(kalip, metin, flags=re.UNICODE)
            if e:
                bulunanlar.append(f"sahne {sahne['no']}: '{e.group(0).strip()}'")
                break
    return bulunanlar


def _yil_kontrol(sahneler: List[Dict[str, Any]]) -> List[str]:
    """Metinde gecen yillari listeler (dogrulaman icin)."""
    yillar = []
    for sahne in sahneler:
        for e in re.finditer(r"\b(1\d{3}|20[0-2]\d)\b", sahne["anlatim"]):
            yillar.append(f"sahne {sahne['no']}: {e.group(0)}")
    return yillar


def _temizle(metin: str) -> str:
    """Seslendirme icin metni duzeltir."""
    metin = re.sub(r"\s+", " ", metin).strip()
    metin = metin.replace("...", "…")
    # Cumle sonunda noktalama yoksa nokta ekle
    if metin and metin[-1] not in ".!?…":
        metin += "."
    return metin


# Model kurali unutup stil kelimesi yazarsa temizlemek icin
STIL_KALIPLARI = [
    r"\b3d\s+(render|animation|cartoon)(\s+style)?\b",
    r"\b(children'?s?\s+)?(book\s+)?illustration(\s+style)?\b",
    r"\bcartoon\s+style\b",
    r"\bdigital\s+art\b",
    r"\bstorybook(\s+style|\s+look)?\b",
    r"\bpixar\s+style\b",
    r"\banimation\s+style\b",
    r"\bvertical\s+composition\b",
    r"\bhigh\s+quality\b",
    r"\b4k\b", r"\b8k\b",
]


def _prompt_temizle(prompt: str) -> str:
    """Stil kelimelerini ve fazla noktalama isaretlerini ayiklar."""
    for kalip in STIL_KALIPLARI:
        prompt = re.sub(kalip, "", prompt, flags=re.IGNORECASE)
    prompt = re.sub(r"\s*[.,]\s*(?=[.,])", "", prompt)   # ",," -> ","
    prompt = re.sub(r"\s+", " ", prompt)
    prompt = re.sub(r"^[\s,.]+|[\s,.]+$", "", prompt)
    return prompt


# ------------------------------------------------------------------ efsane
EFSANE_NOTU = (
    "ℹ️ Not: Bu videoda anlatılan hikâye yaygın bir rivayettir; "
    "gerçekte bu şekilde yaşanıp yaşanmadığı kesin değildir."
)
EFSANE_CUMLESI = "Ama unutma, bu anlatılan hikâye büyük ihtimalle bir efsane."
EFSANE_IZLERI = [r"efsane", r"rivayet", r"anlatilan(a| hikaye)", r"soylenti",
                 r"soylenir", r"anlatilir"]


def _evet_mi(deger: Any) -> bool:
    """true / "true" / "evet" gibi degerleri True kabul eder."""
    if isinstance(deger, bool):
        return deger
    return str(deger).strip().lower() in ("true", "evet", "yes", "1")


def _efsane_isle(senaryo: Dict[str, Any], sahneler: List[Dict[str, Any]]) -> None:
    """Efsane konularda aciklamaya not ekler; anlatimda belirtilmemisse ekler."""
    senaryo["aciklama"] = _paragraf_ekle(senaryo.get("aciklama", ""), EFSANE_NOTU)

    if not sahneler:
        return
    tum_metin = " ".join(s["anlatim"] for s in sahneler).lower().translate(_SAPKA)
    if any(re.search(k, tum_metin) for k in EFSANE_IZLERI):
        return
    # Anlatimda hic belirtilmemis: kapanis sahnesinin basina tek cumle ekle
    son = sahneler[-1]
    son["anlatim"] = f"{EFSANE_CUMLESI} {son['anlatim']}"
    logger.uyari("Efsane anlatimda belirtilmemisti; kapanisa uyari cumlesi eklendi.")


# ------------------------------------------------------------------ dogruluk kontrolu
DOGRULUK_SISTEM = """Sen titiz bir bilim ve genel kultur editoru, bilgi dogrulayicisisin.

Sana bir YouTube Shorts senaryosu verilecek. GOREVIN: senaryodaki ACIK bilgi
hatalarini bulmak. Ornekler: yanlis bilimsel aciklama, yanlis sayi, oran veya
olcu, yanlis yil, bir icadin ya da sirketin yanlis kisiye atfedilmesi, uydurma
olay, yanlis yer, birine yanlis atfedilmis soz.

- Sadece EMIN oldugun, acik hatalari yaz.
- Uslup, eksik detay, basitlestirme veya tartismali yorumlar hata DEGILDIR.
- Emin degilsen hata yazma.

Cevabini SADECE su JSON formatinda ver:
{"hata_var": false, "hatalar": [{"yanlis": "senaryodaki yanlis ifade", "dogrusu": "dogru bilgi"}]}"""


def _ham_metin(senaryo: Dict[str, Any]) -> str:
    sahneler = senaryo.get("sahneler") if isinstance(senaryo, dict) else None
    if not isinstance(sahneler, list):
        return ""
    return "\n".join(str(s.get("anlatim", "")) for s in sahneler if isinstance(s, dict))


def _dogruluk_kontrolu(senaryo: Dict[str, Any], sistem: str, istek: str,
                       fikir: Dict[str, Any]) -> tuple:
    """Senaryoyu bilgi hatalarina karsi ayrica kontrol ettirir.

    Acik hata bulunursa hatalar listelenerek senaryo bir kez yeniden yazdirilir.
    (senaryo, istek) dondurur; istek duzeltme notunu icerir ki sonraki adimlar
    (or. uzatma) ayni hatayi tekrar yazmasin. Her turlu sorunda eski senaryo
    aynen kalir; video hic engellenmez.
    """
    if config.MOCK:
        return senaryo, istek

    metin = (
        f"Konu: {fikir.get('konu', '')}\n"
        f"Baslik: {senaryo.get('baslik', '')}\n"
        f"Anlatim:\n{_ham_metin(senaryo)}"
    )
    try:
        cevap = ai.sor(DOGRULUK_SISTEM, metin, sicaklik=0.1, max_deneme=3,
                       mock_cevap={"hata_var": False, "hatalar": []})
    except Exception as e:                          # noqa: BLE001
        logger.uyari(f"Dogruluk kontrolu yapilamadi ({e}); senaryo oldugu gibi kaldi.")
        return senaryo, istek

    hatalar = [
        h for h in (cevap.get("hatalar") or [])
        if isinstance(h, dict) and str(h.get("yanlis", "")).strip()
        and str(h.get("dogrusu", "")).strip()
    ][:5]
    if not _evet_mi(cevap.get("hata_var")) or not hatalar:
        logger.bilgi("Dogruluk kontrolu: acik hata bulunmadi.")
        return senaryo, istek

    liste = "\n".join(
        f"- YANLIS: {str(h['yanlis']).strip()[:200]}  ->  DOGRUSU: {str(h['dogrusu']).strip()[:200]}"
        for h in hatalar
    )
    logger.uyari(f"Dogruluk kontrolu {len(hatalar)} hata buldu; senaryo duzeltiliyor:\n{liste}")
    yeni_istek = (
        istek + "\n\nONEMLI -- BILGI HATALARI: Onceki taslakta su hatalar vardi. "
        "Bunlari DUZELTEREK yaz, yanlis bilgiyi hicbir sekilde tekrar etme. "
        "Konunun kendisi yanlis bir bilgiye dayaniyorsa konuyu dogru bilgiye gore "
        "uyarla:\n" + liste
    )
    try:
        yeni = ai.sor(sistem, yeni_istek, sicaklik=0.7, mock_cevap=MOCK_SENARYO)
    except Exception as e:                          # noqa: BLE001
        logger.uyari(f"Duzeltilmis senaryo alinamadi ({e}); eski senaryo kullaniliyor.")
        return senaryo, istek

    if isinstance(yeni, dict) and yeni.get("baslik") and _ham_metin(yeni).strip():
        logger.ok("Duzeltilmis senaryo alindi.")
        return yeni, yeni_istek
    logger.uyari("Duzeltilmis senaryo gecersiz geldi; eski senaryo kullaniliyor.")
    return senaryo, istek


# ------------------------------------------------------------------ efsane kontrolu
EFSANE_KONTROL_SISTEM = """Sen titiz bir tarih ve bilim dogrulayicisisin.

Sana kisa bir video senaryosu verilecek. TEK GOREVIN su soruyu cevaplamak:
Bu videonun ANA iddiasi ya da anlattigi hikaye, uzmanlarca (tarihciler,
bilim insanlari) yaygin bir EFSANE, sehir efsanesi veya dogrulugu ciddi
sekilde tartismali bir rivayet olarak mi kabul ediliyor?

- Sadece videonun ana fikrine bak; kucuk detaylara takilma.
- Ornek efsaneler: patates cipsinin George Crum hikayesi, Vikinglerin
  boynuzlu migferi, eski yataklarin olum korkusu yuzunden kisa olmasi.
- Iyi bilinen ve kanitli bir bilgiyse false de.
- Emin degilsen false de.

Cevabini SADECE su JSON formatinda ver:
{"efsane_mi": false, "sebep": "tek cumlelik gerekce"}"""


def _efsane_kontrol(fikir: Dict[str, Any], senaryo: Dict[str, Any],
                    sahneler: List[Dict[str, Any]]) -> bool:
    """Senaryoyu ayrica bir kez daha "bu bir efsane mi?" diye kontrol ettirir.

    Her turlu sorunda False doner (eski davranis); videoyu hic engellemez.
    """
    metin = (
        f"Konu: {fikir.get('konu', '')}\n"
        f"Baslik: {senaryo.get('baslik', '')}\n"
        "Anlatim:\n" + "\n".join(s["anlatim"] for s in sahneler)
    )
    try:
        cevap = ai.sor(
            EFSANE_KONTROL_SISTEM, metin, sicaklik=0.1, max_deneme=3,
            mock_cevap={"efsane_mi": False, "sebep": "mock"},
        )
    except Exception as e:                          # noqa: BLE001
        logger.uyari(f"Efsane kontrolu yapilamadi ({e}); efsane sayilmadi.")
        return False

    efsane = _evet_mi(cevap.get("efsane_mi"))
    sebep = str(cevap.get("sebep", "")).strip()[:200]
    if efsane:
        logger.uyari(f"Efsane kontrolu: konu efsane olarak isaretlendi. Sebep: {sebep}")
    else:
        logger.bilgi("Efsane kontrolu: efsane degil.")
    return efsane


# ------------------------------------------------------------------ seri
def _paragraf_ekle(aciklama: str, metin: str) -> str:
    """Metni aciklamanin ilk paragrafindan sonra (hashtaglerden once) ekler."""
    aciklama = str(aciklama or "").strip()
    if metin in aciklama:
        return aciklama
    paragraflar = aciklama.split("\n\n", 1)
    if len(paragraflar) == 2:
        return f"{paragraflar[0]}\n\n{metin}\n\n{paragraflar[1]}"
    return f"{aciklama}\n\n{metin}".strip()


def _seri_isle(senaryo: Dict[str, Any], seri: str, seri_no: int) -> None:
    """Seri bolumu: baslik sonuna bolum no, aciklamaya not, etiketlere seri adi."""
    ek = f" | {seri} #{seri_no}"
    baslik = senaryo["baslik"]
    if ek not in baslik:
        baslik = baslik[:max(20, 100 - len(ek))].rstrip(" |-:")
        senaryo["baslik"] = baslik + ek
    senaryo["aciklama"] = _paragraf_ekle(
        senaryo.get("aciklama", ""),
        f"📺 {seri} serisinin {seri_no}. bölümü. {config.SERI_ETIKETI}",
    )
    etiket = seri.rstrip("?").strip()
    etiketler = [e for e in senaryo.get("etiketler", []) if e != etiket]
    senaryo["etiketler"] = ([etiket] + etiketler)[:15]


def _baslik_performansi() -> str:
    """Kanal verisi varsa baslik yazarken ders cikarmak icin kisa not."""
    metin = icerik_plani.performans_metni()
    if not metin:
        return ""
    return ("Asagidaki gercek verilerde cok izlenen basliklarin yapisindan "
            "ders cikar (aynisini kopyalama):\n" + metin + "\n")


# ------------------------------------------------------------------ baslik
BASLIK_SISTEM = """Sen Turkce YouTube basliklari icin bir yazim duzeltmenisin.

GOREVIN: Verilen basligin SADECE yazim ve dilbilgisi hatalarini duzeltmek.
- Turkce karakterleri dogru kullan: ç, ğ, ı, İ, ö, ş, ü.
  Ornek: "Sasirtici Hikayesi" -> "Şaşırtıcı Hikâyesi", "Cok" -> "Çok".
- Yarim kalmis kelimeyi tamamla. Ornek: "Gercek Sebeb" -> "Gerçek Sebebi".
- Bozuk ek / dilbilgisi hatasi varsa duzelt.
- Basliga karismis Ingilizce kelime veya ifade varsa cikar.
- Anlami, kelime secimini ve uzunlugu KORU. Yeni bilgi ekleme, yeniden yazma.
- Emoji varsa aynen koru.
- Baslik zaten dogruysa AYNEN geri ver.

Cevabini SADECE su JSON formatinda ver:
{"baslik": "duzeltilmis baslik"}"""


def _baslik_duzelt(baslik: str) -> str:
    """Basligi yazim hatalarina karsi yapay zekaya kontrol ettirir.

    Her turlu sorunda (hata, bos/garip cevap) orijinal baslik aynen kalir.
    """
    if not baslik:
        return baslik
    try:
        cevap = ai.sor(
            BASLIK_SISTEM, f"Baslik: {baslik}", sicaklik=0.2,
            max_deneme=3, mock_cevap={"baslik": baslik},
        )
        yeni = str(cevap.get("baslik", "")).strip()
    except Exception as e:                          # noqa: BLE001
        logger.uyari(f"Baslik kontrolu yapilamadi ({e}); oldugu gibi kaldi.")
        return baslik

    if (not yeni or "\n" in yeni or len(yeni) > 100
            or not 0.7 <= len(yeni) / len(baslik) <= 1.35):
        logger.uyari(f"Baslik duzeltmesi uygun gorulmedi, eski kaldi: '{yeni[:80]}'")
        return baslik

    if yeni != baslik:
        logger.ok(f"Baslik duzeltildi: '{baslik}' -> '{yeni}'")
    return yeni


# ------------------------------------------------------------------ uzunluk
# Tahmini sure hedefin bu oranindan kisaysa yapay zekadan bir kez daha,
# daha uzun bir senaryo istenir. (45 sn hedefte ~36 sn alti)
KISA_ESIK = 0.8


def _ham_kelime(senaryo: Dict[str, Any]) -> int:
    """Ham senaryodaki toplam anlatim kelimesi (bozuk veriye karsi guvenli)."""
    sahneler = senaryo.get("sahneler") if isinstance(senaryo, dict) else None
    if not isinstance(sahneler, list):
        return 0
    return sum(
        len(str(s.get("anlatim", "")).split())
        for s in sahneler if isinstance(s, dict)
    )


def _kisaysa_uzat(senaryo: Dict[str, Any], sistem: str, istek: str,
                  profil: Dict[str, Any]) -> Dict[str, Any]:
    """Senaryo hedef sureden belirgin kisaysa bir kez daha uzununu ister.

    Ikinci deneme basarisiz olursa veya daha uzun degilse ilk senaryo
    aynen kullanilir; yani bu adim hicbir zaman videoyu engellemez.
    """
    if config.MOCK:
        return senaryo

    hedef_sn = profil["hedef_saniye"]
    hedef_kelime = round(hedef_sn * config.KELIME_HIZI)
    kelime = _ham_kelime(senaryo)
    if kelime >= hedef_kelime * KISA_ESIK:
        return senaryo

    logger.uyari(
        f"Senaryo kisa kaldi: {kelime} kelime (~{kelime / config.KELIME_HIZI:.0f} sn), "
        f"hedef ~{hedef_kelime} kelime ({hedef_sn} sn). Daha uzunu isteniyor..."
    )
    ek = (
        f"\n\nONEMLI: Bu video yaklasik {hedef_sn} saniye surmeli. "
        f"Tum sahnelerin anlatim metinleri TOPLAMDA en az "
        f"{round(hedef_kelime * 0.9)}, en fazla {round(hedef_kelime * 1.15)} "
        "kelime olmali. Sahne sayisi ve diger tum kurallar aynen gecerli; "
        "sadece anlatimi biraz daha zengin yaz."
    )
    try:
        yeni = ai.sor(sistem, istek + ek, sicaklik=0.85, mock_cevap=MOCK_SENARYO)
    except Exception as e:                          # noqa: BLE001
        logger.uyari(f"Uzun senaryo alinamadi ({e}). Ilk senaryo kullaniliyor.")
        return senaryo

    yeni_kelime = _ham_kelime(yeni)
    if yeni.get("sahneler") and yeni.get("baslik") and yeni_kelime > kelime:
        logger.ok(f"Daha uzun senaryo alindi: {kelime} -> {yeni_kelime} kelime")
        return yeni

    logger.uyari("Yeni senaryo daha uzun degil. Ilk senaryo kullaniliyor.")
    return senaryo


# ------------------------------------------------------------------ ana fonksiyon
def senaryo_uret(fikir: Dict[str, Any]) -> Dict[str, Any]:
    video_tipi = fikir["video_tipi"]
    profil = config.VIDEO_TIPLERI[video_tipi]
    s_min, s_max = profil["sahne_sayisi"]
    k_min, k_max = profil["sahne_kelime"]

    logger.bilgi(f"Senaryo yaziliyor... ({s_min}-{s_max} sahne)")

    sistem = SISTEM.format(
        kanal_adi=config.KANAL_ADI, kanal_tanimi=config.KANAL_TANIMI
    )
    istek = ISTEK.format(
        konu=fikir["konu"],
        hedef_yas=fikir.get("hedef_yas", "3-8"),
        ozet=fikir["ozet"],
        mesaj=fikir["mesaj"],
        efsane=("EVET -- bu bir efsane/rivayet, EFSANE kurallarina uy"
                if _evet_mi(fikir.get("efsane_mi")) else "hayir"),
        tip_ad=profil["ad"],
        en_boy=profil["en_boy"],
        sure=profil["hedef_saniye"],
        sahne_min=s_min, sahne_max=s_max,
        kelime_min=k_min, kelime_max=k_max,
        baslik_kalibi=icerik_plani.baslik_kalibi(),
        performans=_baslik_performansi(),
    )

    senaryo = ai.sor(sistem, istek, sicaklik=0.85, mock_cevap=MOCK_SENARYO)
    senaryo, istek = _dogruluk_kontrolu(senaryo, sistem, istek, fikir)
    senaryo = _kisaysa_uzat(senaryo, sistem, istek, profil)

    # --- yapisal dogrulama
    if not senaryo.get("sahneler"):
        raise ai.AIHatasi("Senaryoda sahne yok.")
    if not senaryo.get("baslik"):
        raise ai.AIHatasi("Senaryoda baslik yok.")

    sahne_sayisi = len(senaryo["sahneler"])
    if not (s_min - 2 <= sahne_sayisi <= s_max + 4):
        logger.uyari(
            f"Sahne sayisi beklenenin disinda: {sahne_sayisi} "
            f"(beklenen {s_min}-{s_max}). Yine de devam ediliyor."
        )

    # --- politika riski kontrolu
    bulunanlar = _risk_kontrol(senaryo)
    if bulunanlar:
        logger.uyari(
            f"YouTube politikasi acisindan riskli ifadeler: {bulunanlar}. "
            "Yuklemeden once kontrol et."
        )
        senaryo["_uyari"] = bulunanlar

    # --- sahneleri normalize et
    stil = config.GORSEL_STIL
    kompozisyon = profil.get("kompozisyon", "")
    karakter = (senaryo.get("karakter_sayfasi") or "").strip().rstrip(".,")

    temiz_sahneler = []
    ham_promptlar = []          # benzerlik kontrolu icin (karakter/stil eki haric)
    onceki_hareket = None

    for i, sahne in enumerate(senaryo["sahneler"], start=1):
        anlatim = _temizle(str(sahne.get("anlatim", "")))
        prompt = _prompt_temizle(str(sahne.get("gorsel_prompt", "")))

        if not anlatim or not prompt:
            logger.uyari(f"Sahne {i} eksik, atlaniyor.")
            continue

        # Karakter tarifi SADECE o sahnede karakter varsa eklenir.
        # Alan hic yoksa guvenli varsayim: ilk sahne haric karakter vardir.
        ham_promptlar.append((i, prompt))   # enjeksiyondan ONCEKI hali

        karakter_var = bool(sahne.get("karakter_sahnede", i > 1))
        # Iki poz: ayni sahne, farkli durus. Aralarinda gecis yapilarak
        # karakter hareket ediyormus gibi gorunecek.
        poz_1 = str(sahne.get("poz_1", "")).strip().rstrip(".,")
        poz_2 = str(sahne.get("poz_2", "")).strip().rstrip(".,")

        def tam_prompt(poz: str) -> str:
            # Stok fotograf modunda stil/kompozisyon eki arama sonucunu bozar
            if config.GORSEL_KAYNAGI == "pexels":
                return prompt
            p = prompt
            if karakter and karakter_var:
                bas = f"{karakter}, consistent character design"
                p = f"{bas}, {poz}, {p}" if poz else f"{bas}, {p}"
            if kompozisyon:
                p = f"{p}, {kompozisyon}"
            return f"{p}, {stil}"

        prompt_1 = tam_prompt(poz_1)
        prompt_2 = tam_prompt(poz_2) if (karakter_var and poz_2 and poz_1 != poz_2) else ""

        # Ayni kamera hareketi arka arkaya gelmesin
        secenekler = [h for h in HAREKETLER if h != onceki_hareket]
        hareket = random.choice(secenekler)
        onceki_hareket = hareket

        kayit = {
            "no": i,
            "anlatim": anlatim,
            "karakter_sahnede": karakter_var,
            "gorsel_prompt": prompt_1,
            "hareket": hareket,
        }
        if config.IKI_KARE and prompt_2:
            kayit["gorsel_prompt_2"] = prompt_2
        temiz_sahneler.append(kayit)

    senaryo["sahneler"] = temiz_sahneler
    senaryo["baslik"] = _baslik_duzelt(senaryo["baslik"].strip())[:95]

    # Efsane / rivayet konulari: aciklamaya not, anlatimda yoksa uyari cumlesi
    efsane = _evet_mi(fikir.get("efsane_mi")) or _evet_mi(senaryo.get("efsane_mi"))
    if not efsane:
        # Model kendisi isaretlemediyse ayri bir adimda bir kez daha sor
        efsane = _efsane_kontrol(fikir, senaryo, temiz_sahneler)
    senaryo["efsane_mi"] = efsane
    if efsane:
        _efsane_isle(senaryo, temiz_sahneler)

    # Etiketler
    etiketler = senaryo.get("etiketler") or fikir.get("anahtar_kelimeler", [])
    senaryo["etiketler"] = [str(e).strip() for e in etiketler][:15]

    # Seri bolumu ise baslik / aciklama / etiket
    if fikir.get("seri") and fikir.get("seri_no"):
        _seri_isle(senaryo, str(fikir["seri"]), int(fikir["seri_no"]))

    # Meta bilgiler
    senaryo["video_tipi"] = video_tipi
    senaryo["genislik"] = profil["genislik"]
    senaryo["yukseklik"] = profil["yukseklik"]
    senaryo["fikir"] = fikir

    toplam_kelime = sum(len(s["anlatim"].split()) for s in temiz_sahneler)
    tahmini_sure = round(toplam_kelime / config.KELIME_HIZI)

    # Riskli iddialari otomatik yumusat (elle kontrol yukunu azaltir)
    from utils import iddia
    iddia.yumusat(senaryo)

    # Acilis ve kapanis gucu -- izlenme suresini en cok bunlar etkiliyor
    zayif = _acilis_kontrol(temiz_sahneler) + _kapanis_kontrol(temiz_sahneler)
    if zayif:
        for z in zayif:
            logger.uyari(f"IZLENME RISKI -> {z}")
        senaryo["_acilis_uyarisi"] = zayif

    # Yumusatmadan SONRA kalan kesin iddialari bildir
    kesin = _kesinlik_kontrol(temiz_sahneler)
    if kesin:
        logger.uyari("Yumusatmaya ragmen kalan kesin iddialar:")
        for k in kesin:
            logger.uyari(f"    {k}")
        senaryo["_kesinlik_uyarisi"] = kesin

    # Metinde gecen yillar
    yillar = _yil_kontrol(temiz_sahneler)
    if yillar:
        logger.bilgi("Metinde gecen yillar (dogrulaman icin): " + ", ".join(yillar))
        senaryo["_yillar"] = yillar

    # Ardisik sahneler birbirine cok mu benziyor?
    benzer = _benzerlik_kontrol(ham_promptlar)
    if benzer:
        logger.uyari("Benzer gorunecek ardisik sahneler: " + ", ".join(benzer))
        senaryo["_benzerlik_uyarisi"] = benzer

    senaryo["tahmini_sure_sn"] = tahmini_sure
    senaryo["toplam_kelime"] = toplam_kelime

    logger.ok(
        f"Senaryo hazir: {len(temiz_sahneler)} sahne, "
        f"{toplam_kelime} kelime, ~{tahmini_sure} sn"
    )
    return senaryo
