from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

CONFIG_DIR = BASE_DIR / "configs"
DEFAULT_CONFIG_PATH = CONFIG_DIR / "default.yaml"

DATA_DIR = BASE_DIR / "data"

LOG_DIR = BASE_DIR / "logs"

OUTPUT_DIR = BASE_DIR / "outputs"
