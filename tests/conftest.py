import importlib
import json
from pathlib import Path

import pytest


@pytest.fixture()
def tmp_data_path(tmp_path: Path) -> Path:
    data_dir = tmp_path / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    path = data_dir / "tickets.json"
    # Ensure file exists (many implementations read on startup)
    path.write_text(json.dumps([]), encoding="utf-8")
    return path


@pytest.fixture()
def app(tmp_data_path: Path, monkeypatch):
    # 1) Patch config
    import app.config as config
    monkeypatch.setattr(config, "DATA_PATH", tmp_data_path)

    # 2) Reload ALL modules that might have cached DATA_PATH via:
    #    `from app.config import DATA_PATH`
    modules_to_reload = [
        "app.storage",                 # if this is a package with __init__.py importing things
        "app.storage.json_store",       # adjust to your real module name
        "app.api",
    ]

    for mod_name in modules_to_reload:
        try:
            mod = importlib.import_module(mod_name)
            importlib.reload(mod)
        except ModuleNotFoundError:
            # ignore ones that don't exist in your project
            pass

    # 3) Create server after reloads
    import app.api as api
    server = api.Server()
    return server.server
