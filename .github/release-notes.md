## What's new in 0.3.11

**🔒 Security fix: please update**
- While DataDojo was open, a website you visited in your browser could send code to DataDojo and have it run on your computer. DataDojo now only accepts requests from its own window, so other websites are refused.
- There's no sign this was ever used, but every earlier version is affected, so update now.

## New in 0.3.10

**⚡ PySpark is fast now**
- Spark starts in the background as soon as you open a PySpark or Spark SQL problem, and stays ready. A Run takes about a third of a second instead of 4 to 10 seconds, and the execution map opens in about a second.

**☁️ Practise on more than one computer**
- Keep your progress in a cloud folder you already use (iCloud Drive, Dropbox, OneDrive or Google Drive): open your profile and choose **Sync progress across computers**. Turn it on with the same folder on each computer and your solved problems, chats, drafts and name follow you. Nothing goes to a DataDojo server.
- Fixed progress that seemed to vanish: your name, chats and drafts were tied to the window's address and could be lost when DataDojo started on a different port. They're now saved in your DataDojo folder too.

**🧩 Recent Interview Experience**
- A new list of questions from real recent interviews and online assessments: top countries by revenue, best movie per genre in stars (SQL), valid bank transfers (PySpark) and a database context manager (Python).

**🧭 Easier to work through a list**
- Every problem shows its **expected output** under the example input.
- **‹ 3 / 25 ›** on a problem moves to the previous or next problem in the list you came from, and ← takes you back to that list.
- Combine filters: pick **Medium** and **Unsolved** to see only the medium problems you haven't solved. Your filters stay when you come back from a problem.
- SQL problems start with just `SELECT * FROM` the main table instead of a half-written query.

## New in 0.3.9

**🧪 Try before you submit**
- **Run** now tries your code on the example input and shows your output next to the expected one. Nothing is graded or saved, so try as often as you like.
- **Submit** runs every test and records your attempt (what Run used to do). Shortcuts: ⌘/Ctrl + Enter runs, ⌘/Ctrl + Shift + Enter submits.
- A new **Scratch** tab next to your solution: query the example tables freely (`SELECT * FROM orders`), poke at DataFrames in PySpark, or try any Python. Your scratch work is kept per problem.
- **Run selection:** highlight part of your code and Run executes just that.
- Your unsubmitted code is kept as a draft, so you can leave a problem and come back to it.

**🤖 NVIDIA coaches**
- Connect your coaches to **NVIDIA**'s hosted models (Nemotron, Kimi, Mistral and more) with an NVIDIA API key. The model list is always current.
- Run **NVIDIA Nemotron 3.5 Lightning** on your own computer with Ollama: free, private, no key needed (about 19 GB; 32 GB of RAM recommended).

**🛠️ Fixes**
- **Connect a coach** now closes the coach popup and opens the setup page, even when the setup page is already behind it.
- **SQL Server on Apple chips:** if Docker runs SQL Server under QEMU, where it always crashes, DataDojo now stops waiting at once and tells you how to turn on Rosetta in Rancher Desktop, Docker Desktop or Colima, instead of spinning for two minutes.

## New in 0.3.8

**🔴 A smarter editor**
- Mistakes are underlined as you type: red for errors, yellow for warnings. Hover to see why. Your code is never run.
- **SQL on DuckDB, SQLite, PostgreSQL and SQL Server:** the real engine checks your query against the problem's tables, so a misspelled column or table is caught before you press Run, with the engine's own message.
- **Run waits for you to fix red errors.** Instead of running code the engine will reject, it lists each error with its line (click to jump there). *Run anyway* is one click away.
- A hint when a missing comma turns a column into a new name (`SELECT id amount`).
- **Spark SQL:** syntax errors are underlined as you type.
- A yellow warning when your query returns different columns from the ones the problem asks for, and when a trailing comma would be rejected by other engines.
- **Python and PySpark:** syntax errors, misspelled names and tables that don't exist are underlined in red; unused variables and imports in yellow.

**✅ Fairer grading**
- SQL answers must return the right column names in the right order, even when the result is empty.
- Problems where order matters (such as a train/test split) no longer accept the parts in the wrong order.

**🗄️ Real SQL Server**
- Practise T-SQL on a real **SQL Server 2022**. Pick it in the engine menu and DataDojo sets it up by itself: it starts Docker, downloads SQL Server once (about 1.5 GB) and starts it in seconds after that. It stops when you quit DataDojo.
- If Docker isn't installed, DataDojo tells you what to install. SQL Server needs macOS 15 or later on a Mac.

**🧪 Real engines only**
- The emulated dialects are gone. DuckDB, SQLite, PostgreSQL, Spark SQL and SQL Server run your SQL exactly as you wrote it, so an error is never hidden by an automatic translation.

**🛠️ More reliable**
- Run always comes back: if something goes wrong you get a clear message instead of a stuck button.
- A missing SQL engine no longer stops Python problems from running.
- Interview answers are graded even when the coach's reply is incomplete; if grading fails you can still assess yourself.

## New in 0.3.7

**✨ A cleaner, calmer DataDojo**
- New look throughout: a clean sans-serif for reading, a code font only where there's code, and neat small labels.
- New logo, app icon and favicon.
- Light mode now keeps DataDojo's blue and amber instead of switching to different colours.
- No more glows or coloured boxes: streaks, progress and buttons are simpler and easier on the eyes.

**🐾 Coaches have their own voice**
- Everything Sensei, Duck, Pip and Sparky say is set in its own typeface, so you can always tell when a coach is talking.

**🏠 A tidier home page**
- Home opens straight on your welcome card, progress and today's review.
- The streak moved out of the top bar and onto the welcome card; a small "built by" badge sits in its place.

**⚡ Faster and smoother**
- Switching between light and dark is instant (it used to stutter, especially over the code editor).
- A new loading screen when DataDojo opens, and no more launch animation to sit through.

**🎮 Brain games**
- Join Size shows its SQL and answers in the code font again, so a 0 never looks like an O.

## New in 0.3.6

**🏞️ Lakehouse: Delta, Databricks & Iceberg**
- 12 new PySpark problems: time travel by version and timestamp, which files VACUUM deletes, Z-order keys, data skipping with file statistics, OPTIMIZE compaction, liquid clustering layout, Change Data Feed, Iceberg hidden partitioning and partition evolution, plus salted skew joins and broadcast joins.
- Problems show **Databricks** and **Iceberg** tags, and a new *Lakehouse* list collects them.
- Some problems check Spark's real plan: the broadcast-join problem only passes when your join is actually broadcast.

**🧩 Spark case studies**
- 22 real situations (a skewed join, a slow table, a bad overwrite, a GDPR delete…): pick what you'd use and see why. Covers skew, broadcast, bucketing, caching, AQE, spill, partitioning, compaction, restores and Iceberg features.

**📓 Notebook-style PySpark**
- Write PySpark the way you would in a notebook: your input tables are already DataFrames, put the answer in `result`. A `solve(spark, ...)` function still works.

**🤖 Coach setup**
- Coach setup shows your current coach with a live check, lets you change the model or switch provider, and keeps your other connections (ChatGPT, Claude, Gemini, API keys, local models) for one-click switching.
- Sign out of ChatGPT, or disconnect any coach, from the same place.
- The model label now shows only next to the coach on problem pages, and local models show there too.

**✨ Also**
- Popups open and change smoothly, without flicker. Fixed the button shine sliding out of buttons on some Macs.

## New in 0.3.5

- **Update from inside the app.** A notification tells you when a new version is out. Click Update and DataDojo downloads it in the background with a progress bar (the coaches race to the finish line while you wait), then restarts when you're ready. Choose Later and it installs the next time you quit.
- **Switch your coach model in one click.** Click the model label on the home page or next to a coach to pick another model from your plan or key: OpenAI, Claude, Gemini or a local model.
- *Updating from 0.3.4 or earlier:* download this version once from the release page; from here on, updates install from inside the app.

## New in 0.3.4

- **See which model your coaches use.** A small label on the home page and next to every coach shows the model and how it's connected, for example "gpt-5.5 · ChatGPT plan". Click it to change.
- When coaching is off, the label says so, and so does the coach's first message.

## New in 0.3.3

**🛠️ Fixes for the desktop app**
- **Opening a problem no longer opens a second DataDojo window** on the setup screen.
- **Sign in with ChatGPT works on Mac.** The last step used to fail with "URLError": the app couldn't check secure connections. It now uses your Mac's own certificates, and if a sign-in fails it says why.
- **Practice without a coach.** Skip the coach setup and you can still solve every problem and run the tests; the coaches tell you they're off and how to turn them on. A name you typed before skipping is kept.

## New in 0.3.2

**⚡ Faster**
- Pages open in about a tenth of a second: problems are read once instead of on every page, and nothing waits on a setup check.
- The execution map opens instantly: it's prepared in the background while you read your test results.
- No more blank window on slow networks: the editor and fonts load in the background, and an "Opening DataDojo…" loader shows from the first moment.

**✨ Smoother**
- The execution map opens with a calm fade and a placeholder in its final shape, so nothing jumps.
- The map's growth chip no longer shows a correct O(n) solution in red.

## New in 0.3.1

**⏱️ Coding rounds**
- On the Interview page, pick SQL, Python, PySpark or ML & AI and a level for a **timed problem with a coach as your interviewer**.
- If your code works but is slower than it needs to be, you're asked to optimise it. Then answer one follow-up question (26 of them, from query plans to RAG evals), graded against a rubric.
- A report scores correctness, efficiency, time and the follow-up out of 100. Past rounds are kept.

**🧠 ML & AI from scratch**
- 18 new problems in plain Python: precision and recall, ROC AUC, log loss, NDCG, scaling and encoding without leakage, k-fold and stratified splits, k-NN, k-means, gradient descent, softmax, cosine search, chunking, BM25 and context packing. 252 problems in total.

**🔁 Your practice**
- The home page shows what's due: problems you struggled with come back after 1, 3 and 7 days, and reviews start from a blank editor.
- Your three weakest patterns, by first-try success, with the next problems to try.

**📈 Will it hold up on real data?**
- In the execution map, time your solution next to the reference on the test data grown to millions of rows, with a plain takeaway: whether it scales, and how fast it slows down if it doesn't. Fold the section away when you don't need it.

**✨ Also**
- The launch intro follows your theme: light mode gets a light intro.
- The map's verdict no longer calls a correct O(n) solution slower than the reference.

## New in 0.3.0

**🗺️ Execution map**
- After you solve a problem, **See execution map** shows what the engine actually did, next to the reference solution, with a one-line verdict.
- **PySpark:** stages, shuffles and narrow vs wide steps, planned as on big data. **SQL:** DuckDB's steps with real row counts and timing. **Python:** how often each line ran and how your code grows (O(n) vs O(n²)).
- Click any step to inspect it and see what fed into it. Click a row count to see the actual rows that passed through.

**🔑 Coaches**
- **Sign in instead of pasting a key:** with your Anthropic account, ChatGPT plan, or Google Cloud.
- The model list is always current: new models appear and retired ones disappear on their own, and a retired model you picked switches to its newest sibling.
- **New chat** clears a coach conversation and starts fresh.

**✨ Workspace**
- **Format** your code (Shift + Alt + F): black for Python and PySpark, and your engine's own SQL dialect.
- Results show **column names** for expected and actual output, and a bar with one segment per test.
- Hints reveal one at a time; problems are numbered in every list.
- SQL Server, Oracle and Snowflake syntax translate more reliably (recursive CTEs, `+` for joining text), and the coach steps in when the automatic translation can't.
- A **launch intro**: the logo draws itself in light when you open DataDojo (click to skip). DataDojo now starts in the dark theme; fresh icons, slimmer scrollbars, and no flicker when scrolling the home page.

## New in 0.2.1

- **Easier updates:** the Update button now shows what's new and downloads the right installer for your computer in one click.
- **Clearer microphone button** for spoken interview answers, with an obvious recording state.
- Sensei says **"Up late?"** after midnight instead of "Good morning".

## New in 0.2.0

**🎙️ Interview practice**
- Mock interviews and topic drills for **Data Engineer, AI Engineer, ML Engineer and Data Analyst**, at entry, mid or senior level (243 questions).
- **Answer out loud or type.** Your words appear as you speak, transcribed on your own computer; audio never leaves it.
- Sensei grades every answer point by point, shows what to improve and gives a suggested answer, plus pace and filler-word feedback. A report at the end, and a cheatsheet per role.

**🤖 AI System Design**
- A new section on production GenAI: RAG, fine-tuning, evals, observability, caching, feedback loops and guardrails.

**✨ Workspace**
- The solution popup now has Copy, an AI walkthrough, and "Ask the coach about it".
- Drag to resize the problem, editor, coach and results panels; close the results panel.
- The heatmap shows each month separately, with the date on hover. New Practice menu in the top bar.
- No more flicker when switching pages, and refresh keeps your place.

## How to update

- **Desktop app:** download the installer for your computer below and open it. On Mac, drag DataDojo into Applications and replace the old one.
- **Terminal install:** `uv tool upgrade datadojo`, then start `datadojo` again.

Your progress, settings and history are kept.
