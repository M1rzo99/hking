# Sinov ro'yxati

BAC va Tranggle foydalanuvchilarining App Store sharhlaridan olingan. Claude: har qadam oxirida shu qadamga tegishli bandlarni avtomatik test qil, qolganini qo'lda tekshirish ro'yxati qilib ber. Oldingi qadamlar testlari ham o'tishi kerak.

| Boshqalarda bo'lgan xato | Bizda o'tishi kerak bo'lgan sinov | Qadam |
| --- | --- | --- |
| 16 km yurish 120 km bo'lib yozilgan | 16 km izga uzoq sakrashlar qo'shiladi: natija 16 km dan 3% dan ko'p farq qilmaydi, noto'g'ri nuqta xaritada chizilmaydi | 6 |
| Noto'g'ri tezlik sabab yurish turi o'zgarib ketgan | Bitta xato tezlik yurish turini, masofani va eng yuqori tezlikni o'zgartirmaydi | 6 |
| Ilova yurish paytida o'z-o'zidan yopilgan | Yurish o'rtasida ilova majburan yopiladi: qayta ochilganda yozuv tiklanadi, ko'pi bilan oxirgi bir necha nuqta yo'qoladi | 3, 6 |
| Yurish saqlanmagan | Internetsiz, xotira kam va server xato bergan holatda "Tugatish" bosiladi: yozuv telefonda qoladi, keyin o'zi yuboriladi | 6, 9 |
| Quvvat tejash yoki joylashuv ruxsati GPS'ni buzgan | Yurishdan oldin ikkalasi tekshiriladi, muammo bo'lsa sozlamani ochadigan tugma chiqadi | 3, 5 |
| Naver tugmasi bosilganda javob yo'q | To'rt kirish usulining har birida: muvaffaqiyat, bekor qilish, internet yo'q, xizmat javob bermaydi. Har safar tushunarli xabar chiqadi | 8 |
| SNS hisobi eski hisob bilan bog'lanmagan | Ikkinchi usul ulansa, o'sha profil va yurishlar ochiladi | 8 |
| Tasdiqlash kodi xato bergan | Noto'g'ri, eskirgan va qayta yuborilgan kod sinaladi, qayta urinish mumkin | 8 |
| Yangi iOS'da ro'yxatdan o'tishda yopilib qolgan | Eng yangi iOS va Android'da ochish, kirish, yurish, saqlash sinaladi | 15 |
| Ochilishda "yuklanmoqda" holatida qotgan | Server o'chiq holda ilova 3 soniyada ochiladi, xarita va yozuvlar ishlaydi | 9 |
| Ruxsat berilgan, lekin ilova "ruxsat yo'q" degan | Ruxsat sozlamadan o'zgartirilib ilovaga qaytilganda holat darhol yangilanadi | 5 |
| "Mening" bo'limida boshqalarning postlari chiqqan | Ikki hisob bilan: "mening" bo'limlarida faqat o'z yozuvlari. Bo'sh bo'lsa, "hali yo'q" deb yoziladi | 9, 13, 14 |
| Error 429, limit tugagan | Tashqi xizmat 429 qaytaradi: ilova yopilmaydi, zaxira xizmat yoki Naver Map tugmasi chiqadi | 11 |
| Davom etayotgan ish bosh sahifadan topilmagan | Yurish davom etayotgan bo'lsa, bosh sahifaning eng yuqorisida, bir bosishda ochiladi | 10 |
| Xaritada hamma narsa aralash chiqqan | Kurs, qiyinlik va nuqta turi bo'yicha filtr ishlaydi | 4, 10 |
| Yopilish muddati 2999-yilgacha qo'yilgan | Tugash sanasi yo'q yoki bir yildan uzoq bo'lsa, "muddati noma'lum" va rasmiy havola chiqadi. Yopilish yurishni yozishga to'sqinlik qilmaydi, faqat ogohlantiradi | 12 |
| Yordamga javob kelmagan | Xabar yuborilganda raqam va holat ko'rinadi, admin sahifasiga tushadi | 9 |

## Foydalanuvchilar yoqtirgan, saqlab qolamiz

- Tushunarli va oddiy: asosiy ishlar bosh sahifadan ikki bosishda.
- Eski yurishlarni ko'rib xotirlash: har bir yurish xarita, rasm va videosi bilan qayta ochiladi.
- Maqsad hissi: chiqilgan tog'lar tosh belgi bo'lib yig'iladi.

## Har yangilanishdan oldin

1. Hamma avtomatik testlar o'tadi.
2. Bitta iPhone va bitta Android'da: ochish, to'rt xil kirish, 20 daqiqalik yurish, saqlash, rasm va video.
3. Eski versiya ustiga o'rnatiladi: oldingi yurishlar joyida.
4. Avval oz foydalanuvchiga chiqariladi, xatolar ko'rilgach hammaga.
