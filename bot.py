import logging
import asyncio
import random
from telegram import Update, Poll, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, CommandHandler, PollAnswerHandler,
    ContextTypes, CallbackQueryHandler
)

BOT_TOKEN = "8777489010:AAEPq0Mm8i5axSqTij_YZA-OcC6crJsgzlc"

logging.basicConfig(level=logging.INFO)

ALL_QUESTIONS = [
    ("Elektromagnit induksiya qonunini kim kashf etgan?", ["Maykl Faradey","Andre-Mari Amper","Georg Om","Jeyms Maksvell"], 0),
    ("Elektr toki tushunchasini kim ilmiy jihatdan rivojlantirgan?", ["Andre-Mari Amper","Maykl Faradey","Aleksandr Popov","Jon Fleming"], 0),
    ("Om qonunini kim kashf etgan?", ["Georg Om","Maykl Faradey","Jeyms Maksvell","Aleksandr Popov"], 0),
    ("Elektromagnit to'lqinlar nazariyasini kim ishlab chiqqan?", ["Jeyms Maksvell","Georg Om","Jon Fleming","Aleksandr Popov"], 0),
    ("Radio aloqasining ixtirochisi kim?", ["Aleksandr Popov","Jon Fleming","Jeyms Maksvell","Maykl Faradey"], 0),
    ("Birinchi vakuum diod kim tomonidan yaratilgan?", ["Jon Fleming","Aleksandr Popov","Georg Om","Andre-Mari Amper"], 0),
    ("Tranzistor qachon ixtiro qilingan?", ["1947-yil","1958-yil","1935-yil","1970-yil"], 0),
    ("Integral sxema birinchi marta qachon yaratilgan?", ["1958-yil","1947-yil","1965-yil","1952-yil"], 0),
    ("Yarim o'tkazgichli qurilmalar rivoji qaysi asrda jadallashdi?", ["XX asrda","XIX asrda","XXI asrda","XVIII asrda"], 0),
    ("Elektronika fanining asosiy vazifasi nima?", ["Elektron qurilmalarni o'rganish va yaratish","Kimyoviy elementlarni o'rganish","Mexanik tizimlarni hisoblash","Biologik jarayonlarni o'rganish"], 0),
    ("Elektr toki nima?", ["Zaryadlarning tartibli harakati","Zaryadlarning tartibsiz harakati","Elektronlarning to'xtashi","Magnit maydon"], 0),
    ("Elektr tokining birligi nima?", ["Amper","Volt","Om","Vatt"], 0),
    ("Kuchlanish nima?", ["Potensiallar farqi","Zaryadlar soni","Tok kuchi","Magnit maydon"], 0),
    ("Kuchlanishning birligi nima?", ["Volt","Amper","Om","Vatt"], 0),
    ("Qarshilik nima?", ["Tokka qarshilik ko'rsatish xossasi","Kuchlanish oshishi","Tok kuchayishi","Energiya miqdori"], 0),
    ("Qarshilik birligi nima?", ["Om","Volt","Amper","Vatt"], 0),
    ("Om qonuniga ko'ra tok kuchi qanday hisoblanadi?", ["I = U/R","I = UR","I = R/U","I = U+R"], 0),
    ("Qaysi asbob elektr tokini o'lchaydi?", ["Ampermetr","Vol'tmetr","Ohmmetr","Vattmetr"], 0),
    ("Vol'tmetr nima o'lchaydi?", ["Kuchlanishni","Tokni","Qarshilikni","Quvvatni"], 0),
    ("Qarshilik qaysi omillarga bog'liq?", ["Uzunlik, kesim va material","Faqat uzunlik","Faqat temperatura","Faqat material"], 0),
    ("Elektr quvvati formulasi?", ["P = UI","P = U/I","P = U+I","P = I/U"], 0),
    ("Metall o'tkazgichlarda tok tashuvchilar?", ["Erkin elektronlar","Protonlar","Neytronlar","Ionlar"], 0),
    ("Qisqa tutashuv nima?", ["Qarshiliksiz ulanish","Zanjir uzilishi","Tok yo'qligi","Kuchlanish ortishi"], 0),
    ("Elektr zanjir nima?", ["Tok o'tadigan yopiq tizim","Ochiq o'tkazgich","Magnit maydon","Energiya manbai"], 0),
    ("Qaysi qurilma tok manbai?", ["Batareya","Rezistor","Kondensator","Diod"], 0),
    ("Kuchlanish ortsa tok qanday o'zgaradi (R o'zgarmasa)?", ["Ortadi","Kamayadi","O'zgarmaydi","Nolga tushadi"], 0),
    ("Qarshilik oshsa tok qanday o'zgaradi?", ["Kamayadi","Ortadi","O'zgarmaydi","Nolga tushadi"], 0),
    ("Elektronlar qaysi tomonga harakat qiladi?", ["Manfiydan musbatga","Musbatdan manfiyga","Har ikki tomonga","Harakat qilmaydi"], 0),
    ("Elektr tokining shartli yo'nalishi?", ["Musbatdan manfiyga","Manfiydan musbatga","Har ikki tomonga","Chapdan o'ngga"], 0),
    ("Quvvatning birligi?", ["Vatt","Amper","Volt","Om"], 0),
    ("Ketma-ket ulashda tok qanday bo'ladi?", ["Bir xil bo'ladi","Har xil bo'ladi","Nolga teng bo'ladi","Ikkilanadi"], 0),
    ("Parallel ulashda kuchlanish qanday bo'ladi?", ["Bir xil bo'ladi","Har xil bo'ladi","Nolga teng bo'ladi","Kamayadi"], 0),
    ("Ketma-ket ulashda umumiy qarshilik?", ["R = R1+R2+...","1/R = 1/R1+1/R2","R = R1*R2","R = R1-R2"], 0),
    ("Parallel ulashda umumiy qarshilik qanday o'zgaradi?", ["Kamayadi","Ortadi","O'zgarmaydi","Ikkilanadi"], 0),
    ("Parallel ulashda tok qanday taqsimlanadi?", ["Tarmoqlarga bo'linadi","Bir xil qoladi","To'planadi","Yo'qoladi"], 0),
    ("Ketma-ket ulashda kuchlanish qanday taqsimlanadi?", ["Bo'linadi","Bir xil bo'ladi","Ortadi","Nolga tushadi"], 0),
    ("Ketma-ket ulangan lampalar qanday yonadi?", ["Xira yonadi","Yorqin yonadi","Yonmaydi","Vaqti-vaqti bilan"], 0),
    ("Parallel ulangan lampalar qanday yonadi?", ["Yorqin yonadi","Xira yonadi","Yonmaydi","Bir xil yonadi"], 0),
    ("Ketma-ket zanjirda bir element uzilsa?", ["Zanjir uziladi","Faqat o'sha o'chadi","Hech narsa bo'lmaydi","Tok ortadi"], 0),
    ("Parallel zanjirda bir element uzilsa?", ["Boshqalari ishlayveradi","Hammasi o'chadi","Zanjir uziladi","Tok kamayadi"], 0),
    ("Uy elektr tarmoqlarida qaysi ulash qo'llaniladi?", ["Parallel ulash","Ketma-ket ulash","Aralash ulash","Hech biri"], 0),
    ("Parallel ulashda umumiy tok?", ["Tarmoqlar yig'indisi","Eng kichik tok","Bir xil tok","Nolga teng"], 0),
    ("Ketma-ket ulashda umumiy kuchlanish?", ["Yig'indisi","Bir xil","Bo'linadi","Nolga teng"], 0),
    ("Parallel ulashning asosiy afzalligi?", ["Mustaqillik","Soddalik","Arzonlik","Kichik o'lcham"], 0),
    ("Ketma-ket ulashning kamchiligi?", ["Bir element buzilsa hammasi o'chadi","Qimmat","Quvvat sarflaydi","Murakkab"], 0),
    ("Parallel ulashning kamchiligi?", ["Murakkablik","Xira yonish","Tok kamligi","Kuchlanish yo'qligi"], 0),
    ("Ketma-ket ulashda quvvat?", ["Kamroq","Ko'proq","Bir xil","Nolga teng"], 0),
    ("Parallel ulashda quvvat?", ["Ko'proq","Kamroq","Bir xil","Nolga tushadi"], 0),
    ("Qaysi ulash turi ishonchliroq?", ["Parallel","Ketma-ket","Ikkalasi teng","Hech biri"], 0),
    ("Parallel ulashda qarshilik kamayishining sababi?", ["Ko'proq yo'l paydo bo'ladi","Tok kuchayadi","Kuchlanish kamayadi","Energiya yo'qoladi"], 0),
    ("Kirxgofning 1-qoidasi nimaga asoslanadi?", ["Zaryad saqlanish qonuni","Energiya saqlanish qonuni","Om qonuni","Newton qonuni"], 0),
    ("Kirxgof 1-qoidasiga ko'ra tugundagi toklar?", ["Kiruvchi = chiquvchi","Kiruvchi > chiquvchi","Kiruvchi < chiquvchi","Kiruvchi = 0"], 0),
    ("Kirxgof 1-qoidasi qayerda qo'llanadi?", ["Tugunlarda","Konturlarda","Rezistorlarda","Manbalarda"], 0),
    ("Kirxgof 2-qoidasi nimaga asoslanadi?", ["Energiya saqlanish qonuni","Zaryad saqlanish qonuni","Om qonuni","Faradey qonuni"], 0),
    ("Kirxgof 2-qoidasiga ko'ra to'g'ri ifoda?", ["∑U = 0","∑I = 0","∑R = 0","∑P = 0"], 0),
    ("Kontur nima?", ["Yopiq zanjir","Ochiq o'tkazgich","Tugun","Rezistor"], 0),
    ("Kirxgof 2-qoidasi qaerda qo'llanadi?", ["Konturda","Tugunda","Rezistorda","Manbalarda"], 0),
    ("Tugunda 2 kiruvchi, 1 chiquvchi tok. Qaysi to'g'ri?", ["2 kiruvchi = 1 chiquvchi","1 kiruvchi = 2 chiquvchi","Hammasi teng","Hech biri"], 0),
    ("Kirxgof qoidalari nima uchun kerak?", ["Murakkab zanjir hisoblash","O'lchash","Tajriba","Dizayn"], 0),
    ("Kirxgof 1-qoidasining matematik ko'rinishi?", ["∑I = 0","∑U = 0","∑R = 0","∑P = 0"], 0),
    ("Kirxgof 2-qoidasining matematik ko'rinishi?", ["∑U = 0","∑I = 0","∑P = 0","∑R = 0"], 0),
    ("Konturda kuchlanishlar qanday bo'ladi?", ["Tenglashadi","Ortadi","Kamayadi","Nolga tushadi"], 0),
    ("Kirxgof qoidalari qaysi zanjirlarga tatbiq etiladi?", ["Har qanday zanjirga","Faqat ketma-ket","Faqat parallel","Faqat murakkab"], 0),
    ("Kirxgof qoidalarida yo'nalish tanlash nimaga ta'sir qiladi?", ["Belgiga, natijaga emas","Natijaga","Qarshilikka","Tokka"], 0),
    ("Kirxgof qoidalari qaysi holatda muhim?", ["Murakkab zanjirda","Oddiy ketma-ket","Faqat parallel","Hech qachon"], 0),
    ("Aktiv element nima?", ["Energiya beruvchi element","Energiya iste'mol qiluvchi","Tok o'tkazmaydigan","Zaryad saqlovchi"], 0),
    ("Passiv element nima?", ["Energiya iste'mol qiluvchi","Energiya beruvchi","Tok manbai","Kuchaytiruvchi"], 0),
    ("Aktiv elementga misol?", ["Manba (batareya)","Rezistor","Kondensator","Induktivlik"], 0),
    ("Passiv elementga misol?", ["Rezistor","Batareya","Tranzistor","Generator"], 0),
    ("Kondensatorning asosiy vazifasi?", ["Zaryad saqlaydi","Magnit energiya saqlaydi","Tokni kuchaytiradi","Tokni cheklaydi"], 0),
    ("Induktivlik (katushka) qanday energiya saqlaydi?", ["Magnit energiya","Elektr energiya","Issiqlik energiyasi","Yorug'lik energiyasi"], 0),
    ("Rezistorning vazifasi?", ["Tokni cheklaydi","Tokni kuchaytiradi","Zaryad saqlaydi","Kuchlanish beradi"], 0),
    ("Elektr manbai qanday element?", ["Aktiv","Passiv","Neytral","Induktiv"], 0),
    ("Signalni kuchaytirish xususiyatiga ega element?", ["Tranzistor","Rezistor","Kondensator","Induktivlik"], 0),
    ("Passiv elementlar kuchaytirish qobiliyatiga egami?", ["Yo'q","Ha","Ba'zan","Doimo"], 0),
    ("Aktiv elementlarning asosiy xususiyati?", ["Kuchaytiradi","Kamaytiradi","O'zgartirmaydi","Yo'q qiladi"], 0),
    ("Diod qaysi toifaga kiradi?", ["Aktiv","Passiv","Neytral","Induktiv"], 0),
    ("Tranzistor qaysi toifaga kiradi?", ["Aktiv","Passiv","Induktiv","Neytral"], 0),
    ("Kondensator qaysi toifaga kiradi?", ["Passiv","Aktiv","Kuchaytiruvchi","Neytral"], 0),
    ("Induktivlik qaysi toifaga kiradi?", ["Passiv","Aktiv","Neytral","Kuchaytiruvchi"], 0),
    ("Operasion kuchaytirgich (OK) nima?", ["Kuchaytirgich qurilma","Rezistor","Kondensator","Diod"], 0),
    ("Ideal OKning kirish qarshiligi?", ["Juda katta","Juda kichik","Nolga teng","O'rtacha"], 0),
    ("Ideal OKning chiqish qarshiligi?", ["Juda kichik","Juda katta","Nolga teng","O'rtacha"], 0),
    ("Ideal OKning kuchaytirish koeffisienti?", ["Juda katta","Juda kichik","Birga teng","Nolga teng"], 0),
    ("Invertor kuchaytirgich nima qiladi?", ["Fazani o'zgartiradi","Fazani o'zgartirmaydi","Tok kamaytiradi","Zaryad saqlaydi"], 0),
    ("Non-invertor kuchaytirgichning xususiyati?", ["Fazani o'zgartirmaydi","Fazani o'zgartiradi","Tokni yo'qotadi","Kuchlanish kamaytiradi"], 0),
    ("Operasion kuchaytirgichlar qaerda qo'llaniladi?", ["Elektron sxemalarda","Faqat o'lchov asboblarida","Faqat radioda","Faqat kompyuterlarda"], 0),
    ("Komparator nima vazifa bajaradi?", ["Ikki signalni taqqoslaydi","Kuchaytiradi","Saqlaydi","Generatsiya qiladi"], 0),
    ("Operasion kuchaytirgich qanday qurilma?", ["Aktiv qurilma","Passiv qurilma","Neytral qurilma","Induktiv qurilma"], 0),
    ("Operasion kuchaytirgichning asosiy afzalligi?", ["Katta kuchaytirish koeffisienti","Arzonligi","Kichikligi","Soddaligi"], 0),
    ("Yarim o'tkazgich nima?", ["O'rtacha o'tkazuvchan modda","To'liq o'tkazgich","To'liq izolyator","Magnit modda"], 0),
    ("Yarim o'tkazgichga misol?", ["Kremniy","Mis","Shisha","Temir"], 0),
    ("Diodning asosiy vazifasi?", ["Tokni bir yo'nalishda o'tkazadi","Tokni kuchaytiradi","Zaryad saqlaydi","Kuchlanish beradi"], 0),
    ("Tranzistor nima uchun ishlatiladi?", ["Kuchaytirish va kalit sifatida","Faqat zaryad saqlash","Tokni to'xtatish","Kuchlanish berish"], 0),
    ("P-N o'tish nima?", ["Ikki xil o'tkazgichlik chegarasi","Bir xil qatlam","Uch qatlam chegarasi","Kondensator qatlami"], 0),
    ("LED (yorug'lik diodi) nima qiladi?", ["Yorug'lik chiqaradi","Tok kuchaytiradi","Zaryad saqlaydi","Tokni cheklaydi"], 0),
    ("Fotodiod nimaga sezgir?", ["Yorug'likka","Haroratga","Bosimga","Magnit maydonga"], 0),
    ("Tiristor qanday element?", ["Boshqariluvchi kalit","Kuchaytiruvchi","Zaryad saqlash","Oddiy rezistor"], 0),
    ("Zener diod nima uchun ishlatiladi?", ["Kuchlanishni barqarorlaydi","Tokni kuchaytiradi","Zaryad saqlaydi","Tok yo'nalishini o'zgartiradi"], 0),
    ("Yarim o'tkazgich qurilmalar qaerda qo'llaniladi?", ["Elektron qurilmalarda","Faqat radioda","Faqat kompyuterlarda","Faqat telefonlarda"], 0),
]
ENGLISH_QUESTIONS = [
    # Simple Past Tense
    ("She ___ to school yesterday.", ["went","goes","go","going"], 0),
    ("They ___ football last Sunday.", ["played","play","plays","playing"], 0),
    ("I ___ my homework yesterday evening.", ["finished","finish","finishing","finishes"], 0),
    ("We ___ TV last night.", ["watched","watch","watches","watching"], 0),
    ("He ___ his friend two days ago.", ["visited","visit","visits","visiting"], 0),
    ("My mother ___ dinner yesterday.", ["cooked","cook","cooks","cooking"], 0),
    ("They ___ to the park yesterday.", ["walked","walk","walks","walking"], 0),
    ("She ___ a letter last week.", ["wrote","write","writes","writing"], 0),
    ("We ___ a new film yesterday.", ["saw","see","sees","seeing"], 0),
    ("I ___ tea in the morning.", ["drank","drink","drinks","drinking"], 0),
    ("He ___ a book yesterday.", ["read","reads","reading","readed"], 0),
    ("They ___ English last year.", ["studied","study","studies","studying"], 0),
    ("She ___ a beautiful song yesterday.", ["sang","sing","sings","singing"], 0),
    ("We ___ our grandparents last weekend.", ["visited","visit","visits","visiting"], 0),
    ("I ___ very tired yesterday.", ["was","am","are","be"], 0),
    ("They ___ happy after the exam.", ["were","are","was","be"], 0),
    ("He ___ breakfast at 8 a.m. yesterday.", ["had","has","have","having"], 0),
    ("She ___ her keys yesterday.", ["lost","lose","loses","losing"], 0),
    ("We ___ the museum last month.", ["visited","visit","visits","visiting"], 0),
    ("I ___ a new phone last year.", ["bought","buy","buys","buying"], 0),
    ("He ___ very fast yesterday.", ["ran","run","runs","running"], 0),
    ("They ___ late yesterday.", ["arrived","arrive","arrives","arriving"], 0),
    ("She ___ a cake for her friend.", ["made","make","makes","making"], 0),
    ("We ___ our teacher yesterday.", ["met","meet","meets","meeting"], 0),
    ("I ___ the door yesterday.", ["opened","open","opens","opening"], 0),
    ("He ___ the window yesterday.", ["closed","close","closes","closing"], 0),
    ("They ___ a lot of photos yesterday.", ["took","take","takes","taking"], 0),
    ("She ___ her homework yesterday.", ["did","do","does","doing"], 0),
    ("We ___ a long journey last summer.", ["had","have","has","having"], 0),
    ("I ___ a movie yesterday.", ["watched","watch","watches","watching"], 0),
    ("He ___ the answer yesterday.", ["knew","know","knows","knowing"], 0),
    ("They ___ the problem yesterday.", ["solved","solve","solves","solving"], 0),
    ("She ___ her friend last night.", ["called","call","calls","calling"], 0),
    ("We ___ basketball yesterday.", ["played","play","plays","playing"], 0),
    ("I ___ my bag yesterday.", ["found","find","finds","finding"], 0),
    ("He ___ very well yesterday.", ["slept","sleep","sleeps","sleeping"], 0),
    ("They ___ a new house last year.", ["built","build","builds","building"], 0),
    ("She ___ the truth yesterday.", ["told","tell","tells","telling"], 0),
    ("We ___ our trip last week.", ["planned","plan","plans","planning"], 0),
    ("I ___ my friend yesterday.", ["helped","help","helps","helping"], 0),
    ("He ___ the ball yesterday.", ["caught","catch","catches","catching"], 0),
    ("They ___ their teacher yesterday.", ["thanked","thank","thanks","thanking"], 0),
    ("She ___ the story yesterday.", ["told","tell","tells","telling"], 0),
    ("We ___ the lesson yesterday.", ["learned","learn","learns","learning"], 0),
    ("I ___ the bus yesterday.", ["missed","miss","misses","missing"], 0),
    ("He ___ the letter yesterday.", ["sent","send","sends","sending"], 0),
    ("They ___ the door yesterday.", ["knocked","knock","knocks","knocking"], 0),
    ("She ___ very hard yesterday.", ["worked","work","works","working"], 0),
    ("We ___ lunch together yesterday.", ["ate","eat","eats","eating"], 0),
    ("I ___ the answer yesterday.", ["understood","understand","understands","understanding"], 0),

    # Daily Routines
    ("I ___ at 7 a.m. every day.", ["wake up","go to bed","have lunch","watch TV"], 0),
    ("She ___ her teeth every morning.", ["brushes","washes","eats","reads"], 0),
    ("We ___ breakfast at 8 a.m.", ["have","do","make","go"], 0),
    ("He ___ a shower in the morning.", ["takes","makes","goes","does"], 0),
    ("They ___ to school at 8:30.", ["go","eat","drink","make"], 0),
    ("I ___ dressed after taking a shower.", ["get","make","go","have"], 0),
    ("She ___ lunch at 1 p.m.", ["has","does","makes","goes"], 0),
    ("We ___ homework in the evening.", ["do","make","take","have"], 0),
    ("He ___ TV after dinner.", ["watches","eats","drinks","takes"], 0),
    ("I ___ to bed at 10 p.m.", ["go","get","make","take"], 0),
    ("She ___ coffee every morning.", ["drinks","eats","takes","makes"], 0),
    ("They ___ dinner together.", ["have","go","take","make"], 0),
    ("I ___ my face in the morning.", ["wash","eat","drink","watch"], 0),
    ("He ___ the bus to school.", ["takes","makes","eats","drinks"], 0),
    ("We ___ English every day.", ["study","eat","drink","take"], 0),
    ("She ___ her homework after school.", ["does","takes","eats","drinks"], 0),
    ("I ___ music in the evening.", ["listen to","eat","drink","take"], 0),
    ("They ___ football after school.", ["play","drink","eat","make"], 0),
    ("He ___ a book before sleeping.", ["reads","drinks","eats","makes"], 0),
    ("We ___ dinner at 7 p.m.", ["have","go","make","take"], 0),
    ("She ___ to work at 9 a.m.", ["goes","drinks","eats","makes"], 0),
    ("I ___ my room every weekend.", ["clean","eat","drink","make"], 0),
    ("They ___ their parents in the evening.", ["help","drink","eat","take"], 0),
    ("He ___ emails in the morning.", ["checks","eats","drinks","makes"], 0),
    ("We ___ shopping on weekends.", ["go","eat","drink","take"], 0),
    ("She ___ breakfast at home.", ["has","drinks","takes","goes"], 0),
    ("I ___ exercise in the morning.", ["do","make","eat","drink"], 0),
    ("They ___ a walk in the park.", ["take","eat","drink","make"], 0),
    ("He ___ his car every weekend.", ["washes","drinks","eats","makes"], 0),
    ("We ___ to music after work.", ["listen","eat","drink","take"], 0),
    ("She ___ her hair in the morning.", ["combs","eats","drinks","takes"], 0),
    ("I ___ my phone before sleeping.", ["check","eat","drink","make"], 0),
    ("They ___ lunch at school.", ["have","drink","eat","take"], 0),
    ("He ___ the newspaper every morning.", ["reads","drinks","eats","makes"], 0),
    ("We ___ the dishes after dinner.", ["wash","drink","eat","take"], 0),
    ("She ___ dinner for her family.", ["cooks","drinks","eats","makes"], 0),
    ("I ___ the floor every week.", ["clean","eat","drink","make"], 0),
    ("They ___ their lessons every day.", ["study","drink","eat","make"], 0),
    ("He ___ his dog every morning.", ["walks","eats","drinks","makes"], 0),
    ("We ___ a shower after sports.", ["take","eat","drink","make"], 0),
    ("She ___ her bag before school.", ["prepares","drinks","eats","makes"], 0),
    ("I ___ the bus every morning.", ["catch","drink","eat","make"], 0),
    ("They ___ dinner at home.", ["have","drink","eat","make"], 0),
    ("He ___ his teeth before bed.", ["brushes","drinks","eats","makes"], 0),
    ("We ___ emails at work.", ["send","eat","drink","make"], 0),
    ("She ___ to the gym in the evening.", ["goes","eats","drinks","makes"], 0),
    ("I ___ lunch with my friends.", ["have","drink","eat","make"], 0),
    ("They ___ their teacher after class.", ["ask","drink","eat","make"], 0),
    ("He ___ his bike to school.", ["rides","eats","drinks","makes"], 0),
    ("We ___ rest after work.", ["take","eat","drink","make"], 0),

    # Articles (a/an/the)
    ("I have ___ apple.", ["an","a","the","—"], 0),
    ("She is ___ teacher.", ["a","an","the","—"], 0),
    ("He bought ___ orange.", ["an","a","the","—"], 0),
    ("This is ___ book.", ["a","an","the","—"], 0),
    ("She saw ___ elephant.", ["an","a","the","—"], 0),
    ("I need ___ pen.", ["a","an","the","—"], 0),
    ("He has ___ umbrella.", ["an","a","the","—"], 0),
    ("She is ___ doctor.", ["a","an","the","—"], 0),
    ("I ate ___ egg.", ["an","a","the","—"], 0),
    ("This is ___ car.", ["a","an","the","—"], 0),
    ("She bought ___ ice cream.", ["an","a","the","—"], 0),
    ("He is ___ student.", ["a","an","the","—"], 0),
    ("I saw ___ owl.", ["an","a","the","—"], 0),
    ("This is ___ house.", ["a","an","the","—"], 0),
    ("She found ___ old coin.", ["an","a","the","—"], 0),
    ("He has ___ bike.", ["a","an","the","—"], 0),
    ("I met ___ artist.", ["an","a","the","—"], 0),
    ("This is ___ table.", ["a","an","the","—"], 0),
    ("She saw ___ eagle.", ["an","a","the","—"], 0),
    ("He needs ___ computer.", ["a","an","the","—"], 0),
    ("I saw ___ ant.", ["an","a","the","—"], 0),
    ("She has ___ dog.", ["a","an","the","—"], 0),
    ("He ate ___ apple.", ["an","a","the","—"], 0),
    ("This is ___ chair.", ["a","an","the","—"], 0),
    ("She saw ___ insect.", ["an","a","the","—"], 0),
    ("He bought ___ phone.", ["a","an","the","—"], 0),
    ("I found ___ egg.", ["an","a","the","—"], 0),
    ("She is ___ nurse.", ["a","an","the","—"], 0),
    ("He saw ___ animal.", ["an","a","the","—"], 0),
    ("This is ___ bag.", ["a","an","the","—"], 0),
    ("She saw ___ owl in the tree.", ["an","a","the","—"], 0),
    ("I have ___ pencil.", ["a","an","the","—"], 0),
    ("He ate ___ orange.", ["an","a","the","—"], 0),
    ("This is ___ door.", ["a","an","the","—"], 0),
    ("She saw ___ elephant at the zoo.", ["an","a","the","—"], 0),
    ("He bought ___ laptop.", ["a","an","the","—"], 0),
    ("I saw ___ ant on the table.", ["an","a","the","—"], 0),
    ("She has ___ cat.", ["a","an","the","—"], 0),
    ("He saw ___ eagle in the sky.", ["an","a","the","—"], 0),
    ("This is ___ window.", ["a","an","the","—"], 0),
    ("I saw ___ apple on the table.", ["an","a","the","—"], 0),
    ("She bought ___ dress.", ["a","an","the","—"], 0),
    ("He saw ___ insect in the room.", ["an","a","the","—"], 0),
    ("This is ___ lamp.", ["a","an","the","—"], 0),
    ("She ate ___ egg for breakfast.", ["an","a","the","—"], 0),
    ("He has ___ ball.", ["a","an","the","—"], 0),
    ("I saw ___ owl last night.", ["an","a","the","—"], 0),
    ("She has ___ pen in her bag.", ["a","an","the","—"], 0),
    ("He saw ___ elephant yesterday.", ["an","a","the","—"], 0),
    ("This is ___ map.", ["a","an","the","—"], 0),

    # Comparatives & Superlatives
    ("My house is ___ than yours.", ["bigger","big","biggest","more big"], 0),
    ("This book is the ___ in the class.", ["best","good","better","more good"], 0),
    ("She is ___ than her sister.", ["taller","tall","tallest","more tall"], 0),
    ("This road is the ___ in the city.", ["longest","longer","long","more long"], 0),
    ("Today is ___ than yesterday.", ["colder","cold","coldest","more cold"], 0),
    ("This is the ___ mountain here.", ["highest","high","higher","more high"], 0),
    ("My bag is ___ than yours.", ["heavier","heavy","heaviest","more heavy"], 0),
    ("She is the ___ girl in the group.", ["youngest","younger","young","more young"], 0),
    ("This problem is ___ than the last one.", ["easier","easy","easiest","more easy"], 0),
    ("He is the ___ student in the class.", ["smartest","smarter","smart","more smart"], 0),
    ("This car is ___ than that one.", ["faster","fast","fastest","more fast"], 0),
    ("She is the ___ person I know.", ["kindest","kinder","kind","more kind"], 0),
    ("This test is ___ than the last test.", ["harder","hard","hardest","more hard"], 0),
    ("Today is the ___ day of the week.", ["busiest","busier","busy","more busy"], 0),
    ("My brother is ___ than me.", ["older","old","oldest","more old"], 0),
    ("This river is the ___ in the country.", ["widest","wide","wider","more wide"], 0),
    ("This question is ___ than that one.", ["simpler","simple","simplest","more simple"], 0),
    ("She is the ___ player on the team.", ["strongest","stronger","strong","more strong"], 0),
    ("My room is ___ than yours.", ["cleaner","clean","cleanest","more clean"], 0),
    ("This is the ___ building here.", ["tallest","taller","tall","more tall"], 0),
    ("My dog is ___ than your dog.", ["friendlier","friendly","friendliest","more friendly"], 0),
    ("This road is ___ than the other road.", ["shorter","short","shortest","more short"], 0),
    ("She is the ___ girl in our class.", ["prettiest","prettier","pretty","more pretty"], 0),
    ("This box is ___ than that box.", ["lighter","light","lightest","more light"], 0),
    ("He is the ___ boy in the school.", ["tallest","taller","tall","more tall"], 0),
    ("This exercise is ___ than the previous one.", ["easier","easy","easiest","more easy"], 0),
    ("She is the ___ student in the group.", ["cleverest","clever","cleverer","more clever"], 0),
    ("My phone is ___ than your phone.", ["newer","new","newest","more new"], 0),
    ("This city is the ___ in the country.", ["biggest","bigger","big","more big"], 0),
    ("This chair is ___ than that chair.", ["more comfortable","comfortable","most comfortable","comfortabler"], 0),
    ("This book is ___ than that book.", ["more interesting","interesting","most interesting","interestinger"], 0),
    ("She is the ___ teacher in the school.", ["most popular","more popular","popular","popularer"], 0),
    ("This movie is ___ than the last one.", ["more exciting","exciting","most exciting","excitinger"], 0),
    ("He is the ___ man here.", ["strongest","stronger","strong","more strong"], 0),
    ("My house is ___ than his house.", ["larger","large","largest","more large"], 0),
    ("This is the ___ river in the world.", ["longest","longer","long","more long"], 0),
    ("She is ___ than her friend.", ["happier","happy","happiest","more happy"], 0),
    ("This test is the ___ one today.", ["easiest","easier","easy","more easy"], 0),
    ("He runs ___ than me.", ["faster","fast","fastest","more fast"], 0),
    ("This problem is the ___ in the book.", ["hardest","harder","hard","more hard"], 0),
    ("My bag is ___ than yours.", ["smaller","small","smallest","more small"], 0),
    ("This is the ___ park in the city.", ["largest","larger","large","more large"], 0),
    ("She is ___ than her sister.", ["thinner","thin","thinnest","more thin"], 0),
    ("This is the ___ day of my life.", ["happiest","happier","happy","more happy"], 0),
    ("My car is ___ than your car.", ["newer","new","newest","more new"], 0),
    ("This is the ___ story in the book.", ["most interesting","more interesting","interesting","interestinger"], 0),
    ("She is ___ than me in English.", ["better","good","best","more good"], 0),
    ("This is the ___ place in the city.", ["most beautiful","more beautiful","beautiful","beautifuler"], 0),
    ("My brother is ___ than me.", ["stronger","strong","strongest","more strong"], 0),
    ("This is the ___ day this week.", ["hottest","hotter","hot","more hot"], 0),
]
assert len(ALL_QUESTIONS) == 100

# active_sessions[chat_id] = { ... }
active_sessions = {}

# poll_id -> chat_id mapping
poll_to_chat = {}

# Pending test configs waiting for time selection
# pending_tests[chat_id] = {"n": int, "update": Update}
pending_tests = {}


def make_shuffled_questions(n, subject="electronics"):
    pool = ALL_QUESTIONS if subject == "electronics" else ENGLISH_QUESTIONS
    selected = random.sample(pool, min(n, len(pool)))
    result = []
    for q_text, options, correct_idx in selected:
        correct_answer = options[correct_idx]
        opts = options.copy()
        random.shuffle(opts)
        new_correct = opts.index(correct_answer)
        result.append((q_text, opts, new_correct))
    return result

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [
            InlineKeyboardButton("⚡ Elektronika", callback_data="subject_electronics"),
            InlineKeyboardButton("🇬🇧 Ingliz tili", callback_data="subject_english"),
        ],
        [InlineKeyboardButton("🏆 Reyting", callback_data="show_reyting")],
    ]
    await update.message.reply_text(
        "👋 Salom! Men test botiman!\n\nQaysi fandan test ishlaysiz? 👇",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📖 Yordam:\n\n"
        "/test — 10 ta savol (tez test)\n"
        "/test20 — 20 ta savol (imtihon)\n"
        "/testall — 100 ta savol (to'liq)\n"
        "/reyting — Guruh reytingini ko'rish\n"
        "/stop — Joriy testni to'xtatish\n\n"
        "✅ Poll ko'rinishida savol beriladi\n"
        "👥 Guruhda hamma qatnasha oladi\n"
        "⏱ Test boshlanishidan oldin vaqt tanlanadi\n"
        "🏆 Oxirida reyting ko'rsatiladi"
    )


async def ask_time_selection(update: Update, context: ContextTypes.DEFAULT_TYPE, n: int):
    """Show time selection buttons before starting the test"""
    chat_id = update.effective_chat.id
    pending_tests[chat_id] = {"n": n}

    keyboard = [
        [
            InlineKeyboardButton("⚡ 10 sekund", callback_data=f"time_10"),
            InlineKeyboardButton("⏱ 15 sekund", callback_data=f"time_15"),
            InlineKeyboardButton("🕐 30 sekund", callback_data=f"time_30"),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        f"📋 Test: {n} ta savol\n\n"
        f"⏳ Har bir savol uchun qancha vaqt berilsin?",
        reply_markup=reply_markup
    )
async def menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    chat_id = query.message.chat_id

    if data == "subject_electronics":
        context.user_data["subject"] = "electronics"
        await show_test_count_menu(query, context)
    elif data == "subject_english":
        context.user_data["subject"] = "english"
        await show_test_count_menu(query, context)
    elif data == "start_test_10":
        await ask_time_selection_from_callback(query, context, 10)
    elif data == "start_test_20":
        await ask_time_selection_from_callback(query, context, 20)
    elif data == "start_test_100":
        await ask_time_selection_from_callback(query, context, 100)
    elif data == "start_test_200":
        await ask_time_selection_from_callback(query, context, 200)
    elif data == "show_reyting":
        session = active_sessions.get(chat_id)
        if not session or not session["scores"]:
            await query.edit_message_text("📊 Hozircha natijalar yo'q.\n\n/start — bosh sahifa")
        else:
            scores = session["scores"]
            names = session["names"]
            total = session["total"]
            current = session["current"]
            sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
            medals = ["🥇", "🥈", "🥉"]
            lines = [f"{medals[i] if i < 3 else str(i+1)+'.'} {names.get(uid,'Foydalanuvchi')}: {score} ball"
                     for i, (uid, score) in enumerate(sorted_scores)]
            keyboard = [[InlineKeyboardButton("🏠 Bosh sahifa", callback_data="go_home")]]
            await query.edit_message_text(
                f"📊 Joriy reyting ({current}/{total}):\n\n" + "\n".join(lines),
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
    elif data.startswith("time_"):
        seconds = int(data.split("_")[1])
        pending = pending_tests.pop(chat_id, None)
        if not pending:
            await query.edit_message_text("❗ Test ma'lumoti topilmadi.")
            return
        await query.edit_message_text(
            f"✅ Har savol uchun {seconds} sekund vaqt beriladi.\n"
            f"🚀 {pending['n']} ta savol boshlanmoqda..."
        )
        await begin_test_with_time(context, chat_id, pending["n"], seconds)
    elif data == "go_home":
        await show_home(query)
        
async def ask_time_selection_from_callback(query, context, n: int):
    chat_id = query.message.chat_id
    pending_tests[chat_id] = {"n": n}
    keyboard = [
        [
            InlineKeyboardButton("⚡ 10 sekund", callback_data="time_10"),
            InlineKeyboardButton("⏱ 15 sekund", callback_data="time_15"),
            InlineKeyboardButton("🕐 30 sekund", callback_data="time_30"),
        ],
        [InlineKeyboardButton("🏠 Bosh sahifa", callback_data="go_home")]
    ]
    await query.edit_message_text(
        f"📋 Test: {n} ta savol\n\n⏳ Har bir savol uchun qancha vaqt berilsin?",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def show_home(query):
    keyboard = [
        [
            InlineKeyboardButton("⚡ Elektronika", callback_data="subject_electronics"),
            InlineKeyboardButton("🇬🇧 Ingliz tili", callback_data="subject_english"),
        ],
        [InlineKeyboardButton("🏆 Reyting", callback_data="show_reyting")],
    ]
    await query.edit_message_text(
        "🏠 Bosh sahifa\n\nQaysi fandan test ishlaysiz? 👇",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def show_test_count_menu(query, context):
    subject = context.user_data.get("subject", "electronics")
    name = "⚡ Elektronika" if subject == "electronics" else "🇬🇧 Ingliz tili"
    
    if subject == "electronics":
        last_btn = InlineKeyboardButton("📖 100 savol", callback_data="start_test_100")
    else:
        last_btn = InlineKeyboardButton("📖 200 savol", callback_data="start_test_200")
    
    keyboard = [
        [
            InlineKeyboardButton("📚 10 savol", callback_data="start_test_10"),
            InlineKeyboardButton("📝 20 savol", callback_data="start_test_20"),
        ],
        [last_btn],
        [InlineKeyboardButton("🏠 Bosh sahifa", callback_data="go_home")],
    ]
    await query.edit_message_text(
        f"✅ Fan: {name}\n\nNechta savol ishlaysiz? 👇",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
async def time_selection_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle time selection button press"""
    query = update.callback_query
    await query.answer()

    chat_id = update.effective_chat.id
    data = query.data  # e.g. "time_10"

    if not data.startswith("time_"):
        return

    seconds = int(data.split("_")[1])

    pending = pending_tests.pop(chat_id, None)
    if not pending:
        await query.edit_message_text("❗ Test ma'lumoti topilmadi. Qaytadan /test yozing.")
        return

    n = pending["n"]

    await query.edit_message_text(
        f"✅ Har savol uchun {seconds} sekund vaqt beriladi.\n"
        f"🚀 {n} ta savol boshlanmoqda..."
    )

    await begin_test_with_time(context, chat_id, n, seconds)


async def begin_test_with_time(context, chat_id: int, n: int, seconds: int):
    subject = context.user_data.get("subject", "electronics")
    questions = make_shuffled_questions(n, subject)
    active_sessions[chat_id] = {
        "questions": questions,
        "current": 0,
        "scores": {},
        "names": {},
        "answered": set(),
        "total": n,
        "poll_id": None,
        "correct_option": None,
        "seconds": seconds,
    }
    await send_next_poll(context, chat_id)


async def send_next_poll(context, chat_id):
    session = active_sessions.get(chat_id)
    if not session:
        return

    idx = session["current"]
    total = session["total"]

    if idx >= total:
        await finish_test(context, chat_id)
        return

    q_text, options, correct_idx = session["questions"][idx]
    session["answered"] = set()
    seconds = session.get("seconds", 30)

    msg = await context.bot.send_poll(
        chat_id=chat_id,
        question=f"[{idx+1}/{total}] {q_text}",
        options=options,
        type=Poll.QUIZ,
        correct_option_id=correct_idx,
        is_anonymous=False,
        open_period=seconds,
        explanation=f"✅ To'g'ri javob: {options[correct_idx]}"
    )

    session["poll_id"] = msg.poll.id
    session["correct_option"] = correct_idx
    poll_to_chat[msg.poll.id] = chat_id

    # ✅ FIX: Use asyncio.create_task instead of job_queue
    # Wait seconds + 2 buffer, then move to next question
    asyncio.create_task(
        wait_and_next(context, chat_id, msg.poll.id, seconds + 2)
    )


async def wait_and_next(context, chat_id: int, poll_id: str, delay: int):
    """Wait for poll to expire then advance to next question"""
    await asyncio.sleep(delay)

    session = active_sessions.get(chat_id)
    if not session:
        return
    # Only advance if this is still the active poll
    if session.get("poll_id") != poll_id:
        return

    session["current"] += 1
    await send_next_poll(context, chat_id)


async def poll_answer_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    answer = update.poll_answer
    poll_id = answer.poll_id
    user = answer.user
    selected = answer.option_ids

    chat_id = poll_to_chat.get(poll_id)
    if not chat_id:
        return

    session = active_sessions.get(chat_id)
    if not session:
        return
    if session.get("poll_id") != poll_id:
        return

    user_id = user.id
    if user_id in session["answered"]:
        return
    session["answered"].add(user_id)

    name = user.first_name
    if user.last_name:
        name += f" {user.last_name}"
    session["names"][user_id] = name

    if user_id not in session["scores"]:
        session["scores"][user_id] = 0

    if selected and selected[0] == session["correct_option"]:
        session["scores"][user_id] += 1


async def finish_test(context, chat_id):
    session = active_sessions.pop(chat_id, None)
    if not session:
        return

    scores = session["scores"]
    names = session["names"]
    total = session["total"]

    if not scores:
        await context.bot.send_message(chat_id, "⚠️ Hech kim qatnashmadi.")
        return

    sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)

    medals = ["🥇", "🥈", "🥉"]
    lines = []
    for i, (uid, score) in enumerate(sorted_scores):
        name = names.get(uid, "Foydalanuvchi")
        percent = round(score / total * 100)
        medal = medals[i] if i < 3 else f"{i+1}."
        if percent >= 90:
            grade = "A'lo ⭐"
        elif percent >= 75:
            grade = "Yaxshi 👍"
        elif percent >= 60:
            grade = "O'rtacha 👌"
        else:
            grade = "Qoniqarsiz ❌"
        lines.append(f"{medal} {name}: {score}/{total} ({percent}%) — {grade}")

    text = f"🏆 Test yakunlandi! ({total} savol)\n\n" + "\n".join(lines)
    text += "\n\n🔄 Qayta: /test | /test20 | /testall"
    keyboard = [[InlineKeyboardButton("🏠 Bosh sahifa", callback_data="go_home")]]  # shu qatorni qoshing
    await context.bot.send_message(
        chat_id, text,
        reply_markup=InlineKeyboardMarkup(keyboard)   # reply_markup qoshing
    )


async def test_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await ask_time_selection(update, context, 10)


async def test20_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await ask_time_selection(update, context, 20)


async def testall_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    subject = context.user_data.get("subject", "electronics")
    n = 200 if subject == "english" else 100
    await ask_time_selection(update, context, n)


async def stop_test(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if chat_id in active_sessions:
        active_sessions.pop(chat_id)
        await update.message.reply_text("⛔ Test to'xtatildi.")
    elif chat_id in pending_tests:
        pending_tests.pop(chat_id)
        await update.message.reply_text("⛔ Test bekor qilindi.")
    else:
        await update.message.reply_text("❗ Hozir aktiv test yo'q.")


async def reyting_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    session = active_sessions.get(chat_id)
    if not session or not session["scores"]:
        await update.message.reply_text("📊 Hozircha natijalar yo'q.")
        return

    scores = session["scores"]
    names = session["names"]
    total = session["total"]
    current = session["current"]

    sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    medals = ["🥇", "🥈", "🥉"]
    lines = []
    for i, (uid, score) in enumerate(sorted_scores):
        name = names.get(uid, "Foydalanuvchi")
        medal = medals[i] if i < 3 else f"{i+1}."
        lines.append(f"{medal} {name}: {score} ball")

    text = f"📊 Joriy reyting ({current}/{total} savol):\n\n" + "\n".join(lines)
    await update.message.reply_text(text)


if __name__ == "__main__":
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("test", test_start))
    app.add_handler(CommandHandler("test20", test20_start))
    app.add_handler(CommandHandler("testall", testall_start))
    app.add_handler(CommandHandler("stop", stop_test))
    app.add_handler(CommandHandler("reyting", reyting_cmd))
    app.add_handler(PollAnswerHandler(poll_answer_handler))
    app.add_handler(CallbackQueryHandler(menu_callback,
    pattern="^(subject_|start_test_|show_reyting|go_home|time_)"))
    print("✅ Bot ishga tushdi!")
    app.run_polling()