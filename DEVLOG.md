# Devlog

## Approval board

Big changes wait here until you say yes. Reply in chat with the number, for example "approve 2, skip 4".

| # | Suggestion | Why | What it involves | Status |
|---|---|---|---|---|
| 1 | Make the GitHub repo private | It will hold your teaching project | A setting only you can change | Waiting for you |
| 2 | Put the site online | Nobody can use it until then | Pick a host that keeps the database and uploads; may cost money | Waiting for you |
| 3 | Keep the name "Say it!" / «Скажи!» | I chose it without asking | Easy to rename | Waiting for you |
| 4 | Lesson and homework reminders (email or Telegram) | Fewer missed lessons | An outside service and students' contact details | Waiting for you |
| 5 | AI speaking partner and writing feedback | Practice between lessons | A paid AI service; student text leaves the site | Waiting for you |
| 6 | Lesson packages and payment tracking | See who has paid | Storing payment records (no card numbers) | Waiting for you |
| 7 | Install as a phone app icon | Quicker to open | Small change, best after item 2 | Waiting for you |
| 8 | AI grammar correction for writing tasks | Today's checks only look at length and layout | A paid AI service; student text leaves the site | Waiting for you |
| 9 | Let you build your own courses in the site | Only the five built-in courses can be switched now | A new editor and database tables | Waiting for you |
| 10 | Put your name, photo, short bio and a contact button on the front page | An official site says who teaches | I need those details from you; they become public | Waiting for you |
| 11 | Show lesson prices on the front page | Visitors will ask | Your prices and payment terms | Waiting for you |
| 12 | Buy a domain name | Looks official | Yearly cost, after item 2 | Waiting for you |
| 13 | A teacher reviews the 500 auto-built drills, or we hand-write more varied ones | They repeat the same sentence patterns | Your time, or a paid AI service | Waiting for you |
| 14 | Make ChatGPT-style lessons inside the site | No copy and paste | A paid AI service | Waiting for you |
| 15 | Video built into the page, with no outside sign-in | Smoother calls | A paid video service (for example 8x8 JaaS) | Waiting for you |
| 16 | Phone notifications for new messages and calls | Students may miss an invite | Best after item 2 | Waiting for you |
| 17 | Vocabulary and reading drills per level | Today's drills are grammar only | New original content to write and check | Waiting for you |

## Changes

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
