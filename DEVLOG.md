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

## Changes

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
Known limits: deleting an item leaves its uploaded file on disk. A voice clip recorded on
some Android or desktop browsers may not play on older iPhones.

### 2026-12-29: First version

- Tutor and student logins, homework with PDF upload, mark as done
