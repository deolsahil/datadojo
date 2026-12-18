"""Where per-user data lives: progress DB, settings (incl. API keys), the private Postgres cluster, extra PySpark envs.

Kept outside the installed package so upgrades never touch it. Override with DATADOJO_HOME.
"""
import os
import sys
from pathlib import Path


def _default_home():
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "DataDojo"
    if os.name == "nt":
        return Path(os.environ.get("APPDATA", Path.home())) / "DataDojo"
    return Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share")) / "datadojo"


DATA_HOME = Path(os.environ["DATADOJO_HOME"]) if os.environ.get("DATADOJO_HOME") else _default_home()
DATA_HOME.mkdir(parents=True, exist_ok=True)


# ---- progress sync: the progress DB and the page's saved state can live in a cloud-drive folder (iCloud, Dropbox,
# OneDrive, Google Drive) so they follow the learner to other computers. Everything else stays in DATA_HOME: API keys,
# Postgres, Spark environments and SQL Server are big or belong to one machine. The pointer file says where.
SYNC_POINTER = DATA_HOME / "sync-folder.txt"
SYNC_FILES = ("dojo.db", "browser-state.json")


def sync_folder():
    """The chosen sync folder (a Path), or None when sync is off."""
    try:
        return Path(SYNC_POINTER.read_text(encoding="utf-8").strip()) or None
    except OSError:
        return None


def progress_home():
    """Where progress is read and written now. Falls back to DATA_HOME while the sync folder is missing
    (cloud drive not mounted), so a run is never lost."""
    f = sync_folder()
    return f if f and f.is_dir() else DATA_HOME
