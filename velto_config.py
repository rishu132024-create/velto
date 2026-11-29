import os

def find_config(start=None):
    current = os.path.abspath(start or os.getcwd())

    while True:
        path = os.path.join(current, "velto.toml")

        if os.path.isfile(path):
            return path

        parent = os.path.dirname(current)

        if parent == current:
            return None

        current = parent

def read_config(path):
    config = {
        "name": "",
        "version": "0.1.0",
        "description": "",
        "author": "",
        "language": "velto",
        "entry": "src/main.vlt",
        "dependencies": {}
    }

    section = ""

    with open(path, "r", encoding="utf-8") as file:
        for raw_line in file:
            line = raw_line.strip()

            if not line or line.startswith("#"):
                continue

            if line.startswith("[") and line.endswith("]"):
                section = line[1:-1].strip()
                continue

            if "=" not in line:
                continue

            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip()

            if value.startswith('"') and value.endswith('"'):
                value = value[1:-1]
            elif value.startswith("'") and value.endswith("'"):
                value = value[1:-1]

            if section == "project":
                if key in config and key != "dependencies":
                    config[key] = value

            elif section == "dependencies":
                config["dependencies"][key] = value

    return config

def validate_config(config):
    errors = []

    if not config.get("name"):
        errors.append("Project name is required")

    if not config.get("version"):
        errors.append("Project version is required")

    if not config.get("entry"):
        errors.append("Project entry file is required")

    return errors
