"""Original course material. Quiz format: '*' right, '-' wrong, '=' typed, '~' put in order."""

def unit(uid, title, ru, note, note_ru, quiz, task, task_ru, words, checks=()):
    return {"id": uid, "title": (title, ru), "note": (note, note_ru), "quiz": quiz,
            "task": (task, task_ru), "words": words, "checks": checks}


EMAIL = ("subject", "greeting", "signoff")

COURSES = {
    "basics": {"name": ("Grammar basics (A1-A2)", "Основы грамматики (A1-A2)"), "units": [
        unit("be", "The verb 'to be'", "Глагол to be",
             "I am, you/we/they are, he/she/it is. Negative: add 'not'.",
             "I am, you/we/they are, he/she/it is. Отрицание: добавьте not.",
             "She ___ a doctor.\n* is\n- are\n- am\n\nThey ___ not at home.\n= are\n\n~ I am very happy today",
             "Write a paragraph introducing yourself.", "Напишите абзац о себе.", 30),
        unit("present", "Present simple", "Present simple",
             "Use it for habits. Add -s with he, she and it. Questions use do/does.",
             "Для привычек. С he, she, it добавляется -s. Вопросы с do/does.",
             "He ___ coffee every day.\n* drinks\n- drink\n- drinking\n\n___ you like music?\n= do\n\n~ She does not work on Sundays",
             "Describe your typical day.", "Опишите свой обычный день.", 40),
        unit("articles", "a, an, the", "Артикли a, an, the",
             "'a/an' for one non-specific thing ('an' before a vowel sound). 'the' when we know which one.",
             "a/an: один из многих (an перед гласным звуком). the: известно, какой именно.",
             "I ate ___ apple.\n* an\n- a\n\n___ sun is hot.\n* The\n- A\n- An\n\nHe is ___ honest man.\n= an",
             "Describe your room. Use a, an and the.", "Опишите свою комнату с артиклями.", 30),
    ]},
    "school": {"name": ("High school English (B1)", "Школьный английский (B1)"), "units": [
        unit("past", "Past simple", "Past simple",
             "Finished actions at a past time. Regular verbs add -ed; many are irregular.",
             "Законченные действия в прошлом. Правильные глаголы: -ed; много неправильных.",
             "Yesterday we ___ to the park.\n* went\n- go\n- gone\n\nPast of 'write'?\n= wrote\n\n~ Did you see the film last night",
             "Tell a short story about last weekend.", "Расскажите о прошлых выходных.", 60),
        unit("compare", "Comparing things", "Сравнения",
             "Short adjectives: -er / the -est. Long ones: more / the most.",
             "Короткие: -er / the -est. Длинные: more / the most.",
             "Moscow is ___ than my town.\n* bigger\n- more big\n- biggest\n\nThis is the ___ interesting book.\n= most\n\n~ Summer is warmer than spring",
             "Compare two places you know.", "Сравните два знакомых места.", 60),
        unit("opinion", "Giving an opinion", "Своё мнение",
             "State your view, give two reasons with 'because' or 'also', then conclude.",
             "Мнение, две причины (because, also), затем вывод.",
             "Which word adds a second reason?\n* Also\n- However\n- Although\n\nI think so ___ it saves time.\n= because\n\n~ In my opinion school should start later",
             "Should students wear uniforms? Write your opinion.", "Нужна ли школьная форма?", 80),
    ]},
    "college": {"name": ("College writing (B2)", "Академическое письмо (B2)"), "units": [
        unit("topic", "Paragraph structure", "Структура абзаца",
             "Topic sentence, supporting evidence, explanation, closing sentence.",
             "Тезис, доказательства, объяснение, вывод.",
             "Which sentence states the main idea?\n* The topic sentence\n- The closing example\n- The citation\n\nBest linker for contrast?\n* However\n- Moreover\n- Therefore",
             "Write one paragraph arguing that reading helps language learning.", "Абзац: почему чтение помогает учить язык.", 90),
        unit("perfect", "Present perfect vs past simple", "Present perfect и past simple",
             "Present perfect links to now; past simple has a finished time.",
             "Present perfect связан с настоящим; past simple: время закончено.",
             "I ___ here since 2020.\n* have lived\n- lived\n- live\n\nShe ___ (finish) yesterday.\n= finished\n\n~ Have you ever been to London",
             "Describe what you have achieved this year.", "Что вы сделали за этот год?", 80),
        unit("formal", "Formal style", "Официальный стиль",
             "Avoid contractions and slang. Prefer precise verbs.",
             "Без сокращений и сленга. Точные глаголы.",
             "Most formal?\n* The results do not support this.\n- The results don't back this up.\n- Nope, not true.\n\nFull form of \"can't\"?\n= cannot",
             "Summarise an article or video you found useful.", "Краткое изложение статьи или видео.", 90),
    ]},
    "work": {"name": ("Emails and work (B1-B2)", "Письма и работа (B1-B2)"), "units": [
        unit("request", "Polite requests", "Вежливые просьбы",
             "Could you...? I would be grateful if... End with thanks.",
             "Could you...? I would be grateful if... В конце благодарность.",
             "Most polite?\n* Could you send me the file, please?\n- Send me the file.\n- I want the file.\n\n~ Could you please confirm the time",
             "Email your manager (invented) asking for a day off.", "Письмо начальнику: просьба о выходном.", 50, EMAIL),
        unit("apology", "Apologising", "Извинения",
             "Say what happened, apologise once, offer a fix.",
             "Что случилось, извинение, как исправите.",
             "Choose the best opening.\n* I am sorry for the late reply.\n- Sorry late.\n- You waited, so what.\n\nI apologise ___ the mistake.\n= for",
             "Email a client (invented) about a late delivery.", "Письмо клиенту о задержке.", 60, EMAIL),
        unit("interview", "Job applications", "Отклик на вакансию",
             "Say which role, why you fit, and what you hope happens next.",
             "Какая вакансия, почему вы, что дальше.",
             "I am writing to ___ for the position.\n* apply\n- ask\n- work\n\nI look forward to ___ from you.\n= hearing",
             "Apply for your dream job (invented company).", "Отклик на работу мечты.", 80, EMAIL),
    ]},
    "travel": {"name": ("Travel English (A2-B1)", "Английский для поездок (A2-B1)"), "units": [
        unit("hotel", "At the hotel", "В отеле",
             "I have a reservation. Could I have...? What time is check-out?",
             "I have a reservation. Could I have...? What time is check-out?",
             "I have a ___ for two nights.\n* reservation\n- receipt\n- recipe\n\n~ What time is check out",
             "Email a hotel to book a room.", "Письмо в отель: бронирование.", 40, EMAIL),
        unit("food", "Ordering food", "Заказ еды",
             "I'd like... Could we have the bill, please?",
             "I'd like... Could we have the bill, please?",
             "Ask to pay:\n* Could we have the bill?\n- Give money now.\n- How old is the bill?\n\nI'd ___ the soup, please.\n= like",
             "Write a dialogue between you and a waiter.", "Диалог с официантом.", 50),
        unit("directions", "Directions", "Как пройти",
             "Turn left/right, go straight on, it's next to / opposite...",
             "Turn left/right, go straight on, next to / opposite...",
             "The bank is ___ the school (facing it).\n* opposite\n- between\n- under\n\n~ Go straight on and turn left",
             "Message a friend explaining how to reach your home.", "Объясните другу дорогу к вам.", 40),
    ]},
}

UNITS = {u["id"]: u for c in COURSES.values() for u in c["units"]}

# Four questions per band, easiest first.
PLACEMENT = """I ___ from Russia.
* am
- is
- are

She ___ two cats.
* has
- have
- having

___ you speak English?
* Do
- Are
- Is

There is ___ orange on the table.
* an
- a
- some

We ___ to London last year.
* went
- have gone
- go

This test is ___ than the last one.
* easier
- more easy
- easiest

If it rains, we ___ at home.
* will stay
- would stay
- stayed

You ___ smoke here. It is forbidden.
* mustn't
- don't have to
- needn't

By the time we arrived, the film ___.
* had started
- has started
- was starting

I wish I ___ more time.
* had
- have
- will have

The report ___ by Friday.
* must be finished
- must finish
- must have finish

Hardly ___ sat down when the phone rang.
* had I
- I had
- did I"""

# English word, the Russian word it looks like, real meaning, trap meaning.
FALSE_FRIENDS = [
    ("magazine", "магазин", "журнал", "магазин"),
    ("accurate", "аккуратный", "точный", "опрятный"),
    ("decade", "декада", "десятилетие", "десять дней"),
    ("fabric", "фабрика", "ткань", "фабрика"),
    ("artist", "артист", "художник", "артист театра"),
    ("data", "дата", "данные", "число, дата"),
    ("list", "лист", "список", "лист бумаги"),
    ("velvet", "вельвет", "бархат", "вельвет"),
]

DICTATION = ["I usually get up at seven.", "Could you help me with this, please?",
             "The train leaves in twenty minutes.", "She has never been abroad.",
             "What did you do last weekend?", "I would like a table for two.",
             "If I have time, I will call you.", "They were watching a film when I arrived."]

# Two similar words and the index (0 or 1) of the one that is spoken.
SOUND_PAIRS = [("ship", "sheep", 1), ("bad", "bed", 0), ("wet", "vet", 1), ("think", "sink", 0),
               ("live", "leave", 1), ("hat", "heart", 0), ("work", "walk", 0), ("cap", "cup", 1),
               ("thin", "tin", 0), ("west", "vest", 1)]

# Scripted role-plays: the partner says a line, the learner answers aloud or in writing.
ROLEPLAYS = {
    "cafe": {"title": ("At a café", "В кафе"), "lines": [
        ["Hi there! What can I get you?", "I'd like a coffee, please."],
        ["Small, medium or large?", "A medium one, please."],
        ["Anything to eat?", "Yes, could I have a sandwich?"],
        ["For here or to go?", "For here, thanks."],
        ["That's eight dollars.", "Here you are. Can I pay by card?"]]},
    "airport": {"title": ("At the airport", "В аэропорту"), "lines": [
        ["Good morning. May I see your passport?", "Sure, here it is."],
        ["Are you checking any bags?", "Yes, just one suitcase."],
        ["Window or aisle seat?", "A window seat, please."],
        ["Did you pack the bag yourself?", "Yes, I did."],
        ["Boarding starts at nine, gate twelve.", "Thank you. Where is gate twelve?"]]},
    "interview": {"title": ("Job interview", "Собеседование"), "lines": [
        ["Thanks for coming. Can you tell me about yourself?", "I studied economics and I enjoy working with people."],
        ["Why do you want this job?", "I want to learn and grow with your company."],
        ["What is your greatest strength?", "I am organised and I learn quickly."],
        ["Tell me about a difficulty you solved.", "Once we had a late project, so I made a new plan."],
        ["Do you have any questions for us?", "Yes. What does a typical day look like?"]]},
    "doctor": {"title": ("At the doctor's", "У врача"), "lines": [
        ["Hello. What seems to be the problem?", "I have had a headache since yesterday."],
        ["Do you have a fever?", "No, I don't think so."],
        ["Are you taking any medicine?", "No, I'm not."],
        ["Any allergies?", "I'm not aware of any."],
        ["Come back if it gets worse.", "I will. Thank you, doctor."]]},
}
