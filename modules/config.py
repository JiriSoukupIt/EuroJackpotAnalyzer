AUTHOR = "Jiri Soukup"
PROGRAM_NAME = "EuroJackpot Analyzer"
PROGRAM_VERSION = "1.0.0"

from pathlib import Path
from datetime import datetime

PROGRAM_START = datetime.now()

BASE_DIR = Path(__file__).resolve().parent.parent

DEFAULT_CANDIDATE_COUNT = 25000
DEFAULT_RESULT_COUNT = 6

# Adresáře
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"
GRAPHS_DIR = BASE_DIR / "graphs"

# Soubory
DATABASE_FILE = DATA_DIR / "eurojackpot.db"
FILTERS_FILE = DATA_DIR / "filters.json"
CONFIG_FILE = DATA_DIR / "config.json"

HISTORY_DIR = REPORTS_DIR / "history"
HISTORY_DIR.mkdir(parents=True, exist_ok=True)
