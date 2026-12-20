"""Reads the year's config file, <year>/report.toml."""

import tomllib
from pathlib import Path

REQUIRED = {
    "page": ["title", "intro", "place"],
    "about": ["steps"],
    "footer": ["credit"],
    "links": ["player", "player_label", "project", "project_label"],
}


class ConfigError(Exception):
    pass


def load_config(year_dir):
    """Return the config as a dict. Raise ConfigError when the file or a key is missing."""
    path = Path(year_dir) / "report.toml"
    if not path.is_file():
        raise ConfigError(f"{path} is missing, copy it from the last year")
    with open(path, "rb") as f:
        cfg = tomllib.load(f)
    for section, keys in REQUIRED.items():
        for key in keys:
            if key not in cfg.get(section, {}):
                raise ConfigError(f"report.toml has no [{section}] {key}")
    return cfg


def texts_of(cfg, year):
    """The page texts that go into data.json under "texts". {year} in a text becomes the year."""
    links = cfg["links"]

    def fill(text):
        return str(text).replace("{year}", str(year))

    return {
        "title": fill(cfg["page"]["title"]),
        "intro": fill(cfg["page"]["intro"]),
        "place": fill(cfg["page"]["place"]),
        "about_steps": [fill(step) for step in cfg["about"]["steps"]],
        "footer_credit": fill(cfg["footer"]["credit"]),
        "links": {
            "player": {"label": fill(links["player_label"]), "url": links["player"]},
            "project": {"label": fill(links["project_label"]), "url": links["project"]},
        },
    }
