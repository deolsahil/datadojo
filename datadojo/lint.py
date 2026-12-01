"""Live editor checks: red underline = error, yellow = warning. Fast and safe: the learner's code is never run.

- Python / PySpark: Python's own compiler for syntax errors (exact position), pyflakes for undefined names (errors)
  and unused imports or variables (warnings). PySpark notebook-style answers know `spark` and the input tables.
- SQL on DuckDB / SQLite: the real engine plans the query (EXPLAIN, never executed) against empty copies of the
  problem's tables, so a typo in a column or table name is caught too, with the engine's own message.
- SQL on PostgreSQL: the real server plans it too (EXPLAIN inside a transaction that is rolled back).
- SQL on SQL Server (once it's running): the real server compiles it (PARSEONLY + sp_describe_first_result_set).
- SQL on Spark SQL: a syntax check (sqlglot); starting Spark on every keystroke would be far too slow.
"""
import ast
import re

from datadojo.runner import load_dbapi, mssql_types, pg_types


def lint(p, code, engine=None):
    """[{line, col, endCol, severity: "error" | "warning", message}], 1-based columns, endCol exclusive."""
    if not (code or "").strip():
        return []
    try:
        return sql(p, code, engine) if p["lang"] == "sql" else python(p, code)
    except Exception:  # a checker hiccup must never break typing
        return []


def mark(line, col, end, severity, message):
    return {"line": max(1, line), "col": max(1, col), "endCol": max(end, col + 1), "severity": severity, "message": message}


# ---------- Python / PySpark ----------
def python(p, code):
    try:
        compile(code, "<answer>", "exec")
    except SyntaxError as e:
        line, col = e.lineno or 1, e.offset or 1
        end = e.end_offset if e.end_offset and (e.end_lineno or line) == line else col + 1
        return [mark(line, col, end, "error", f"SyntaxError: {e.msg}")]
    try:
        from pyflakes import checker, messages as M
    except ImportError:
        return []
    known = {"spark", *p["tests"][0].get("tables", {})} if p["lang"] == "pyspark" else set()  # notebook-style answers
    errors = (M.UndefinedName, M.UndefinedLocal, M.UndefinedExport)
    starter = {l.strip() for l in (p.get("starter") or "").splitlines()}
    out = []
    for m in checker.Checker(ast.parse(code), filename="<answer>", builtins=known).messages:
        name = m.message_args[0] if m.message_args and isinstance(m.message_args[0], str) else ""
        col = (m.col or 0) + 1
        text = code.splitlines()[m.lineno - 1] if m.lineno <= len(code.splitlines()) else ""
        if isinstance(m, M.UnusedImport) and text.strip() in starter:
            continue  # the starter's own imports (e.g. Window) are there in case you need them
        at = text.find(name, col - 1) if name else -1  # underline the name itself where we can find it
        col = at + 1 if at >= 0 else col
        out.append(mark(m.lineno, col, col + (len(name) if at >= 0 else 1), "error" if isinstance(m, errors) else "warning",
                        m.message % m.message_args))
    return out


# ---------- SQL ----------
def sql(p, code, engine):
    tables = {name: {**t, "rows": []} for name, t in p["tests"][0].get("tables", {}).items()}
    duck = engine in (None, "", "duckdb")  # empty = the default engine (DuckDB), e.g. before the picker has loaded
    commas = trailing_commas(code, duck)
    if commas and not duck:
        return commas + missing_commas(code, tables)  # more precise than the engine's own "incomplete input" / "syntax error near FROM"
    out = commas + missing_commas(code, tables)
    if duck or engine == "sqlite":
        err = engine_error(code, tables, engine or "duckdb")
        return [err] + out if err else out + column_warning(p, code, tables)
    if engine == "postgres":
        err = postgres_error(code, tables)
        if err is not False:  # False = no Postgres to ask: fall back to the syntax check below
            return [err] + out if err else out + column_warning(p, code, tables)
    if engine == "mssql":
        err = mssql_error(code, tables)
        if err is not False:
            return [err] + out if err else out + column_warning(p, code, tables)
    import sqlglot
    from sqlglot.errors import ParseError
    try:
        sqlglot.parse(code, read={"postgres": "postgres", "mssql": "tsql"}.get(engine, "spark"))
    except ParseError as e:
        d = (e.errors or [{}])[0]
        line, col = d.get("line") or 1, d.get("col") or 1
        hl = d.get("highlight") or ""
        start = max(1, col - len(hl) + 1)
        return [mark(line, start, start + max(1, len(hl)), "error", d.get("description") or str(e).splitlines()[0])] + out
    return out


def missing_commas(code, tables):
    """`SELECT id amount` reads as id renamed to amount. When the new name is itself one of the table's columns, the
    learner almost surely forgot a comma: say so (the engine's own error, if any, talks about something else)."""
    import sqlglot
    from sqlglot import exp
    cols = {c[0].lower() for t in tables.values() for c in (x.split(None, 1) for x in re.split(r",(?![^()]*\))", t["columns"])) if c}
    out = []
    try:
        trees = sqlglot.parse(code, read="duckdb")
    except Exception:
        return out
    for tree in trees:
        for sel in (tree.find_all(exp.Select) if tree else []):
            for e in sel.expressions:
                if isinstance(e, exp.Alias) and isinstance(e.this, exp.Column) and e.alias.lower() in cols \
                        and e.alias.lower() != e.this.name.lower():
                    m = re.search(rf"(?<![\w.]){re.escape(e.this.sql())}\s+({re.escape(e.alias)})(?!\w)", code, re.I)
                    if m:  # written without AS
                        at = m.start(1)
                        line = code.count("\n", 0, at) + 1
                        col = at - (code.rfind("\n", 0, at) + 1) + 1
                        out.append(mark(line, col, col + len(e.alias), "warning",
                                        f"Missing comma? Without one, {e.alias} is read as a new name for {e.this.sql()}."))
    return out


def trailing_commas(code, duck):
    """A comma right before FROM / WHERE / ... / ) or the end. DuckDB accepts it; SQLite, PostgreSQL and Spark SQL don't
    (and sqlglot's parser lets it through, so it needs its own check)."""
    masked = re.sub(r"'(?:''|[^'])*'|\"(?:\"\"|[^\"])*\"|--[^\n]*|/\*.*?\*/", lambda m: re.sub(r"[^\n]", " " if m.group()[0] in "-/" else "x", m.group()), code, flags=re.S)
    out = []
    for c in re.finditer(r",(?=\s*(?:(?:from|where|group|order|having|limit|union|except|intersect|window|qualify)\b|\)|;|\Z))",
                         masked, re.I):
        line = code.count("\n", 0, c.start()) + 1
        col = c.start() - (code.rfind("\n", 0, c.start()) + 1) + 1
        out.append(mark(line, col, col + 1, "warning" if duck else "error",
                        "Trailing comma: DuckDB runs it, but other engines (and most interviewers) reject it." if duck
                        else "Trailing comma: remove it; this engine rejects it."))
    return out


def postgres_error(code, tables):
    """The real PostgreSQL plans the query against empty tables in a throwaway schema; nothing is kept (ROLLBACK).
    Returns a marker, None (no error) or False (Postgres isn't available)."""
    query = code.strip().rstrip(";").strip()
    if not re.match(r"(with|select|values|from|\()", query, re.I) or ";" in query:
        return None
    try:
        import psycopg
        from datadojo.server import ensure_postgres
        env = ensure_postgres()
        con = psycopg.connect(host=env["DOJO_PG_HOST"], port=env["DOJO_PG_PORT"], user="dojo", dbname="postgres",
                              connect_timeout=3)
    except Exception:
        return False
    lead = len(code) - len(code.lstrip())
    try:
        with con.cursor() as cur:
            cur.execute("SET LOCAL statement_timeout = '3s'")
            cur.execute("CREATE SCHEMA lint")
            cur.execute("SET LOCAL search_path TO lint")
            for name, t in tables.items():
                cur.execute(f"CREATE TABLE {name} ({pg_types(t['columns'])})")
            try:
                cur.execute("EXPLAIN " + query)
                return None
            except psycopg.Error as e:
                msg, pos = e.diag.message_primary or str(e).splitlines()[0], e.diag.statement_position
    except Exception:
        return False  # couldn't even build the tables: say nothing rather than something wrong
    finally:
        con.rollback()
        con.close()
    lines = code.splitlines() or [""]
    if not pos:
        return mark(1, 1, len(lines[0]) + 1, "error", msg)
    at = min(len(code) - 1, lead + int(pos) - 1 - len("EXPLAIN "))  # 1-based position in our statement -> code offset
    line = code.count("\n", 0, at) + 1
    col = at - (code.rfind("\n", 0, at) + 1) + 1
    word = re.match(r"[\w.]+|\S", code[at:])
    return mark(line, col, col + (len(word.group()) if word else 1), "error", msg)


def mssql_error(code, tables):
    """SQL Server checks the query without running it: PARSEONLY for syntax, then sp_describe_first_result_set, which
    compiles it against empty tables (inside a transaction that's rolled back). False = SQL Server isn't running yet:
    the learner is setting it up, and a keystroke must never start a 1.5 GB download."""
    from datadojo import server
    if server.mssql_state["status"] != "ready":
        return False
    query = code.strip().rstrip(";").strip()
    if not query or ";" in query:
        return None
    try:
        import pymssql
        env = server._mssql_env()
        con = pymssql.connect(server="127.0.0.1", port=env["DOJO_MSSQL_PORT"], user="sa", password=env["DOJO_MSSQL_PASSWORD"],
                              login_timeout=3, autocommit=True)
    except Exception:
        return False
    msg = None
    try:
        cur = con.cursor()
        cur.execute("IF DB_ID('dojo_lint') IS NULL CREATE DATABASE dojo_lint")
        cur.execute("USE dojo_lint")
        try:
            cur.execute("SET PARSEONLY ON")
            cur.execute(query)
        except pymssql.Error as e:
            msg = e
        finally:
            cur.execute("SET PARSEONLY OFF")
        if msg is None:
            cur.execute("BEGIN TRANSACTION")
            try:
                for name, t in tables.items():
                    cur.execute(f"CREATE TABLE {name} ({mssql_types(t['columns'])})")
                cur.execute("EXEC sp_describe_first_result_set @tsql = %s", (query,))
                cur.fetchall()
            except pymssql.Error as e:
                msg = e
                if e.args and e.args[0] == 11501:  # "could not be analyzed": compile it for real (NOEXEC) for the actual error
                    try:
                        cur.execute("SET NOEXEC ON")
                        cur.execute(query)
                    except pymssql.Error as e2:
                        msg = e2
                    finally:
                        cur.execute("SET NOEXEC OFF")
            finally:
                cur.execute("IF @@TRANCOUNT > 0 ROLLBACK")
    except Exception:
        return False
    finally:
        con.close()
    if msg is None:
        return None
    text = msg.args[1].decode(errors="replace") if len(msg.args) > 1 and isinstance(msg.args[1], bytes) else str(msg)
    first = text.split("DB-Lib error")[0].strip()
    return token_mark(code, first, first)


def token_mark(code, msg, first):
    """Underline the token an error message names ('nme', "ordrs", near "LIMIT"), else the first line."""
    lines = code.splitlines() or [""]
    tok = re.search(r'near "([^"]+)"|near \'([^\']+)\'|no such (?:column|table): ([\w.]+)|"([^"]+)"|\'([^\']+)\'', msg)
    tok = next((g for g in tok.groups() if g), None) if tok else None
    for t in ([tok, tok.split(".")[-1]] if tok else []):  # "c.nme" as written, else the bare name
        for i, text in enumerate(lines):
            at = re.search(rf"(?<!\w){re.escape(t)}(?!\w)", text, re.I)
            if at:
                return mark(i + 1, at.start() + 1, at.end() + 1, "error", first)
    return mark(1, 1, len(lines[0]) + 1, "error", first)


def engine_error(code, tables, engine):
    query = code.strip().rstrip(";").strip()
    if not re.match(r"(with|select|values|from|\()", query, re.I) or ";" in query:
        return None  # only single queries are planned; anything else is left to Run
    if engine == "duckdb":
        import duckdb
        con = duckdb.connect()
    else:
        import sqlite3
        con = sqlite3.connect(":memory:")
    try:
        load_dbapi(con, tables)
    except Exception:
        return None  # a table type this engine can't create: say nothing rather than something wrong
    prefix = "EXPLAIN " if engine == "duckdb" else "EXPLAIN QUERY PLAN "
    lead = len(code) - len(code.lstrip())  # leading blank lines/spaces we stripped
    try:
        con.execute(prefix + query)
        return None
    except Exception as e:
        msg = str(e)
    finally:
        con.close()
    first = msg.split("\n")[0].strip()
    lines = code.splitlines() or [""]
    # DuckDB: "LINE n: <text>" then a caret line under the exact span
    m = re.search(r"LINE (\d+): (.*)\n(\s*)(\^+)", msg)
    if m:
        n, shown, pad, carets = int(m.group(1)), m.group(2), len(m.group(3)), m.group(4)
        span = shown[pad - len(f"LINE {m.group(1)}: "):][:len(carets)]
        n += code[:lead].count("\n")
        text = lines[n - 1] if n <= len(lines) else ""
        at = text.find(span) if span else -1
        if at >= 0:
            return mark(n, at + 1, at + 1 + len(span), "error", first)
        return mark(n, 1, len(text) + 1, "error", first)
    # SQLite (and DuckDB errors without a position): find the quoted or named token in the code
    if "incomplete input" in first:
        n = max((i for i, l in enumerate(lines) if l.strip()), default=0)
        return mark(n + 1, len(lines[n].rstrip()) + 1, len(lines[n].rstrip()) + 2, "error", first)
    return token_mark(code, msg, first)


def columns(query, tables):
    """Output column names of a single query, from DuckDB's planner (DESCRIBE never runs it), or None."""
    query = (query or "").strip().rstrip(";").strip()
    if not re.match(r"(with|select|values|from|\()", query, re.I) or ";" in query:
        return None
    import duckdb
    con = duckdb.connect()
    try:
        load_dbapi(con, tables)
        return [r[0] for r in con.execute("DESCRIBE " + query).fetchall()]
    except Exception:
        return None
    finally:
        con.close()


def column_warning(p, code, tables):
    """Grading checks column names and order: warn as soon as a valid query returns different ones than the answer."""
    got, want = columns(code, tables), columns(p.get("solution"), tables)
    if got is None or want is None or [c.lower() for c in got] == [c.lower() for c in want]:
        return []
    lines = code.splitlines()
    n = next((i for i, l in enumerate(lines) if l.strip()), 0)
    text = lines[n] if lines else ""
    lead = len(text) - len(text.lstrip())
    return [mark(n + 1, lead + 1, len(text) + 1, "warning",
                 f"Returns columns {', '.join(got)}; the answer needs {', '.join(want)} (names and order are graded).")]
