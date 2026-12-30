import argparse
from datetime import datetime
from pathlib import Path

import yaml

from dataset_tools.exceptions import DatasetPathError, OutputsPathError
from paths import BASE_DIR, DEFAULT_CONFIG_PATH

DEFAULT_CONFIG = {
    "dataset_root": "data",
    "extensions": [".jpg", ".jpeg", ".png", ".bmp", ".gif"],
    "log_level": "INFO",
    "outputs": "./outputs",
    "recursive": True,
    "experiment_name": None,
}


def load_yaml(config_path: str | Path):
    """Read a UTF-8 YAML configuration file.

    Args:
        config_path (str | Path): Path to the YAML file.

    Returns:
        dict: The top-level mapping, or an empty dictionary for an empty
            document or a YAML null value.

    Raises:
        OSError: If the file cannot be opened or read.
        yaml.YAMLError: If the document cannot be parsed with safe_load.
        ValueError: If the top-level value is neither a mapping nor null.
    """
    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    if config is None:
        return {}
    if not isinstance(config, dict):
        raise TypeError(
            f"Invalid configuration format in {config_path}. Expected a dictionary."
        )

    return config


def parse_args() -> argparse.Namespace:
    """Parse the configuration path and overrides from the command line.

    Returns:
        argparse.Namespace: The config path and only the options explicitly
            supplied by the user, so omitted options preserve YAML settings.

    Raises:
        SystemExit: If help is requested or the arguments are invalid.
    """
    parser = argparse.ArgumentParser(description="Dataset Inspector")
    parser.add_argument(
        "--config",
        default=DEFAULT_CONFIG_PATH,
        help="Path to the configuration YAML file.",
    )
    parser.add_argument(
        "--root",
        dest="dataset_root",
        type=str,
        default=argparse.SUPPRESS,
        help="Dataset root directory",
    )
    parser.add_argument(
        "--extensions",
        type=str,
        nargs="+",
        default=argparse.SUPPRESS,
        help="List of image file extensions to consider (e.g., .jpg .png)",
    )
    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        default=argparse.SUPPRESS,
        help="Logging level",
    )

    parser.add_argument(
        "--outputs",
        type=str,
        default=argparse.SUPPRESS,
        help="Directory to save outputs",
    )
    parser.add_argument(
        "--recursive",
        action=argparse.BooleanOptionalAction,
        default=argparse.SUPPRESS,
        help="Whether to scan directories recursively",
    )
    parser.add_argument(
        "--experiment_name",
        type=str,
        default=argparse.SUPPRESS,
    )
    return parser.parse_args()


def validate_config(config):
    """Check the merged settings without accessing the filesystem.

    Args:
        config (dict): All required settings, including a nonempty experiment
            name that represents a single directory component.

    Raises:
        KeyError: If a required setting is missing.
        DatasetPathError: If dataset_root is not a nonempty string.
        OutputsPathError: If the output directory setting or name is invalid.
        ValueError: If the recursion flag, extensions, or log level are invalid.
    """
    root = config["dataset_root"]
    outputs = config["outputs"]
    recursive = config["recursive"]

    if not isinstance(root, str) or not root:
        raise DatasetPathError("Invalid dataset_root in configuration.")

    if not isinstance(outputs, str) or not outputs.strip():
        raise OutputsPathError("Invalid outputs in configuration.")

    name = config["experiment_name"]
    if (
        not isinstance(name, str)
        or not name.strip()
        or name in (".", "..")
        or Path(name).name != name
    ):
        raise OutputsPathError("experiment_name must be a single directory name.")

    if not isinstance(recursive, bool):
        raise ValueError("recursive must be a boolean")

    extensions = config["extensions"]
    if (
        not isinstance(extensions, list)
        or not extensions
        or not all(
            isinstance(ext, str) and ext.startswith(".") and len(ext) > 1
            for ext in extensions
        )
    ):
        raise ValueError(
            "Invalid extensions in configuration. Must be a non-empty list of strings starting with '.'"
        )

    if config["log_level"] not in ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]:
        raise ValueError(
            "Invalid log_level in configuration. Must be one of: DEBUG, INFO, WARNING, ERROR, CRITICAL"
        )


def get_config():
    """Merge inspection settings and create the experiment directory.

    Command-line options override YAML values, which override built-in defaults.
    A null experiment name is replaced with a timestamp. Relative dataset paths
    start at the project root, while relative output paths start at the current
    working directory.

    Returns:
        dict: Validated settings with dataset_root and outputs as strings.
            The outputs path includes the experiment name.

    Raises:
        OSError: If reading the configuration or creating the directory fails.
        yaml.YAMLError: If the YAML file cannot be parsed.
        DatasetPathError: If the dataset root setting is invalid.
        OutputsPathError: If the output path or experiment name is invalid.
        ValueError: If the configuration has unknown keys or invalid values.
    """
    args = parse_args()
    cli_config = vars(args).copy()
    config_path = cli_config.pop("config")

    config = DEFAULT_CONFIG.copy()
    yaml_config = load_yaml(config_path)

    unknown_keys = yaml_config.keys() - config.keys()

    if unknown_keys:
        raise ValueError(f"Unknown configuration keys in {config_path}: {unknown_keys}")

    config.update(yaml_config)

    config.update(cli_config)
    if config["experiment_name"] is None:
        config["experiment_name"] = datetime.now().strftime("%Y%m%d_%H_%M%S_%f")

    validate_config(config)

    dataset_root = Path(config["dataset_root"]).expanduser()

    if not dataset_root.is_absolute():
        dataset_root = BASE_DIR / dataset_root

    config.update(
        {
            "dataset_root": str(dataset_root),
        }
    )
    return config


def save_config(config, path: Path) -> None:
    """Save the effective settings, overwriting final_config.yaml if it exists.

    Args:
        config (dict): Settings whose outputs entry points to the existing
            experiment directory. The saved path includes the experiment name.
        path(Path): The outputting path of this configuration.

    Raises:
        OSError: If the configuration file cannot be opened or written.
        yaml.YAMLError: If the settings cannot be serialized as safe YAML.
    """
    try:
        with open(path / "final_config.yaml", "w", encoding="utf-8") as file:
            yaml.safe_dump(config, file, allow_unicode=True, sort_keys=False)

    except yaml.YAMLError:
        print("The configuration cannot be serialized as safe YAML")

    except OSError:
        print("This configuration file cannot be opened or written")
