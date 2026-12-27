# Hiking

Koreyadagi tog'larga chiqish ilovasi: telefon va web, koreys va ingliz tillarida.

| Papka | Nima |
| --- | --- |
| `server/` | FastAPI server |
| `data/` | tog' ma'lumotlarini tayyorlaydigan Python skriptlar |
| `mobile/` | telefon ilovasi (Expo development build) |
| `web/` | sayt (Next.js) |
| `shared/` | ranglar, tarjimalar (`i18n/ko.json`, `i18n/en.json`), umumiy turlar |

## Kerakli dasturlar

- Node.js 26 LTS
- [uv](https://docs.astral.sh/uv/) (Python 3.13 ni o'zi yuklaydi)
- Android uchun Android Studio, iPhone uchun Xcode

## O'rnatish

Loyihaning asosiy papkasida:

```sh
npm install
(cd server && uv sync)
(cd data && uv sync)
```

`npm install` faqat asosiy papkada bajariladi, `mobile/` va `web/` uchun alohida kerak emas.

## Ishga tushirish

Har buyruq loyihaning asosiy papkasidan beriladi.

Hammasini birga yoqish (to'xtatish: Ctrl+C):

```sh
npm run dev
```

| Nima | Havola |
| --- | --- |
| Server | http://localhost:8000/health |
| Web | http://localhost:3000 |
| Telefon ilovasi, brauzerda | http://localhost:8081 |

Havolalar faqat shu buyruq ishlab turganda ochiladi. Brauzerdagi ilova faqat ko'rinishni
tekshirish uchun: GPS, oflayn xarita va fon rejimi telefonda sinaladi.

Alohida yoqish:

Server, http://localhost:8000/health :

```sh
cd server && uv run uvicorn app.main:app --reload
```

Web, http://localhost:3000 :

```sh
npm run dev -w web
```

Android uchun terminalda Java va SDK joyini ko'rsating:

```sh
export JAVA_HOME=~/.local/jdk-17/Contents/Home ANDROID_HOME=~/Library/Android/sdk
```

Telefon bo'lmasa, virtual telefonni yoqing: `$ANDROID_HOME/emulator/emulator -avd hiking-test`,
keyin pastdagi buyruqlarni `--device` siz bering.

iPhone (yoki Mac'dagi virtual iPhone) uchun Xcode va CocoaPods kerak:

```sh
export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer LANG=en_US.UTF-8
export GEM_HOME=~/.local/cocoapods RUBYOPT=-rlogger PATH=~/.local/cocoapods/bin:$PATH
cd mobile && npx expo run:ios --configuration Release
```

Telefon ilovasi (Expo Go'da emas), telefon USB orqali ulangan holda. Ish paytida:

```sh
cd mobile && npx expo run:android --device
cd mobile && npx expo run:ios --device
```

Tashqarida va samolyot rejimida sinash uchun kompyutersiz ishlaydigan nusxa kerak:

```sh
cd mobile && npx expo run:android --device --variant release
cd mobile && npx expo run:ios --device --configuration Release
```

Keyingi safar shu yetadi: `npm start -w mobile`.

## Tog' paketi

`data/raw/` ga [산림청 100대명산](https://www.data.go.kr/data/15098177/fileData.do) zip faylini qo'ying, keyin:

```sh
cd data && uv run python -m hiking_data.build
```

Natija `data/packages/soyosan/` da: GeoJSON qatlamlar, `map.pmtiles`, `manifest.json` va tekshiruv
hisoboti `report.md`. OSM va balandlikni qayta yuklash uchun oxiriga `--refresh` qo'shing.

Paket o'zgarsa, uni shrift va belgilar bilan ilovaga joylash:

```sh
cd data && uv run python -m hiking_data.mobile_assets
```

## Testlar

```sh
npm test                          # shared, mobile, web
npm run typecheck                 # mobile, web
npm run lint -w web
(cd server && uv run pytest)
(cd data && uv run pytest)
```

## Kalitlar

`server/`, `mobile/` va `web/` ichida `.env.example` bor. Kerak bo'lganda yonida `.env` nusxasini yarating.
Maxfiy kalit faqat `server/.env` ga yoziladi. `.env` git'ga kirmaydi.
