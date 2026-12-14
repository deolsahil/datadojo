# DataDojo

**Practice for Data and AI interviews like it's the real thing: SQL, Python, PySpark, AI and ML, with friendly AI coaches.**

DataDojo runs entirely on your own computer: 264 coding problems (SQL, Python, PySpark, and ML & AI from scratch) graded by real engines, 22 Spark and lakehouse case studies (Databricks, Delta, Iceberg), mock interviews
for Data Engineer, AI Engineer, ML Engineer and Data Analyst roles that you can answer out loud, a System Design
course (data systems and production AI, 40 lessons and case studies), brain games, streaks and a heatmap.
Coaches (Sensei, Duck, Pip and Sparky) give hints instead of answers, powered by your own API key or account sign-in
(Claude, OpenAI, Gemini or NVIDIA) or a free local model through Ollama (Gemma or NVIDIA Nemotron).

## Download

**[deolsahil.github.io/datadojo](https://deolsahil.github.io/datadojo/)**, or grab the latest installer directly:

| Mac (Apple Silicon) | Mac (Intel) | Windows |
|---|---|---|
| [DataDojo-macOS-arm64.dmg](https://github.com/deolsahil/datadojo/releases/latest/download/DataDojo-macOS-arm64.dmg) | [DataDojo-macOS-x64.dmg](https://github.com/deolsahil/datadojo/releases/latest/download/DataDojo-macOS-x64.dmg) | [DataDojo-Windows-Setup.exe](https://github.com/deolsahil/datadojo/releases/latest/download/DataDojo-Windows-Setup.exe) |

The installers aren't code-signed yet, so the first open needs one extra click:

- **macOS:** open DataDojo, click **Done** on the warning, then **System Settings → Privacy & Security → Open Anyway**.
- **Windows:** on the SmartScreen prompt click **More info → Run anyway**.

The app opens in its own window. PySpark (about 350 MB) downloads itself the first time you open a PySpark problem.

## Install from the terminal (Mac, Windows, Linux)

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/) (one command; it manages Python for you).
2. Install DataDojo:

       uv tool install git+https://github.com/deolsahil/datadojo

3. Start it:

       datadojo

   Your browser opens at `http://127.0.0.1:8517`. The first launch walks you through setup: your
   name, and what powers the coaches (paste an API key, or run Gemma locally with Ollama).

Update later with `uv tool upgrade datadojo`.

### Optional extras

| For | Install | Notes |
|---|---|---|
| PySpark problems | Java 11 or 17 | e.g. `brew install openjdk@17`, or any JDK on your `PATH` / `JAVA_HOME` |
| Local AI coach | [Ollama](https://ollama.com/download) | setup offers Gemma 2 in 2B / 9B / 27B and downloads it for you |
| Real PostgreSQL engine | PostgreSQL 14+ (`pg_ctl`, `initdb` on `PATH`) | DataDojo runs its own private instance; your databases are never touched |
| Spoken interview answers | nothing | the Interview page offers a one-time ~300 MB download of local Whisper speech-to-text |

SQL on DuckDB and SQLite, and all Python problems, need nothing extra.

## Privacy

- Everything runs locally and listens only on `127.0.0.1`.
- Your progress, settings and API key live in your user data folder
  (`~/Library/Application Support/DataDojo` on macOS, `%APPDATA%\DataDojo` on Windows,
  `~/.local/share/datadojo` on Linux; override with `DATADOJO_HOME`). The settings file is readable only by you.
- An API key is sent only to the provider it belongs to. With Ollama, nothing leaves your machine.
- Spoken interview answers are transcribed on your computer (Whisper); the audio is never uploaded or kept.
- Reviews and mistake reports are saved locally; you can optionally send them to this repo as a GitHub issue.
- The editor, fonts and diagrams load from public CDNs, so an internet connection makes things look their best.

## What's inside

- **SQL, Python, PySpark and ML & AI** problems grouped by pattern, plus curated lists, including *SQL End-to-End 43*
  (from [sql-end-to-end-questions](https://github.com/deolsahil/sql-end-to-end-questions)) and *Lakehouse: Delta,
  Databricks & Iceberg* (time travel, VACUUM, OPTIMIZE, Z-order, liquid clustering, Iceberg partitions).
- **Spark case studies:** a real situation (a skewed join, a slow table, a bad overwrite), pick the right fix, and
  see why. Some problems check Spark's actual plan, so they only pass with the technique they teach.
- **Real engines only:** DuckDB, SQLite, PostgreSQL, Spark SQL and SQL Server 2022 run your SQL as written (no dialect
  translation), so a query that passes is one that engine really accepts. SQL Server runs in Docker: pick it and DataDojo
  starts Docker, downloads SQL Server once (about 1.5 GB) and runs it for you; Python 3.10 to 3.15; PySpark 3.4 to 4.x.
- **Coaching workspace:** six-stage coach chat, timer, hints, submissions, and "Report a mistake" on every problem.
- **Execution map:** after a solve, see what the engine did next to the reference solution: Spark stages and shuffles,
  SQL steps with row counts, Python line counts and growth. Click any step for the rows that passed through it.
- **Format code** in the editor: black for Python and PySpark, sqlglot in your engine's SQL dialect.
- **Will it hold up on real data?** Time your solution next to the reference on the test data grown to millions of
  rows (or 256k items in Python), with a plain takeaway on how it scales.
- **Coding rounds:** a timed problem with a coach as interviewer, a push to optimise slow code, one graded follow-up
  question and a score out of 100.
- **Your practice:** problems you struggled with come back for review after 1, 3 and 7 days, and your weakest
  patterns are shown with what to try next.
- **Interview practice:** mock interviews and topic drills for Data Engineer, AI Engineer, ML Engineer and Data
  Analyst at entry, mid or senior level. Speak or type; each answer is graded point by point against a rubric, with
  what to improve, delivery feedback and a suggested answer, a report at the end, and a cheatsheet per role.
- **System Design:** AI system design (RAG, fine-tuning, evals, observability, caching, feedback loops, guardrails),
  plus data fundamentals, modeling, reliability, building blocks and 12 full case studies, with diagrams, quizzes
  and a coach that has read the page.
- **Brain games:** Guess the Output, Join Size, Spot the Bug, Big-O Sprint.
- Midnight (dark) and Sakura (light) themes; DataDojo starts dark, and remembers the one you pick.

Mascots are [blobatar](https://blobatar.dev) creatures (MIT). Problem statements are written in DataDojo's own
words; where a problem follows a well-known public one, it links to the source.

## Development

    git clone https://github.com/deolsahil/datadojo && cd datadojo
    uv run datadojo                    # run from source
    uv run datadojo check              # every reference solution passes its tests; every starter fails
    uv run datadojo check sql-joins    # one pattern, problem id, or lang
    uv run datadojo content            # validate design lessons and game items

### Building the desktop installers

    uv run --extra desktop --with pyinstaller --with pillow python packaging/build.py

builds `dist/release/DataDojo-macOS-<arch>.dmg` on macOS or `DataDojo-Windows-Setup.exe` on Windows (needs Inno Setup).
Pushing a `v*` tag runs `.github/workflows/release.yml`, which builds all three installers and attaches them to the
GitHub release. `site/` is the download page, published to GitHub Pages by `.github/workflows/pages.yml`.

### Engines and versions

Pick one per language in the editor toolbar (remembered per language). Expected output always comes
from the default engine (DuckDB / Python 3.12 / PySpark 3.5), so grading compares *results*, not syntax.

- SQL, real engines: DuckDB (default), SQLite, PostgreSQL (private cluster in the data folder, started on
  first use, stopped with the app), Spark SQL.
- Python: any of 3.10 to 3.15 found by `uv python find` (`uv python install 3.X` to add one).
- PySpark: the app's own 3.5 plus any `pyspark-*` venv in the data folder's `envs/`, e.g.

      uv venv --python 3.11 "$DATA/envs/pyspark-3.4" && uv pip install --python "$DATA/envs/pyspark-3.4" "pyspark==3.4.*"

  4.x environments need Java 17+ (`JAVA17_HOME`, or found automatically). An inherited `SPARK_HOME` is ignored.

`uv run datadojo check sql --engine postgres` lists which reference solutions also run unchanged elsewhere.

### Adding a problem

Drop a TOML file in `datadojo/problems/<sql|python|pyspark>/`. It shows up on refresh. You only write inputs
and a reference `solution`; expected output is computed by running the solution, then compared
with your code (unordered unless `ordered = true`). Copy any existing file as a template.

- sql: `[[tests]]` with `tables.NAME = { columns = "a INT, b STRING", rows = [...] }`
- pyspark: same tables, passed as DataFrames to `function(spark, **tables)`
- python: `[[tests]]` with `args = [...]`, called as `function(*args)`
- TOML has no null: write `rows = '[[1, null]]'` (a JSON string) when you need NULLs.
- Required: `title lang difficulty pattern statement starter solution tests` (+ `function` for python/pyspark).
- `pattern` must be an id from `datadojo/problems/catalog.toml`; optional `lists = [...]` uses list ids from there.
- Optional `hints = ["...", "..."]` (shown one at a time) and `source_url` (where the idea came from).
- Statements support paragraphs, `code`, **bold**, `- ` bullets and ``` fenced blocks.

Progress lives in `dojo.db` (SQLite) in the data folder.

### Data System Design

`datadojo/design/catalog.toml` lists the sections. Each `datadojo/design/<id>.toml` is one lesson or case study:

```toml
title = "Batch vs Streaming"
section = "ds-foundations"        # a section id from design/catalog.toml
order = 2                         # position inside the section
kind = "lesson"                   # or "case_study"
difficulty = "medium"             # optional; case studies usually set it
companies = ["Uber", "Netflix"]   # optional, case studies
big_idea = "One sentence that captures the whole lesson."
summary = """Two or three short paragraphs. Markdown: paragraphs, `code`, **bold**, - bullets."""
diagram = """flowchart LR
  A[Source DB] --> B[(Kafka)] --> C[Spark job] --> D[(Lakehouse)]"""   # optional Mermaid flowchart

[[blocks]]                        # any number of titled sections, rendered in order
heading = "Requirements"          # e.g. Requirements, Scale estimate, Architecture, Deep dive, Trade-offs, Failure modes
body = """Markdown."""

key_points = ["...", "..."]
common_mistakes = ["...", "..."]
interview_questions = ["...", "..."]

[[quiz]]                          # at least one; answer is the 0-based index into options
q = "Question?"
options = ["A", "B", "C", "D"]
answer = 1
why = "Why B is right."
```

### Interview tracks

`datadojo/interview/catalog.toml` lists the tracks. Each `datadojo/interview/<track>/` has one TOML file per topic
(`title`, `order`, `desc` and `[[questions]]` with `id`, `q`, `level` entry/mid/senior, `kind`
concept/scenario/design/behavioral, a 3-7 point `rubric`, a model `answer` and a `study` link) plus `cheatsheet.toml`
(`[[sections]]` with `id`, `group`, `title`, `plain` and optional `how`, `uses`, `picture`, `body`, `diagram`).
The coach model judges each rubric point; the score is computed from those verdicts.

### Brain games

- `datadojo/games/spot-bug.toml`: `[[items]]` with `lang` (sql/python/pyspark), `goal`, `code` (multi-line),
  `bug_line` (1-based line number in `code`), `why`, `fix` (the corrected line).
- `datadojo/games/big-o.toml`: `[[items]]` with `lang`, `code`, `answer` (one of `O(1)`, `O(log n)`, `O(n)`,
  `O(n log n)`, `O(n²)`, `O(2ⁿ)`), `why`.
- Guess the Output and Join Size are generated by running DuckDB (`content.py`), so they need no content.

`uv run datadojo content` validates both and prints counts; files with errors are listed as "skipping".
