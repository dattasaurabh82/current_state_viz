"""The three Dropbox keys. Read at run time from the environment, else from the .env file in the repo folder.

The values are never printed.
"""

import os
from pathlib import Path

ENV_FILE = Path(__file__).resolve().parent.parent / ".env"
NAMES = {
    "client_id": "DROPBOX_CLIENT_ID",
    "client_secret": "DROPBOX_CLIENT_SECRET",
    "refresh_token": "DROPBOX_REFRESH_TOKEN",
}


def read_env_file(path=None):
    """The NAME=value lines of the file as a dict. A missing file gives an empty dict.

    Blank lines and lines that start with # are skipped. A leading "export " and quotes around a value are removed.
    """
    path = Path(path) if path is not None else ENV_FILE
    values = {}
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return values
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        name = name.strip()
        if name.startswith("export "):
            name = name[len("export "):].strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        values[name] = value
    return values


def read_key(name, env_file=None):
    """The value of one key (client_id, client_secret, refresh_token), or None. The environment wins over the file."""
    var = NAMES[name]
    return os.environ.get(var) or read_env_file(env_file).get(var) or None
