# VS Code'dagi Claude uchun 15 qadam

## Qanday ishlatiladi

1. `hiking-boshlash.zip` ni oching va chiqqan `hiking` papkasini VS Code'da oching. `CLAUDE.md`, shu fayl, taxta rasmi va dizayn ichida joyida turibdi.
2. Kompyuterga Git, Node.js (LTS), Python (3.12 yoki yangiroq) va VS Code uchun Claude Code o'rnating.
3. Har safar bitta qadamning ramka ichidagi matnini nusxalab Claude'ga bering.
4. "Tekshirish" bandi bajarilsa, Claude'ga "commit qil" deng va yangi suhbatda keyingi qadamga o'ting.
5. Xato chiqsa, xato matnini to'liq bering. Keyingi qadamga o'tmang.

Haqiqiy telefon kerak: GPS va oflayn xarita emulyatorda to'liq tekshirilmaydi. iPhone'da sinash uchun Apple Developer a'zoligi kerak bo'lishi mumkin, shuning uchun Android'dan boshlash osonroq.

---

## 1-qadam. Loyiha skeleti

```text
CLAUDE.md ni o'qi. Shu tuzilishda loyiha skeletini yarat: server (FastAPI, /health manzili bilan), data, mobile (Expo, TypeScript), web (Next.js, TypeScript), shared. Git'ni boshla, .gitignore va .env.example qo'sh. Koreys va ingliz tarjima fayllarini tayyorla. Har qism uchun bitta oddiy test va README'da ishga tushirish buyruqlarini yoz.
```

**Tekshirish:** server `/health` ga javob beradi, web brauzerda ochiladi, ilova telefonda bo'sh ekran ko'rsatadi.

## 2-qadam. Soyosan ma'lumotlari

**Sizdan:** data.go.kr dan 100 mashhur tog' (산림청 100대명산, 15098177) faylini yuklab, `data/raw/` ga qo'ying.

```text
data/ ichida Soyosan (소요산) uchun paket tayyorlaydigan Python skript yoz. Hudud: kenglik 37.93–37.97, uzunlik 127.06–127.12.
1) OpenStreetMap'dan yo'llar (path, footway, steps, track), cho'qqilar, buloq, hojatxona va chorrahalarni ol.
2) data/raw dagi GPX'dan Soyosan marshrutlarini alohida qatlam qilib ol. Ikki nuqta orasi 100 metrdan katta fayllarni ajratib, ro'yxatini chiqar.
3) Balandlikni Copernicus GLO-30 dan hisobla, GPX balandligini ishlatma.
4) docs/soyosan.jpg dagi uchta kursni nuqtalar ketma-ketligi sifatida yoz:
   oson: 일주문–자재암–하백운대–선녀탕–자재암–일주문
   o'rta: 일주문–자재암–하백운대–중백운대–상백운대–칼바위–선녀탕–자재암–일주문
   qiyin: 일주문–자재암–하백운대–중백운대–상백운대–칼바위–나한대–의상대–공주봉–구절터–일주문
   Ularni yo'l tarmog'iga ulab chiz. Ulanmagan bo'lakni taxmin qilma, ro'yxatini ko'rsat.
5) Natija: GeoJSON fayllar, hudud xaritasi PMTiles'da va manifest.json (versiya, sana, manbalar).
Taxtadagi masofalar bilan solishtirish jadvalini chiqar: 하백운대–중백운대 0.4, 상백운대–칼바위 0.35, 나한대–의상대 0.2, 의상대–샘터하산로 0.75, 샘터하산로–공주봉 0.45, 공주봉–구절터 1.0 km.
```

**Tekshirish:** oltita cho'qqi bor: 하백운대, 중백운대, 상백운대, 나한대, 의상대, 공주봉. Masofalar taxtaga yaqin. Katta farq bo'lsa, sababi yozilgan.

## 3-qadam. Eng xavfli sinov: oflayn xarita va GPS

```text
mobile/ da faqat texnik sinov ekranini qil. MapLibre bilan Soyosan PMTiles faylini telefon xotirasidan och, internetsiz ishlasin (shrift va belgilar ham telefonda bo'lsin). Ekran o'chiq paytda ham GPS yozilsin: Android'da doimiy bildirishnomali xizmat, iPhone'da fon rejimi. Har nuqtani darhol telefondagi SQLite'ga yoz: vaqt, joy, balandlik, aniqlik va tezlik bilan. Ilova yopilib qolsa ham yo'qolmasin. Boshlashdan oldin joylashuv ruxsati va quvvat tejash rejimini tekshir, muammo bo'lsa sozlamani ochadigan tugma ko'rsat. Expo development build ishlat. Ishlamagan narsani yashirma, muqobilini taklif qil.
```

**Tekshirish:** samolyot rejimida xarita ochiladi. Ekranni o'chirib 30 daqiqa yuring: iz uzilmagan bo'lishi kerak. Yurish o'rtasida ilovani majburan yopib, qayta oching: oldingi nuqtalar joyida. Batareya necha foiz ketganini yozib qo'ying. Bu ishlamasa, keyingi qadamga o'tmang va menga ayting.

## 4-qadam. Taxta uslubidagi tog' xaritasi

```text
CLAUDE.md dagi dizayn jadvali, docs/dizayn/README.md, 02 va 03-rasmlar hamda docs/soyosan.jpg asosida tog' xaritasi uslubini qil. Kurs chiziqlari, yonma-yon chiziqlar, sariq doirali nuqtalar, cho'qqi belgilari, masofa yozuvlari. Belgilarni o'zing SVG qilib chiz. Asosiy ko'rinish qora taxta. Quyoshda o'qish uchun och fonli "quyosh rejimi" ham bo'lsin (14 va 15-rasmlar, ranglari README.md da), xaritadagi quyosh tugmasi bilan bir bosishda almashsin. Kursni tanlaganda faqat o'sha yorqin, qolgani xira bo'lsin. Kurs va nuqta turi bo'yicha filtr bo'lsin. Yozuvlar ustma-ust tushmasin.
```

**Tekshirish:** taxta rasmi bilan yonma-yon qo'ying: kurslar, nuqtalar va cho'qqilar bir qarashda taniladi.

## 5-qadam. Jonli yurish

```text
docs/dizayn/03-jonli-xarita.png bo'yicha yurish ekranini qil. Foydalanuvchi yo'l boshiga 150 metr yaqinlashsa, "Yurishni boshlaymizmi?" deb so'ra va tog' xaritasiga o't; qo'lda boshlash tugmasi ham bo'lsin. Ko'rsat: hozirgi joy va xato doirasi, yurilgan masofa, vaqt, balandlik, keyingi nuqta va cho'qqigacha qolgan masofa. Tanlangan yo'ldan 40 metrdan uzoq bo'lsa va bu 20 soniya davom etsa, tebranish va ovoz bilan ogohlantir. GPS xatosi katta bo'lsa, ogohlantirma. Ruxsat sozlamadan o'zgartirilib qaytilsa, holat darhol yangilansin. Hisob-kitoblarga GPX yozuvini qayta o'ynatadigan test yoz.
```

**Tekshirish:** testda yo'lda yurganda ogohlantirish chiqmaydi, yo'ldan chiqqanda chiqadi.

## 6-qadam. Yurishni yozish

```text
Yozuvni to'liq qil: boshlash, to'xtatib turish, davom etish, tugatish. Bosib o'tilgan yo'l qalin qizg'ish-to'q sariq, hoshiyali. Xom nuqtalarni o'zgartirma, masofani tozalangan nusxadan hisobla: aniqligi yomon nuqta va piyoda yetib bo'lmaydigan sakrashlar hisobga kirmasin. Tezlik xatosi yurish turini o'zgartirmasin. 2 daqiqadan ko'p transport tezligida harakat bo'lsa, "Yurishni tugatamizmi?" deb so'ra va transportdagi qismni masofaga qo'shma. Chegaralarni haqiqiy izlarda sinab tanla. Tugaganda yakun ekrani: xarita, masofa, umumiy va harakatdagi vaqt, ko'tarilish, erishilgan cho'qqilar. Hammasi telefonda saqlansin, GPX eksport bo'lsin. Ilova yopilib qolsa, yozuvni tiklash taklif qilinsin.
```

**Tekshirish:** 16 km sinov iziga sakrashlar qo'shilganda ham natija 16 km atrofida qoladi. Keyin Soyosan'da haqiqiy yurish qiling. Bu birinchi katta bosqichning yakuni.

## 7-qadam. Yurish rasmi va videosi

```text
Namuna: docs/dizayn/ dagi 05, 10-rasmlar va 13-sns-video.mp4. Yurish tugagach, yakun ekranida "Rasm" va "Video" tugmalari chiqsin. Hammasi telefonning o'zida, internetsiz yasalsin.
Rasm: 9:16 (1080×1920) va 1:1 (1080×1080). Tog' taxtasi uslubida: tog' nomi, sana, yurilgan yo'l, cho'qqilar, masofa, vaqt, ko'tarilish. Foydalanuvchi galereyasidan o'z rasmini fon qilib qo'ya olsin.
Video: 9:16, H.264 MP4, sekundiga 30 kadr, 10 soniya. Yo'l boshidan oxirigacha chiziladi, nuqta harakatlanadi, cho'qqiga yetganda nomi chiqadi, masofa va balandlik raqamlari o'sib boradi, oxirida yakun kartasi. Avval hozirgi Expo versiyasiga mos kadr chizish va MP4 yasash kutubxonalarini solishtir (masalan React Native Skia va expo-video-encoder), bittasini kichik namunada sinab ko'r, keyin davom et.
Ikkalasida ham "© OpenStreetMap" yozuvi o'qiladigan bo'lsin. Yo'lning birinchi va oxirgi 200 metri odatda yashirin bo'lsin, foydalanuvchi buni o'zgartira olsin.
Tugmalar: "Telefonga saqlash" (galereyaga, faqat rasm qo'shish ruxsati bilan) va "Ulashish" (telefonning ulashish oynasi: Instagram, KakaoTalk, Facebook va boshqalar). Jarayon foizi va bekor qilish bo'lsin. Yurish tarixidan ham qayta yasash mumkin bo'lsin.
```

**Tekshirish:** 3 soatlik yurishdan video yasang: galereyada ochiladi, KakaoTalk va Instagram'ga yuboriladi. Eskiroq telefonda qancha vaqt ketganini yozib qo'ying. Bir daqiqadan oshsa, Claude'dan tezlashtirishni so'rang.

## 8-qadam. Kirish

**Sizdan:** Supabase'da Seul mintaqasida loyiha, Google Cloud, Kakao Developers va Naver Developers'da ilova oching. Apple uchun Apple Developer a'zoligi kerak. Kalitlarni o'zingiz `.env` ga yozing.

```text
Supabase bilan Google, Kakao, Apple va Naver orqali kirishni qil (ekran: docs/dizayn/08-kirish.png, har xizmatning rasmiy logotipi va tugma qoidasi bilan). Tartib: Google, Kakao, Apple, oxirida Naver. Naver Supabase'da tayyor emas va javobini "response" ichida beradi, shuning uchun FastAPI'da uni oddiy ko'rinishga keltiradigan manzil qil; avval Naver va Supabase rasmiy hujjatini tekshir. Xarita va qidiruv kirmasdan ochilsin, kirish faqat saqlash va postda so'ralsin. 14 yoshdan kattaligi, foydalanish qoidalari va joylashuv roziligi alohida so'ralsin. Email kelmasa, emailga kod yuborib tasdiqla. Boshqa kirish usulini ulash imkoni bo'lsin. Har usul uchun bekor qilish, internet yo'q va xizmat javob bermaydigan holatlarni sina: tugma hech qachon javobsiz qolmasin.
```

**Tekshirish:** to'rt usul ham haqiqiy telefonda ishlaydi. Naver tekshiruvdan o'tguncha faqat ro'yxatdagi sinovchilar kira oladi.

## 9-qadam. Profil, sozlamalar, saqlash

```text
Ekranlar: docs/dizayn/ dagi 06 va 09-rasmlar. Profil: ism, rasm, izoh, chiqilgan tog'lar soni, umumiy masofa, yurishlar tarixi. Ism, rasm va izohni o'zgartirsa bo'lsin. Tog'lar soni cho'qqiga haqiqatan yetganda oshsin. Sozlamalar: til, birliklar, maxfiylik, bildirishnomalar, kirish usullari, oflayn xaritalar, qoidalar, hisobni o'chirish. Sozlamalarda "Yordam" bo'lsin: xabar va rasm yuborish, javob holatini ko'rish, admin sahifasida javob berish. Koordinata va shaxsiy ma'lumotsiz xato hisobotlarini yig'. Yurishlar rozilik bo'lsa hisobga ko'chsin, internet yo'q bo'lsa navbatda tursin, ikki marta yozilmasin. Hisobni o'chirish hamma ma'lumotni va Apple tokenini ham o'chirsin.
```

**Tekshirish:** bir telefondagi yurish ikkinchisida ko'rinadi. Boshqa odamning yurishini ochib bo'lmaydi. O'chirilgan hisobdan hech narsa qolmaydi.

## 10-qadam. Tog' qidirish

```text
docs/dizayn/ dagi 01 va 02-rasmlar bo'yicha bosh sahifa va qidiruvni qil: tog' nomi (koreyscha va inglizcha), hudud, qiyinlik, masofa va vaqt filtrlari. Yurish davom etayotgan bo'lsa, u bosh sahifaning eng yuqorisida tursin va bir bosishda ochilsin. Tog' sahifasi: xarita, kurslar, balandlik grafigi, ob-havo, quyosh botishi, "Xaritani yuklab olish" va "Qanday boraman" tugmalari. Yuklab olishda hajm va jarayon ko'rinsin.
```

**Tekshirish:** Wi-Fi'da yuklab oling, samolyot rejimida oching.

## 11-qadam. Tog'gacha yo'l

**Sizdan:** SK open API (TMAP 대중교통), Kakao Mobility va Google Cloud kalitlari. Kalit olishda narx va tijoratda ishlatish shartini o'qing.

```text
FastAPI'da "qanday boraman" xizmatini qil. Kirish: boshlang'ich joy, tog', chiqish yoki yetib borish vaqti. TMAP natijasi yetib borish vaqtini tanlashga imkon bermasa, bir necha chiqish vaqtini sinab top. Natija: chiqish vaqti, yurish, metro yoki avtobus raqami, bekatlar, almashish, yetib borish, narx. Taxi: Kakao Mobility'dan vaqt va taxminiy narx. Metro va avtobus manbasi almashtiriladigan qilib yozilsin: TMAP asosiy, Google zaxira. Natijani bazada saqlama. Kunlik limitni kuzat, 70% da adminga xabar ber. Xizmat 429 yoki xato qaytarsa, ilova yopilmasin: zaxira xizmatga o'tsin yoki Naver Map tugmasini ko'rsatsin. Yonida Naver Map, KakaoMap va Google Maps'da ochish tugmalari bo'lsin. "Taxminiy vaqt" yozuvi va oxirgi qaytish transporti haqida eslatma chiqsin.
Avval 10 ta haqiqiy safar uchun TMAP va Google natijasini jadval qilib chiqaradigan skript yoz.
```

**Tekshirish:** 10 ta safarni Naver Map bilan solishtiring. Farq 10 daqiqadan ko'p bo'lsa, sababini so'rang.

## 12-qadam. Xavfsizlik

```text
Namuna: docs/dizayn/ dagi 03 va 04-rasmlar, quyosh rejimida 16-rasm. Yurish ekranidagi 119 tugmasi kichik (48 px, faqat qizil hoshiya), chap yuqorida, asosiy tugmalardan uzoqda. Bosilganda darhol qo'ng'iroq qilmasin, tasdiq oynasi ochilsin. Faqat surilganda telefonning qo'ng'iroq oynasi 119 bilan ochilsin. Surish qiyin bo'lgan foydalanuvchilar uchun ekran o'quvchi bilan ishlaydigan usul ham bo'lsin. Oynada koordinata, 국가지점번호, eng yaqin nuqta nomi va koreyscha tayyor gap ("저는 ... 근처에 있습니다") katta yozuvda tursin, internetsiz ishlasin. Joylashuvni tanlangan yaqinlarga SMS oynasi orqali yuborish. Ob-havo: 기상청 단기예보, hudud prognozi ekanini yoz. Quyosh botishidan oldin tushishga ulgurmaslik haqida ogohlantir. Yurishdan oldin qisqa xavfsizlik ro'yxati va yopiq yo'llar rasmiy sahifasiga havola. Yopilish haqidagi yozuvda manba va sana bo'lsin; tugash sanasi yo'q yoki bir yildan uzoq bo'lsa, "muddati noma'lum" deb yoz. Testlarda 119 o'rniga sinov raqami ishlatilsin.
```

**Tekshirish:** samolyot rejimida 119 ekrani ochiladi. Kichik tugmani bir marta bosish qo'ng'iroq qilib yubormaydi. 119 ga haqiqiy qo'ng'iroq qilmang.

## 13-qadam. Community

```text
Ekran: docs/dizayn/07-community.png. Yurishdan keyin post: 7-qadamdagi rasm yoki video, o'z rasmlari, izoh. Lenta, layk, sharh. "Mening postlarim" bo'limi faqat o'z postlarini ko'rsatsin. Yo'lning birinchi va oxirgi 200 metrini boshqalardan yashir, rasmdagi joylashuv ma'lumotini o'chir. Shart: birinchi postdan oldin qoidalarga rozilik, so'z va rasm filtri, shikoyat, foydalanuvchini bloklash, admin uchun oddiy ko'rib chiqish sahifasi, aloqa manzili. Shaxsiy xabarlar qilinmasin.
```

**Tekshirish:** ikki hisob bilan: shikoyat adminga tushadi, bloklangan odamning postlari ko'rinmaydi.

## 14-qadam. Web

```text
Namuna: docs/dizayn/ dagi 11 va 12-rasmlar. Web'da: tog' qidirish, tog' sahifalari (qidiruv tizimlari o'qiy oladigan), "qanday boraman", community. Xuddi shu to'rt usul bilan kirgandan keyin foydalanuvchi o'z ma'lumotini ko'rsin: profil, chiqilgan tog'lar, yurishlar tarixi, har bir yurish xaritasi va raqamlari, saqlangan yo'llar. Profilni web'da ham o'zgartirsa bo'lsin. Yurish rasmini web'dan ham yuklab olsa bo'lsin; video faqat ilovada yasaladi. Yana hisobni o'chirish sahifasi, maxfiylik siyosati. Telefon va kompyuterda chiroyli ko'rinsin. shared/ dagi rang va belgilarni ishlat.
```

**Tekshirish:** ilovadagi hisob bilan web'ga kirsangiz, o'sha profil va yurishlar ko'rinadi. Boshqa hisob bilan kirsangiz, ular ko'rinmaydi.

## 15-qadam. Chiqarishga tayyorlash

**Sizdan:** Google Play hisobi, kamida 12 sinovchi, joylashuv arizasi, GPX fayllari uchun yozma tasdiq, Naver tekshiruvi.

```text
2-qadamdagi skriptni boshqa tog'larga ham ishlaydigan qil, avval 10 ta tog'. Milliy park yo'llarini rasmiy 국립공원 탐방코스 ro'yxati bilan solishtir, mos kelmaganini chiqarma. Butun loyihani xavfsizlik bo'yicha tekshir: kalitlar, ruxsatlar, shaxsiy ma'lumotlar. docs/SINOV-ROYXATI.md ni boshidan oxirigacha bajar, eng yangi iOS va Android'da ham. Do'konlar uchun tavsif, ekran rasmlari va ma'lumotlar xavfsizligi javoblarini tayyorla.
```

**Tekshirish:** 12 sinovchi 14 kun ketma-ket ishlatadi (yangi shaxsiy Google Play hisobi uchun shart), topilgan jiddiy xatolar tuzatilgan.
