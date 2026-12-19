# 3D Video AI Studio (Uzbek)

Bu loyiha matnli tavsifdan AI video yaratish uchun mobilga mos web-ilova. Video generatsiyasi Replicate API orqali bajariladi.

## Muhim: bepul va cheksiz emas
Ilovaning o‘zi ochiq kodli va Python standart kutubxonasidan foydalanadi. Lekin video yaratish tashqi AI modelida bajariladi. Replicate API tokeni va modeldan foydalanish uchun to‘lov yoki hisobdagi kredit talab qilinishi mumkin. Bu loyiha cheksiz bepul video va'da qilmaydi.

## Lokal ishga tushirish
1. Python 3.10+ o‘rnating.
2. Replicate hisobidan API token oling.
3. Terminalda tokenni muhit o‘zgaruvchisi sifatida kiriting:

   Linux/macOS:
   `export REPLICATE_API_TOKEN="r8_..."`

   Windows PowerShell:
   `$env:REPLICATE_API_TOKEN="r8_..."`

4. (Ixtiyoriy) modelni belgilang:
   `export REPLICATE_MODEL="minimax/video-01"`
5. Ishga tushiring: `python app.py`
6. Brauzerda `http://localhost:8000` manzilini oching.

## Render.com orqali joylash
1. ZIP ichidagi fayllarni GitHub repozitoriyasiga yuklang.
2. Render'da **New → Blueprint** orqali repozitoriyani tanlang.
3. `REPLICATE_API_TOKEN` uchun o‘z tokeningizni Render Environment sozlamalarida kiriting.
4. Deploy tugashini kuting.

API tokenni hech qachon frontend kodiga, ommaviy GitHub repozitoriyasiga yoki chatga joylamang. Render Free rejasi uxlab qolishi mumkin; birinchi ochilish sekinlashadi.

## Eslatma
- Tanlangan modelning Replicate API sxemasi `input.prompt` maydonini qo‘llashi kerak. Boshqa model tanlansa, uning input sxemasini tekshiring va `app.py` dagi API so‘rovini moslang.
- Format, kamera va davomiylik tanlovlari promptga yo‘riqnoma sifatida qo‘shiladi. Model bularni aniq qo‘llashiga kafolat yo‘q.
- 3D uslubi prompt orqali so‘raladi; bu Blender kabi haqiqiy 3D sahna muharriri emas.
