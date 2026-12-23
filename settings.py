from configparser import ConfigParser
from pathlib import Path


CONFIG_DIR = Path.home() / ".config" / "my-notes"
CONFIG_PATH = CONFIG_DIR / "settings.ini"


def load_theme():
    config = ConfigParser()
    config.read(CONFIG_PATH)
    
    theme = config.get(
        "Appearence",
        "theme",
        fallback="light"
    )
    
    if theme not in ("light", "dark"):
        theme = "light"
    
    return theme


def save_theme(theme):
    config = ConfigParser()
    config.read(CONFIG_PATH)
    
    if not config.has_section("Appearence"):
        config.add_section("Appearence")
    
    config.set("Appearence", "theme", theme)
    
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    
    with open(CONFIG_PATH, "w") as config_file:
        config.write(config_file)
