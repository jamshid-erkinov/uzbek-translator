const TABLE = (a, b, c, d) => `<table><tr><th>${a}</th><th>${b}</th><th>${c}</th></tr><tr><td>${d[0]}, BLEU</td><td>{base_uz_en_bleu:1}</td><td>{uz_en_bleu:1}</td></tr><tr><td>${d[0]}, chrF</td><td>{base_uz_en_chrf:1}</td><td>{uz_en_chrf:1}</td></tr><tr><td>${d[1]}, BLEU</td><td>{base_en_uz_bleu:1}</td><td>{en_uz_bleu:1}</td></tr><tr><td>${d[1]}, chrF</td><td>{base_en_uz_chrf:1}</td><td>{en_uz_chrf:1}</td></tr></table>`;
const TEXT = {
en: {
  title: "Uzbek – English translator", head: "Uzbek ⇄ English", uz: "Uzbek", en: "English", write: "Write here", go: "Translate", swap: "Change direction", next: "Another example", human: "A person translated: {text}",
  line: "NLLB-200 + LoRA, tested on {test} news sentences: chrF {uz_en_chrf} into English, {en_uz_chrf} into Uzbek. The same as the released NLLB ({base_uz_en_chrf} and {base_en_uz_chrf}).",
  notes: [
    ["The problem", "<p>Translate between Uzbek and English with an open model that fits on a small server, without a paid service.</p>"],
    ["Data", "<p>For training: {train} pairs of sentences from <a href='https://huggingface.co/datasets/slone/nllb-200-10M-sample'>NLLB</a> (ODC-BY). For the test: {test} news sentences from <a href='https://huggingface.co/datasets/davidstap/NTREX'>NTREX</a> (CC BY-SA 4.0), translated by people.</p><p>The model is <a href='https://huggingface.co/facebook/nllb-200-distilled-600M'>NLLB-200</a> of Meta, licence CC BY-NC 4.0. So this page is not for business.</p>"],
    ["How it works", "<p>NLLB reads a sentence, keeps its meaning as numbers and writes the other language piece by piece. LoRA adds small tables to it, and only they learn. The big model stays as it was.</p><p>NLLB knows 200 languages. I kept only the {cut_words} word parts that Uzbek and English use, so the file went from {mb} to {cut_mb} MB. The translations are the same in 98 sentences of 100.</p>"],
    ["Results", TABLE("Test, {test} sentences", "Released", "With LoRA", ["Into English", "Into Uzbek"]) + "<p>BLEU counts equal words and phrases, chrF counts equal pieces of words. 100 means the same text as the person's. The differences are too small to call an improvement: {train} pairs are few, and many of them are not exact translations.</p>"],
    ["Mistakes and limits", "<ul><li>It translates every sentence alone and does not know what was said before.</li><li>Names, jokes and sayings often go wrong. Do not use it for medicine, law or contracts.</li><li>Uzbek “u” has no gender, so “he” or “she” is a guess.</li><li>Up to 600 letters. Uzbek in Cyrillic letters is turned into Latin first.</li><li>Your text is not stored.</li></ul>"],
  ],
},
ru: {
  title: "Узбекско-английский переводчик", head: "Узбекский ⇄ английский", uz: "Узбекский", en: "Английский", write: "Пишите здесь", go: "Перевести", swap: "Сменить направление", next: "Другой пример", human: "Человек перевёл: {text}",
  line: "NLLB-200 + LoRA, проверка на {test} предложениях новостей: chrF {uz_en_chrf} на английский, {en_uz_chrf} на узбекский. Столько же, сколько у исходной NLLB ({base_uz_en_chrf} и {base_en_uz_chrf}).",
  notes: [
    ["Задача", "<p>Переводить между узбекским и английским открытой моделью, которая помещается на маленький сервер, без платного сервиса.</p>"],
    ["Данные", "<p>Для обучения: {train} пар предложений из <a href='https://huggingface.co/datasets/slone/nllb-200-10M-sample'>NLLB</a> (ODC-BY). Для проверки: {test} предложений новостей из <a href='https://huggingface.co/datasets/davidstap/NTREX'>NTREX</a> (CC BY-SA 4.0), их перевели люди.</p><p>Модель — <a href='https://huggingface.co/facebook/nllb-200-distilled-600M'>NLLB-200</a> от Meta, лицензия CC BY-NC 4.0. Поэтому страница не для бизнеса.</p>"],
    ["Как это работает", "<p>NLLB читает предложение, хранит его смысл в числах и по кусочкам пишет на другом языке. LoRA добавляет к ней маленькие таблицы, и учатся только они. Большая модель остаётся прежней.</p><p>NLLB знает 200 языков. Я оставил только {cut_words} частей слов, которые нужны узбекскому и английскому: файл уменьшился с {mb} до {cut_mb} МБ. В 98 предложениях из 100 перевод тот же самый.</p>"],
    ["Результаты", TABLE("Проверка, {test} предложений", "Исходная", "С LoRA", ["На английский", "На узбекский"]) + "<p>BLEU считает одинаковые слова и фразы, chrF — одинаковые куски слов. 100 значит текст как у человека. Разница слишком мала, чтобы назвать её улучшением: {train} пар мало, и многие из них переведены неточно.</p>"],
    ["Ошибки и границы", "<ul><li>Каждое предложение переводит отдельно и не знает, что было раньше.</li><li>Часто ошибается в именах, шутках и поговорках. Не используйте для медицины, права и договоров.</li><li>В узбекском «u» нет рода, поэтому «he» или «she» — догадка.</li><li>До 600 знаков. Узбекский кириллицей сначала переводится в латиницу.</li><li>Ваш текст не хранится.</li></ul>"],
  ],
},
uz: {
  title: "O'zbekcha-inglizcha tarjimon", head: "O'zbekcha ⇄ inglizcha", uz: "O'zbekcha", en: "Inglizcha", write: "Shu yerga yozing", go: "Tarjima qil", swap: "Yo'nalishni almashtirish", next: "Boshqa misol", human: "Odam tarjimasi: {text}",
  line: "NLLB-200 + LoRA, {test} ta yangilik gapida sinaldi: chrF inglizchaga {uz_en_chrf}, o'zbekchaga {en_uz_chrf}. Tayyor NLLB bilan bir xil ({base_uz_en_chrf} va {base_en_uz_chrf}).",
  notes: [
    ["Muammo", "<p>O'zbekcha va inglizcha orasida pullik xizmatsiz, kichik serverga sig'adigan ochiq model bilan tarjima qilish.</p>"],
    ["Ma'lumot", "<p>O'rgatishga: <a href='https://huggingface.co/datasets/slone/nllb-200-10M-sample'>NLLB</a>'dan {train} juft gap (ODC-BY). Sinovga: <a href='https://huggingface.co/datasets/davidstap/NTREX'>NTREX</a>'dan {test} ta yangilik gapi (CC BY-SA 4.0), ularni odamlar tarjima qilgan.</p><p>Model — Meta'ning <a href='https://huggingface.co/facebook/nllb-200-distilled-600M'>NLLB-200</a> modeli, litsenziya CC BY-NC 4.0. Shuning uchun sahifa biznes uchun emas.</p>"],
    ["Qanday ishlaydi", "<p>NLLB gapni o'qiydi, ma'nosini sonlarda saqlaydi va boshqa tilda bo'lak-bo'lak yozadi. LoRA unga kichik jadvallar qo'shadi, faqat shular o'rganadi. Katta model o'zgarmaydi.</p><p>NLLB 200 tilni biladi. Men faqat o'zbekcha va inglizchaga kerak {cut_words} ta so'z bo'lagini qoldirdim: fayl {mb} MB'dan {cut_mb} MB'ga tushdi. 100 gapdan 98 tasida tarjima aynan o'sha.</p>"],
    ["Natija", TABLE("Sinov, {test} ta gap", "Tayyor", "LoRA bilan", ["Inglizchaga", "O'zbekchaga"]) + "<p>BLEU bir xil so'z va iboralarni, chrF so'zning bir xil bo'laklarini sanaydi. 100 — odamniki bilan bir xil matn. Farq juda kichik, uni yaxshilanish deb bo'lmaydi: {train} juft kam, ko'pi aniq tarjima ham emas.</p>"],
    ["Xatolar va chegaralar", "<ul><li>Har bir gapni alohida tarjima qiladi, oldin nima deyilganini bilmaydi.</li><li>Ism, hazil va maqollarda ko'p adashadi. Tibbiyot, huquq va shartnoma uchun ishlatmang.</li><li>O'zbekcha «u»da jins yo'q, shuning uchun «he» yoki «she» — taxmin.</li><li>600 harfgacha. Kirillcha o'zbek matni avval lotinchaga o'giriladi.</li><li>Matningiz saqlanmaydi.</li></ul>"],
  ],
},
};
