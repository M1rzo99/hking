# Hiking ilovasi: loyiha qoidalari

Koreyadagi hamma uchun tog'ga chiqish ilovasi: telefon ilovasi va web. Foydalanuvchi tillari: koreys va ingliz. Loyiha egasi bilan o'zbekcha gaplash, oddiy so'zlar bilan.

## Tuzilishi

- `server/`: Python, FastAPI. Yo'nalish, ob-havo, yurishlar, profil, community.
- `data/`: Python (GeoPandas, gpxpy, rasterio). GPX, OpenStreetMap va Copernicus'dan tog' paketlarini tayyorlaydi.
- `mobile/`: TypeScript, React Native (Expo development build, Expo Go emas).
- `web/`: TypeScript, Next.js.
- `shared/`: ranglar, belgilar, tarjimalar, umumiy turlar.
- `docs/`: taxta rasmi va eslatmalar.

Baza va kirish: Supabase, Seul (ap-northeast-2). Ilova Supabase'dan faqat kirish uchun foydalanadi, qolgan hamma so'rov FastAPI orqali o'tadi. FastAPI har so'rovda Supabase tokenini tekshiradi.

## Ishlash tartibi

- Bir vaqtda faqat bitta qadam. Keyingisiga o'zing o'tma.
- Boshlashdan oldin 5 qatorlik reja ko'rsat. Kutubxona o'rnatishdan oldin rasmiy hujjatidan hozirgi versiyasini tekshir.
- Qadam oxirida testlarni ishga tushir, natijani rostini ayt va qo'lda qanday tekshirishni yoz.
- `docs/SINOV-ROYXATI.md` dagi shu qadamga tegishli bandlarni bajar.
- Tekshirilmagan narsani "ishlaydi" dema.
- Funksiya qo'shma, agar qadamda yozilmagan bo'lsa. Kam, oddiy va sifatli.

## Ishonchlilik

- Yurish yozuvi eng muhim narsa. U avval telefonda saqlanadi, server yoki internet xatosi uni o'chira olmaydi.
- Xom GPS nuqtalar o'zgartirilmaydi. Tozalangan masofa ulardan alohida hisoblanadi, shunda xatoni keyin tuzatsa bo'ladi.
- Har bir tashqi so'rovda vaqt chegarasi, qayta urinish va tushunarli xabar bor. Bosilgan tugma javobsiz qolmaydi.
- Ilova server ishlamasa ham ochiladi.

## Xavfsizlik

- Kalit va parollar faqat `.env` ichida. `.env` git'ga kirmaydi, namunasi `.env.example`. Kalitlarni chatda so'rama.
- Maxfiy kalitlar faqat serverda, hech qachon `mobile/` yoki `web/` ichida emas.
- Har bir jadvalda foydalanuvchi faqat o'z ma'lumotini ko'radi va o'zgartiradi. Buni test bilan tekshir.
- GPS izlar serverga faqat alohida rozilikdan keyin yuboriladi. Loglarga koordinata yozilmaydi.
- Yurish rasmi va videosi telefonda yasaladi, serverga yuborilmaydi (foydalanuvchi o'zi post qilmasa).
- 119 kirish, internet yoki 인증 talab qilmaydi. Yurish ekranida tugmasi kichik (48 px) va bir bosishda qo'ng'iroq qilmaydi: avval 119 oynasi ochiladi, qo'ng'iroq faqat surilganda.
- Sinovda 119 ga haqiqiy qo'ng'iroq qilinmaydi. Test rejimida boshqa raqam ishlatiladi.

## Xarita qoidalari

- Yo'l tarmog'i OpenStreetMap'dan, tayyor marshrutlar davlat GPX'idan, balandlik Copernicus'dan. OSM va GPX alohida qatlam, birlashtirilgan baza qilinmaydi.
- Xaritada, ulashiladigan rasm va videoda "© OpenStreetMap" yozuvi turadi.
- Milliy parkda faqat rasmiy ro'yxatdagi yo'llar ko'rsatiladi.
- Naver, Kakao va boshqa xizmat natijalari bazada saqlanmaydi.

## Dizayn

Tanlangan uslub: "Tog' taxtasi". Ranglar, shriftlar va qoidalar `docs/dizayn/README.md` da, ekranlar shu papkadagi 01–12 (qora taxta) va 14–16 (quyosh rejimi) rasmlarda. Ekran ustida ishlashdan oldin shu ekranning rasmini och. Qora yog'och fon, oq ramka, to'q sariq bo'lim ramkalari, chiqilgan tog'lar tosh belgi ko'rinishida. Rasmda yo'q ekranlarni shu uslubda qil, yangi uslub o'ylab topma. Shart: katta yozuv, quyoshda o'qiladigan kontrast, qo'lqopda ham bosiladigan tugmalar (kamida 48 px).

Tog' xaritasi namunasi: `docs/soyosan.jpg`. Belgilarni o'zimiz chizamiz, nusxa olinmaydi.

| Narsa | Ko'rinishi |
| --- | --- |
| Oson yo'l | sariq chiziq |
| O'rta yo'l | och yashil chiziq |
| Qiyin yo'l | ko'k chiziq |
| Bog'lovchi yo'l | to'q yashil chiziq |
| Bir joydan o'tgan yo'llar | yonma-yon ingichka chiziqlar |
| Chorraha va nuqtalar | sariq doira, to'q hoshiya, nomi |
| Cho'qqi | yashil tog' belgisi, nomi, balandligi |
| Masofa | ikki nuqta orasida, masalan 0.45km |
| Hozirgi joy | qizil nuqta, xato doirasi bilan |
| Bosib o'tilgan yo'l | qalin qizg'ish-to'q sariq (#FF5A1F), hoshiyali |

Rang yagona belgi bo'lmasin: qiyinlik matn bilan ham yoziladi.
