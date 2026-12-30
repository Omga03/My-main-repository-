"""Level drills built from controlled sentence patterns: 5 levels x 100 drills x 10 questions.

Drill (level, number) is always the same, so scores stay meaningful.
"""
import random

# base, he/she form, past, participle, -ing, rest of the sentence
VERBS = [tuple(x.split("|")) for x in ["make|makes|made|made|making|breakfast", "read|reads|read|read|reading|a book", "write|writes|wrote|written|writing|a letter", "drink|drinks|drank|drunk|drinking|coffee", "eat|eats|ate|eaten|eating|an apple", "drive|drives|drove|driven|driving|to work", "play|plays|played|played|playing|tennis", "watch|watches|watched|watched|watching|a film", "study|studies|studied|studied|studying|English", "cook|cooks|cooked|cooked|cooking|dinner", "clean|cleans|cleaned|cleaned|cleaning|the house", "open|opens|opened|opened|opening|a window", "buy|buys|bought|bought|buying|bread", "take|takes|took|taken|taking|a taxi", "sing|sings|sang|sung|singing|a song", "swim|swims|swam|swum|swimming|in the sea", "run|runs|ran|run|running|in the park", "send|sends|sent|sent|sending|a message", "speak|speaks|spoke|spoken|speaking|Russian", "do|does|did|done|doing|the shopping", "wash|washes|washed|washed|washing|the car", "learn|learns|learned|learned|learning|new words", "call|calls|called|called|calling|a friend", "ride|rides|rode|ridden|riding|a bike", "paint|paints|painted|painted|painting|the wall", "feed|feeds|fed|fed|feeding|the cat", "order|orders|ordered|ordered|ordering|pizza", "wear|wears|wore|worn|wearing|a hat", "draw|draws|drew|drawn|drawing|a map", "fix|fixes|fixed|fixed|fixing|the computer", "catch|catches|caught|caught|catching|the bus", "meet|meets|met|met|meeting|a client", "choose|chooses|chose|chosen|choosing|a present", "give|gives|gave|given|giving|a speech", "bring|brings|brought|brought|bringing|a cake", "sell|sells|sold|sold|selling|flowers"]]

# subject, kind: 1 = I, 3 = he/she, 2 = plural or you
SUBJECTS = [("I", 1), ("You", 2), ("We", 2), ("They", 2), ("He", 3), ("She", 3), ("Anna", 3),
            ("My brother", 3), ("Our teacher", 3), ("The students", 2)]


def mid(subject):
    return subject if subject in ("I", "Anna") else subject[0].lower() + subject[1:]


def by(kind, i, she, they):
    return {1: i, 3: she, 2: they}[kind]


def item(stem, answer, wrong, hint="", context="", also=()):
    wrong = [w for w in dict.fromkeys(wrong) if w != answer and w not in also]
    return {"stem": stem, "answer": answer, "also": list(also), "wrong": wrong[:3],
            "hint": hint, "context": context}


def pick(r):
    return r.choice(SUBJECTS), r.choice(VERBS)


def be(r):
    s, k = r.choice(SUBJECTS)
    if s == "The students":
        place = r.choice(["at school", "here", "in the room", "ready"])
    else:
        place = r.choice(["at home", "at work", "here", "in the park", "tired", "happy", "ready", "busy"])
    answer = by(k, "am", "is", "are")
    return item(f"{s} ___ {place} now.", answer, ["am", "is", "are", "be"], "be")


def present(r):
    (s, k), (base, third, _, _, ing, rest) = pick(r)
    when = r.choice(["every day", "every week", "on Sundays", "very often"])
    return item(f"{s} ___ {rest} {when}.", third if k == 3 else base, [third, base, ing, "to " + base], base)


def question(r):
    (s, k), (base, _, _, _, _, rest) = pick(r)
    answer = "Does" if k == 3 else "Do"
    return item(f"___ {mid(s)} {base} {rest} every day?", answer, ["Do", "Does", "Is", "Are"], "do")


def negative(r):
    (s, k), (base, third, _, _, _, rest) = pick(r)
    aux, other = ("doesn't", "don't") if k == 3 else ("don't", "doesn't")
    full = "does not" if k == 3 else "do not"
    return item(f"{s} ___ {rest} on Mondays.", f"{aux} {base}",
                [f"{other} {base}", f"not {third}", f"isn't {base}"], "not " + base, also=[f"{full} {base}"])


def article(r):
    frame = r.choice(["I need", "She wants", "He has", "We can see", "Tom is looking for", "There is"])
    article_, noun = r.choice([("an", "apple"), ("an", "egg"), ("an", "umbrella"), ("an", "orange"),
                               ("an", "onion"), ("an", "envelope"), ("an", "old photo"), ("an", "interesting book"),
                               ("a", "banana"), ("a", "sandwich"), ("a", "ticket"), ("a", "uniform"),
                               ("a", "useful app"), ("a", "new phone"), ("a", "chair"), ("a", "towel")])
    return item(f"{frame} ___ {noun}.", article_, ["a", "an", "two"], "a / an")


def plural(r):
    one, many = r.choice([x.split(":") for x in ["box:boxes", "bus:buses", "baby:babies", "knife:knives", "man:men", "woman:women", "child:children", "tooth:teeth", "foot:feet", "mouse:mice", "tomato:tomatoes", "city:cities", "leaf:leaves", "watch:watches", "dish:dishes", "key:keys", "day:days", "person:people"]])
    frame = r.choice(["I can see", "There are", "The picture shows"])
    number = r.choice(["two", "three", "four", "five", "six"])
    return item(f"{frame} {number} ___.", many, [one + "s", one, one + "es", many + "es"], one)


def past(r):
    (s, _), (base, third, simple, part, _, rest) = pick(r)
    when = r.choice(["Yesterday", "Last week", "Two days ago", "Last Friday"])
    return item(f"{when} {mid(s)} ___ {rest}.", simple, [base, third, part, "was " + base], base)


def now(r):
    (s, k), (base, _, _, _, ing, rest) = pick(r)
    aux = by(k, "am", "is", "are")
    wrong = [f"{by(k, 'is', 'are', 'is')} {ing}", f"{aux} {base}", ing]
    return item(f"{s} ___ {rest}.", f"{aux} {ing}", wrong, base,
                r.choice(["Look!", "Right now:", "At the moment:"]))


def going(r):
    (s, k), (base, _, _, _, ing, rest) = pick(r)
    aux = by(k, "am", "is", "are")
    when = r.choice(["tomorrow", "next week", "tonight", "on Saturday"])
    return item(f"{s} ___ {rest} {when}.", f"{aux} going to {base}",
                [f"going to {base}", f"{aux} going {base}", f"{aux} go to {ing}"], f"going to + {base}")


def compare(r):
    noun = r.choice(["bag", "phone", "computer", "bike", "suitcase", "chair"])
    other = r.choice(["yours", "his", "hers", "the old one"])
    adj, comp = r.choice([("heavy", "heavier"), ("cheap", "cheaper"), ("new", "newer"), ("big", "bigger"),
                          ("small", "smaller"), ("old", "older"), ("expensive", "more expensive"),
                          ("beautiful", "more beautiful"), ("useful", "more useful")])
    if other == "the old one" and adj in ("old", "new"):
        other = "yours"
    return item(f"My {noun} is ___ than {other}.", comp,
                [adj, "more " + adj, adj + "er", "most " + adj], adj)


def preposition(r):
    frame = r.choice(["We met", "She called me", "The shop opened", "He arrived"])
    prep, when = r.choice([("at", "seven o'clock"), ("at", "noon"), ("at", "midnight"), ("at", "night"),
                           ("on", "Monday"), ("on", "Friday evening"), ("on", "5 May"), ("on", "my birthday"),
                           ("in", "July"), ("in", "2020"), ("in", "winter"), ("in", "the morning"),
                           ("in", "the afternoon")])
    return item(f"{frame} ___ {when}.", prep, ["in", "on", "at"], "in / on / at")


def perfect(r):
    (s, k), (base, _, simple, part, ing, rest) = pick(r)
    aux = "has" if k == 3 else "have"
    if r.random() < 0.5:
        return item(f"{s} ___ {rest} yesterday.", simple, [f"{aux} {part}", base, f"was {ing}"], base)
    other = "have" if k == 3 else "has"
    return item(f"{s} ___ {rest} three times so far this week.", f"{aux} {part}",
                [f"{other} {part}", f"{aux} {base}" if base != part else f"is {part}", f"is {ing}"], base)


def since_for(r):
    frame = r.choice(["I have lived here", "She has worked there", "We have known him", "He has studied English"])
    answer, when = r.choice([("since", "2019"), ("since", "May"), ("since", "Monday"), ("since", "last summer"),
                             ("since", "I was twenty"), ("since", "Christmas"), ("since", "January"),
                             ("for", "two years"), ("for", "six months"), ("for", "a long time"),
                             ("for", "three weeks"), ("for", "ages"), ("for", "five days"), ("for", "a decade")])
    return item(f"{frame} ___ {when}.", answer, ["since", "for", "from", "during"], "since / for")


def pattern(r):
    s, k = r.choice(SUBJECTS)
    base, _, _, _, ing, rest = r.choice(VERBS)
    verb, third, needs_ing = r.choice([("enjoy", "enjoys", True), ("avoid", "avoids", True),
                                       ("finish", "finishes", True), ("keep", "keeps", True),
                                       ("want", "wants", False), ("decide", "decides", False),
                                       ("hope", "hopes", False), ("plan", "plans", False),
                                       ("promise", "promises", False)])
    answer, wrong = (ing, "to " + base) if needs_ing else ("to " + base, ing)
    return item(f"{s} {third if k == 3 else verb} ___ {rest}.", answer, [wrong, base, "for " + ing], base)


def first_if(r):
    (s, _), (base, third, simple, _, _, rest) = pick(r)
    cond = r.choice(["If there is time later", "If nothing changes", "If everything goes well tomorrow"])
    return item(f"{cond}, {mid(s)} ___ {rest}.", f"will {base}", [f"would {base}", third, simple], f"{base}, first conditional")


def past_cont(r):
    (s, k), (base, _, _simple, _, ing, rest) = pick(r)
    was, were = ("was", "were") if k != 2 else ("were", "was")
    event = r.choice(["when the phone rang", "when I arrived", "when the lights went out"])
    return item(f"{s} ___ {rest} {event}.", f"{was} {ing}", [f"{were} {ing}", f"is {ing}", f"{was} {base}"], f"{base}, past continuous")


def second_if(r):
    (s, _), (base, _, simple, part, _, rest) = pick(r)
    cond = r.choice(["If there were more time", "If life were easier", "If nobody needed help"])
    return item(f"{cond}, {mid(s)} ___ {rest}.", f"would {base}", [f"will {base}", simple, f"would have {part}"], f"{base}, second conditional")


def third_if(r):
    (s, _), (base, _, _simple, part, _, rest) = pick(r)
    cond = r.choice(["If there had been time", "If the day had been free", "If someone had asked"])
    return item(f"{cond}, {mid(s)} ___ {rest}.", f"would have {part}",
                [f"would {base}", f"will have {part}", f"had {part}"], f"{base}, third conditional")


def passive(r):
    thing, plural_, verb, part = r.choice([
        ("The emails", True, "send", "sent"), ("The rooms", True, "clean", "cleaned"),
        ("Dinner", False, "cook", "cooked"), ("The reports", True, "write", "written"),
        ("The cars", True, "wash", "washed"), ("Bread", False, "bake", "baked"),
        ("The tickets", True, "sell", "sold"), ("The plants", True, "water", "watered"),
        ("The office", False, "open", "opened"), ("The door", False, "lock", "locked"),
        ("The invoice", False, "check", "checked"), ("The computers", True, "check", "checked"),
        ("Lunch", False, "serve", "served")])
    when, aux, other = r.choice([("every day", "are" if plural_ else "is", "is" if plural_ else "are"),
                                 ("yesterday", "were" if plural_ else "was", "was" if plural_ else "were"),
                                 ("tomorrow", "will be", "will")])
    where = r.choice(["", " by our team", " at the main building"])
    return item(f"{thing} ___{where} {when}.", f"{aux} {part}", [f"{other} {part}", part, f"{aux} {verb}"],
                f"{verb}, passive")


def reported(r):
    s = r.choice(["He", "She"])
    base, third, simple, part, ing, rest = r.choice(VERBS)
    direct, answer, wrong = r.choice([
        (f"I {base} {rest}.", simple, [third, f"will {base}", f"has {part}"]),
        (f"I am {ing} {rest}.", f"was {ing}", [f"am {ing}", f"is being {part}", f"were {ing}"]),
        (f"I will {base} {rest}.", f"would {base}", [f"will {base}", f"would {ing}", f"will have {part}"])])
    return item(f"{s} said that {mid(s)} ___ {rest}.", answer, wrong, f"{base}, one tense back",
                f"{s} said: “{direct}”")


def past_perfect(r):
    (s, k), (base, third, _, part, ing, rest) = pick(r)
    start = r.choice(["By the time I arrived", "Before the meeting started", "Before noon that day"])
    return item(f"{start}, {mid(s)} ___ {rest}.", f"had {part}",
                [f"has {part}", f"have {part}", third if k == 3 else base, f"was {ing}"], f"{base}, past perfect")


def inversion(r):
    (s, _), (base, _, _simple, part, _, rest) = pick(r)
    start, end = r.choice([("Hardly", "when"), ("No sooner", "than"), ("Scarcely", "when")])
    event = r.choice(["the phone rang", "the guests arrived", "the power failed"])
    who = mid(s)
    return item(f"{start} ___ {rest} {end} {event}.", f"had {who} {part}",
                [f"{who} had {part}", f"did {who} {part}", f"has {who} {part}"], f"{who} / {base}")


def wish(r):
    (s, _), (base, _, _simple, part, _, rest) = pick(r)
    who = mid(s)
    mine = "I wish I" if s == "I" else f"If only {who}"
    return item(f"{mine} ___ {rest}.", f"had {part}", [f"have {part}", f"would {base}", f"did {base}"],
                base, f"{s} didn't {base} {rest}, and it is a pity.")


def mixed(r):
    (s, _), (base, _, _simple, part, ing, rest) = pick(r)
    cond = r.choice(["If there had been no delay", "If the plan had not changed", "If we had left on time"])
    return item(f"{cond}, {mid(s)} ___ {rest} right now.", f"would be {ing}",
                [f"would have {part}", f"will be {ing}", f"had been {ing}"], f"{base}, result happening now")


def deduce(r):
    (s, _), (base, _, _simple, part, _, rest) = pick(r)
    modal, why = r.choice([("must", "I am almost certain."), ("might", "It is possible, but I don't know."),
                           ("can't", "It is impossible."), ("should", "It was the right thing, but it didn't happen.")])
    others = [f"{m} have {part}" for m in ("must", "might", "can't", "should") if m != modal]
    return item(f"{s} ___ {rest} earlier.", f"{modal} have {part}", others, f"{modal} + {base}", why)


def participle(r):
    (s, _), (base, _, _simple, part, ing, rest) = pick(r)
    end = r.choice(["left the house", "went to bed", "felt much better", "checked the time"])
    return item(f"___ {rest}, {mid(s)} {end}.", f"Having {part}", [f"Have {part}", f"Had {part}", f"Has {ing}"],
                f"{base}: one action finished first")


LEVELS = {
    "a1": (("A1 Beginner", "A1 Начальный"), [be, present, question, negative, article, plural]),
    "a2": (("A2 Elementary", "A2 Базовый"), [past, now, going, compare, preposition]),
    "b1": (("B1 Intermediate", "B1 Средний"), [perfect, since_for, pattern, first_if, past_cont]),
    "b2": (("B2 Upper intermediate", "B2 Выше среднего"), [second_if, third_if, passive, reported, past_perfect]),
    "c1": (("C1 Advanced", "C1 Продвинутый"), [inversion, wish, mixed, deduce, participle]),
}
TOPICS = {
    be: ("to be", "глагол to be"), present: ("Present simple", "Present simple"), question: ("Questions", "Вопросы"),
    negative: ("Negatives", "Отрицания"), article: ("a or an", "a или an"), plural: ("Plurals", "Множественное число"),
    past: ("Past simple", "Past simple"), now: ("Present continuous", "Present continuous"),
    going: ("going to", "going to"), compare: ("Comparatives", "Сравнения"), preposition: ("in, on, at", "in, on, at"),
    perfect: ("Present perfect or past", "Present perfect или past"), since_for: ("since and for", "since и for"),
    pattern: ("Verb + -ing or to", "-ing или to"), first_if: ("First conditional", "Условные 1"),
    past_cont: ("Past continuous", "Past continuous"), second_if: ("Second conditional", "Условные 2"),
    third_if: ("Third conditional", "Условные 3"), passive: ("Passive", "Пассив"),
    reported: ("Reported speech", "Косвенная речь"), past_perfect: ("Past perfect", "Past perfect"),
    inversion: ("Inversion", "Инверсия"), wish: ("wish and if only", "wish и if only"),
    mixed: ("Mixed conditionals", "Смешанные условные"), deduce: ("Modals about the past", "Модальные о прошлом"),
    participle: ("Participle clauses", "Причастные обороты"),
}
PER_LEVEL, SIZE = 100, 10


def topic(level, number):
    makers = LEVELS[level][1]
    return TOPICS[makers[(number - 1) % len(makers)]]


def drill(level, number):
    """Ten questions: five choice, three typed, one word order, one listening."""
    makers = LEVELS[level][1]
    make = makers[(number - 1) % len(makers)]
    r = random.Random(f"{level}-{number}")
    items, seen = [], set()
    while len(items) < SIZE:
        new = make(r)
        key = (new["context"], new["stem"], new["answer"])
        if key not in seen:
            seen.add(key)
            items.append(new)
    questions = []
    for i, x in enumerate(items):
        right = [x["answer"], *x["also"]]
        full = x["stem"].replace("___", x["answer"])
        full = full[0].upper() + full[1:]
        prompt = f"{x['context']} {x['stem']}".strip()
        if i < 5:
            options = [x["answer"], *x["wrong"]]
            r.shuffle(options)
            questions.append({"q": f"{prompt} ({x['hint']})", "options": options, "right": [x["answer"]]})
        elif i < 8:
            questions.append({"q": f"{prompt} ({x['hint']})", "options": [], "right": right})
        elif i == 8:
            questions.append({"q": "", "options": [], "right": [full], "chips": sorted(full.split(), key=str.lower)})
        else:
            questions.append({"q": "", "options": [], "right": [full], "listen": full})
    return questions
