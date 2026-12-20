"""Reads the year's config file, <year>/report.toml."""

import re
import tomllib
from pathlib import Path

REQUIRED = {
    "page": ["title", "intro", "place"],
    "footer": ["credit"],
    "links": ["player", "player_label", "project", "project_label"],
}


# [text](key) in the intro. The key names an entry of [links].
LINK = re.compile(r"\[([^\[\]]*)\]\(([^()]*)\)")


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
    for match in LINK.finditer(cfg["page"]["intro"]):
        if match.group(2) not in cfg["links"]:
            raise ConfigError(f'report.toml: intro links to "{match.group(2)}", which is not in [links]')
    return cfg


def texts_of(cfg, year):
    """The page texts that go into data.json under "texts". {year} in a text becomes the year."""
    links = cfg["links"]

    def fill(text):
        return str(text).replace("{year}", str(year))

    intro = fill(cfg["page"]["intro"])
    parts = []
    last = 0
    for match in LINK.finditer(intro):
        if match.start() > last:
            parts.append({"text": intro[last:match.start()]})
        parts.append({"text": match.group(1), "url": links[match.group(2)]})
        last = match.end()
    if last < len(intro):
        parts.append({"text": intro[last:]})

    return {
        "title": fill(cfg["page"]["title"]),
        "intro": "".join(p["text"] for p in parts),
        "intro_parts": parts,
        "place": fill(cfg["page"]["place"]),
        "footer_credit": fill(cfg["footer"]["credit"]),
        "links": {
            "player": {"label": fill(links["player_label"]), "url": links["player"]},
            "project": {"label": fill(links["project_label"]), "url": links["project"]},
        },
    }
