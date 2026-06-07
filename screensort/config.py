from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

import tomli_w
from platformdirs import user_config_dir

CONFIG_DIR = Path(user_config_dir("screensort"))
CONFIG_FILE = CONFIG_DIR / "config.toml"

DEFAULT_CONFIG: dict = {
    "llm": {
        "provider": "anthropic",
        "model": "claude-haiku-4-5-20251001",
        "api_key_env": "ANTHROPIC_API_KEY",
    },
    "ocr": {
        "backend": "tesseract",
        "language": "jpn+eng",
    },
    "paths": {
        "output_dir": str(Path.home() / "Pictures" / "Screenshots"),
        "watch_dir": str(Path.home() / "Desktop"),
    },
    "rules": {
        "keyword": [],
    },
}


@dataclass
class KeywordRule:
    keywords: list[str]
    folder: str


@dataclass
class Config:
    llm_provider: str = "anthropic"
    llm_model: str = "claude-haiku-4-5-20251001"
    llm_api_key_env: str = "ANTHROPIC_API_KEY"
    ocr_backend: str = "tesseract"
    ocr_language: str = "jpn+eng"
    output_dir: Path = field(default_factory=lambda: Path.home() / "Pictures" / "Screenshots")
    watch_dir: Path = field(default_factory=lambda: Path.home() / "Desktop")
    keyword_rules: list[KeywordRule] = field(default_factory=list)

    @property
    def api_key(self) -> str | None:
        return os.environ.get(self.llm_api_key_env)


def load_config() -> Config:
    if not CONFIG_FILE.exists():
        return Config()

    with open(CONFIG_FILE, "rb") as f:
        data = tomllib.load(f)

    llm = data.get("llm", {})
    ocr = data.get("ocr", {})
    paths = data.get("paths", {})
    rules_data = data.get("rules", {})

    keyword_rules = [
        KeywordRule(keywords=r["keywords"], folder=r["folder"])
        for r in rules_data.get("keyword", [])
    ]

    return Config(
        llm_provider=llm.get("provider", "anthropic"),
        llm_model=llm.get("model", "claude-haiku-4-5-20251001"),
        llm_api_key_env=llm.get("api_key_env", "ANTHROPIC_API_KEY"),
        ocr_backend=ocr.get("backend", "tesseract"),
        ocr_language=ocr.get("language", "jpn+eng"),
        output_dir=Path(paths["output_dir"]).expanduser() if "output_dir" in paths else Config().output_dir,
        watch_dir=Path(paths["watch_dir"]).expanduser() if "watch_dir" in paths else Config().watch_dir,
        keyword_rules=keyword_rules,
    )


def save_config(cfg: Config) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    data = {
        "llm": {
            "provider": cfg.llm_provider,
            "model": cfg.llm_model,
            "api_key_env": cfg.llm_api_key_env,
        },
        "ocr": {
            "backend": cfg.ocr_backend,
            "language": cfg.ocr_language,
        },
        "paths": {
            "output_dir": str(cfg.output_dir),
            "watch_dir": str(cfg.watch_dir),
        },
        "rules": {
            "keyword": [
                {"keywords": r.keywords, "folder": r.folder}
                for r in cfg.keyword_rules
            ]
        },
    }
    with open(CONFIG_FILE, "wb") as f:
        tomli_w.dump(data, f)
