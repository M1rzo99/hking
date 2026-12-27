"""Soyosan (소요산) sozlamalari. Manba: docs/soyosan.jpg."""

NAME = "소요산"
SLUG = "soyosan"
VERSION = "0.1.0"
# (g'arb, janub, sharq, shimol)
BBOX = (127.06, 37.93, 127.12, 37.97)

# Taxtadagi nuqta qayerdan topiladi:
#   ("osm", nom)            OSM'dagi shu nomli obyekt
#   ("gpx", nom)            GPX'dagi shu nomli nuqta, eng yaqin OSM tuguniga ulanadi
#   ("junction", lat, lon)  nomi yo'q OSM chorrahasi: taxtadagi shoxlanishga qarab tanilgan
#   None                    hech bir manbada yo'q
POINTS = {
    "일주문": ("gpx", "소요산자재암 일주문"),
    "일주문 갈림길": ("junction", 37.9450253, 127.0835198),
    "자재암": ("osm", "자재암"),
    "자재암 갈림길": ("junction", 37.9455731, 127.0872990),
    "하백운대": ("osm", "하백운대"),
    "중백운대": ("osm", "중백운대"),
    "선녀탕 하산로": ("junction", 37.9482868, 127.0960718),
    "상백운대": ("osm", "상백운대"),
    "칼바위": ("osm", "칼바위"),
    "선녀탕입구 하산로 (위)": ("junction", 37.9416000, 127.0931107),
    "선녀탕입구 하산로 (아래)": ("junction", 37.9401229, 127.0915384),
    "갈림길": ("junction", 37.9422092, 127.0918071),
    "선녀탕입구": ("junction", 37.9448838, 127.0894863),
    "선녀탕": None,
    "나한대": ("osm", "나한대"),
    "의상대": ("osm", "소요산"),  # OSM'da eng baland cho'qqi tog' nomi bilan yozilgan
    "샘터하산로": ("osm", "샘터길하산로"),
    "공주봉": ("osm", "공주봉"),
    "샘터": ("osm", "샘터"),
    "구절터": ("junction", 37.9430783, 127.0830186),
}

PEAKS = ["하백운대", "중백운대", "상백운대", "나한대", "의상대", "공주봉"]

COURSES = {
    "easy": "일주문 자재암 하백운대 선녀탕 자재암 일주문".split(),
    "medium": "일주문 자재암 하백운대 중백운대 상백운대 칼바위 선녀탕 자재암 일주문".split(),
    "hard": (
        "일주문 자재암 하백운대 중백운대 상백운대 칼바위 나한대 의상대 공주봉 구절터 일주문"
    ).split(),
}

# O'rni noma'lum 선녀탕 orqali o'tadigan bo'laklar. Taxtada chizilgan yo'l bo'yicha
# qaysi chorrahalardan o'tishi ma'lum, shuning uchun chiziq OSM yo'lidan yuradi.
# Qolgan har bir bo'lak ikki nuqta orasidagi eng qisqa yo'l.
VIA = {
    ("easy", "하백운대", "자재암"): ["중백운대", "선녀탕 하산로", "선녀탕입구"],
    ("medium", "칼바위", "자재암"): ["선녀탕입구 하산로 (위)", "갈림길", "선녀탕입구"],
}

# Taxtada bor, OSM'da yo'q yo'llar
BOARD_ONLY_PATHS = ["하백운대–중백운대 orasidan 선녀탕 yo'liga tushadigan qisqa sariq yo'l"]

# Taxtadagi masofalar, km. Birinchi oltitasi qadamda so'ralgan.
REQUESTED = [
    ("하백운대", "중백운대", 0.4),
    ("상백운대", "칼바위", 0.35),
    ("나한대", "의상대", 0.2),
    ("의상대", "샘터하산로", 0.75),
    ("샘터하산로", "공주봉", 0.45),
    ("공주봉", "구절터", 1.0),
]
OTHER = [
    ("일주문", "일주문 갈림길", 0.1),
    ("일주문 갈림길", "자재암", 0.45),
    ("자재암 갈림길", "하백운대", 0.65),
    ("자재암 갈림길", "선녀탕입구", 0.35),
    ("중백운대", "선녀탕 하산로", 0.35),
    ("선녀탕 하산로", "상백운대", 0.25),
    ("선녀탕입구", "선녀탕 하산로", 1.3),
    ("선녀탕입구", "갈림길", 0.6),
    ("갈림길", "선녀탕입구 하산로 (위)", 0.2),
    ("갈림길", "선녀탕입구 하산로 (아래)", 0.3),
    ("칼바위", "선녀탕입구 하산로 (위)", 0.3),
    ("선녀탕입구 하산로 (위)", "선녀탕입구 하산로 (아래)", 0.3),
    ("선녀탕입구 하산로 (아래)", "나한대", 0.3),
    ("구절터", "일주문 갈림길", 0.3),
    ("구절터", "샘터", 0.4),
    ("샘터", "샘터하산로", 0.6),
]

# So'ralgan masofalarda 15% dan katta farqlar izohi
NOTES = [
    "상백운대–칼바위 (-33%): OSM'da 칼바위 belgisi qoyali qirraning shimoliy boshida, davlat "
    "GPX'ida undan 190 m janubda. 상백운대–칼바위–선녀탕입구 하산로 (위) yig'indisi mos: "
    "taxtada 0.65 km, OSM'da 0.66 km. Demak yo'l to'g'ri, faqat belgi joyi boshqa.",
    "나한대–의상대 (+21%): farq 40 m. Taxta 0.05 km gacha yaxlitlangan, GPX izi 0.22 km.",
    "공주봉–구절터 (-20%): GPX izi ham 0.82 km, ya'ni OSM yo'li tasdiqlanadi. Taxta raqami nega "
    "katta ekani aniq emas. 구절터 o'rni chorrahaga qarab tanilgan, joyida tekshirish kerak.",
    "OSM va GPX masofasi gorizontal, qiyalik qo'shilmagan. Tik joyda haqiqiy yo'l biroz uzunroq.",
]
