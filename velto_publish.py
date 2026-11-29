import json
import re
import sys
from pathlib import Path

from velto_config import read_config, validate_config

ROOT = Path(__file__).resolve().parent
REGISTRY = ROOT / "registry" / "index.json"


def valid_name(name):
    return bool(name) and all(
        character.isalnum() or character in "_-"
        for character in name
    )


def load_registry():
    if not REGISTRY.is_file():
        return {
            "registry": {
                "name": "Velto Package Registry",
                "version": "1.0.0"
            },
            "packages": []
        }

    with REGISTRY.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError("Invalid registry format")

    if not isinstance(data.get("packages"), list):
        raise ValueError("Invalid packages list")

    return data


def publish(source):
    package_path = Path(source).expanduser().resolve()

    if not package_path.is_dir():
        print("Velto Error: Package directory not found")
        return 1

    manifest = package_path / "velto.toml"

    if not manifest.is_file():
        print("Velto Error: velto.toml not found")
        return 1

    config = read_config(str(manifest))
    errors = validate_config(config)

    if errors:
        print("Velto Error:", "; ".join(errors))
        return 1

    name = config["name"]
    version = config["version"]

    if not valid_name(name):
        print("Velto Error: Invalid package name")
        return 1

    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        print("Velto Error: Invalid version format")
        return 1

    if not (package_path / config["entry"]).is_file():
        print("Velto Error: Package entry file not found")
        return 1

    try:
        relative_path = package_path.relative_to(ROOT)
    except ValueError:
        print("Velto Error: Package must be inside the Velto project")
        return 1

    data = load_registry()

    for package in data["packages"]:
        if (
            package.get("name") == name
            and package.get("version") == version
        ):
            print("Velto Error: This package version is already published")
            return 1

    data["packages"].append({
        "name": name,
        "version": version,
        "description": config["description"],
        "author": config["author"],
        "path": relative_path.as_posix()
    })

    REGISTRY.parent.mkdir(parents=True, exist_ok=True)
    temporary = REGISTRY.with_suffix(".tmp")

    with temporary.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)
        file.write("\n")

    temporary.replace(REGISTRY)

    print("Package published successfully")
    print("Name:", name)
    print("Version:", version)

    return 0


def main():
    if len(sys.argv) != 2:
        print("Usage: python velto_publish.py <package-directory>")
        return 1

    try:
        return publish(sys.argv[1])
    except Exception as error:
        print("Velto Publish Error:", error)
        return 1


if __name__ == "__main__":
    sys.exit(main())
