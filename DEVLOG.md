# Devlog

## Approval board

Big changes wait here until you say yes. Reply in chat with the number, for example "approve 2, skip 4".

| # | Suggestion | Why | What it involves | Status |
|---|---|---|---|---|
| 1 | Make the GitHub repo private | It will hold your teaching project | A setting only you can change | Approved: you need to do it (GitHub setting) |
| 2 | Put the site online | Nobody can use it until then | Pick a host that keeps the database and uploads; may cost money | Not yet |
| 3 | Keep the name "Say it!" / «Скажи!» | I chose it without asking | Easy to rename | Approved: name kept |
| 4 | Lesson and homework reminders (email or Telegram) | Fewer missed lessons | An outside service and students' contact details | Built (email). Needs a mail account after item 2 |
| 5 | AI speaking partner and writing feedback | Practice between lessons | A paid AI service; student text leaves the site | Approved. Partly built: scripted role-play, no AI (see 30 Dec notes) |
| 6 | Lesson packages and payment tracking | See who has paid | Storing payment records (no card numbers) | Declined |
| 7 | Install as a phone app icon | Quicker to open | Small change, best after item 2 | Built. Works once online |
| 8 | AI grammar correction for writing tasks | Today's checks only look at length and layout | A paid AI service; student text leaves the site | Built (LanguageTool) |
| 9 | Let you build your own courses in the site | Only the five built-in courses can be switched now | A new editor and database tables | Built |
| 10 | Put your name, photo, short bio and a contact button on the front page | An official site says who teaches | I need those details from you; they become public | Not yet |
| 11 | Show lesson prices on the front page | Visitors will ask | Your prices and payment terms | Built. Type your prices in Settings |
| 12 | Buy a domain name | Looks official | Yearly cost, after item 2 | Not yet: no domain |
| 13 | A teacher reviews the 500 auto-built drills, or we hand-write more varied ones | They repeat the same sentence patterns | Your time, or a paid AI service | Done: free review and report button |
| 14 | Make ChatGPT-style lessons inside the site | No copy and paste | A paid AI service | Declined for now |
| 15 | Video built into the page, with no outside sign-in | Smoother calls | A paid video service (for example 8x8 JaaS) | Built, free version |
| 16 | Phone notifications for new messages and calls | Students may miss an invite | Best after item 2 | Approved. Email notices built; true push waits for item 2 |
| 17 | Vocabulary and reading drills per level | Today's drills are grammar only | New original content to write and check | Waiting for you |

## Changes

### 2026-12-30: Your approvals

- Video call inside the site, one to one, free, no sign-in (Jitsi kept as backup and for group class)
- Grammar check button on writing tasks (LanguageTool free service)
- Role-play practice: four scripted scenes with optional voice typing. It is not AI.
- Course builder for your own units
- Price box in Settings; shown publicly only when you fill it in
- Email notices and lesson reminders (off until a mail account is set up)
- Home screen icon for phones
- Drill review: tightened questions where a second tense was also correct; added a
  report button. I checked patterns and samples, not all 500 drills one by one.

Why no AI partner: the free Gemini API is not offered in Russia or Belarus, and free use
may be used for training. A real AI partner needs a paid service that is allowed where
your students are.

Why email, not Telegram: Telegram is blocked in Russia.

Watch out: LanguageTool's free service forbids automated use. It is only called when a
person presses the button. If usage grows, use their paid plan or run our own copy.

Tested: video both ways between two browsers on one machine. Not tested: real networks,
phones, real email, or live LanguageTool replies.

### 2026-12-30: Level drills, lesson builder, video calls

- 500 drills: levels A1, A2, B1, B2, C1 with 100 each, 10 questions per drill
  (choice, fill in the blank, word order, listen and type). Grammar only, built
  automatically from sentence patterns, not individually hand-written.
- Tutor chooses which drill levels each student can open
- Lesson builder: instructions to copy into ChatGPT, paste or .txt upload, preview,
  new listen-and-type question type
- Video calls: a private room per student and one class room on meet.jit.si (opens in a new tab;
  you asked for this early build). Invite a student from chat.
- Chat now updates by itself

Not checked: a real video call, and whether meet.jit.si works from your students' location.

### 2026-12-30: Public front page, practice tools, cleaner design

- Front page with a try-it question, course list, how it works and common questions
- Public level check (12 questions, nothing saved), privacy page, "not found" page
- Practise section: mistake notebook, false friends, dictation, sound pairs, letter to future you
- Progress page with badges; tutor sees what students get wrong
- Drawn icons instead of emoji menu, five-tab phone menu, desktop menu, site icon
- Fix: deleting homework or library items now removes their files
- No reviews, student numbers or results are claimed anywhere

Check before launch: the privacy text, and the Russian wording. The privacy text is a plain
description, not legal advice. Not checked: how the listening voices sound on a real phone.

### 2026-12-30: Courses, interactive tasks, textbook finder

- New Learn tab with five courses to switch between, 15 units, and a test per course
- Exercises: multiple choice, typed answer, put the words in order
- A writing or email task for every unit, with word count, saved draft and basic checks
- Tutor grades and comments on writing
- Textbook page: two free open books, plus Open Library catalog search
  (the search words go from the visitor's browser to openlibrary.org)
- Lessons are original and short. No copyrighted textbook content was copied.
  Please read through `content.py`, including the Russian text, before students see it.

Not checked: live Open Library search (blocked here; tested with a stand-in reply).

### 2026-12-29: Big feature and design update

- New look: conversation bubbles, bottom tabs, dark mode
- Named the site "Say it!" (see board item 3)
- English and Russian interface switch
- Home screen with streak, points, level and phrase of the day
- Lessons: scheduling, weekly repeats, time zones, call links, notes, calendar file
- Homework: student answers with file or audio, tutor grade and comment, delete
- Quizzes: multiple choice and typed answers, auto-graded
- Flashcards: spaced repetition with a listen button
- Library grouped by class: text, links, pictures, audio, video, PDF
- Chat with voice recording
- Security: login attempt limit, password change and reset, security headers
- Split the code into `core.py` and `features/`; upgrades a first-version database in place
- Tests went from 6 to 16

Not checked: a real iPhone (tested in a phone-sized Chrome window only).
Known limits: A voice clip recorded on
some Android or desktop browsers may not play on older iPhones.

### 2026-12-29: First version

- Tutor and student logins, homework with PDF upload, mark as done
