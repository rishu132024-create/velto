import json
import sys
from pathlib import Path


def get_registry_path():
    return Path(__file__).resolve().parent / "registry" / "index.json"


def load_registry():
    path = get_registry_path()

    if not path.is_file():
        raise FileNotFoundError("Registry database not found")

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError("Invalid registry format")

    packages = data.get("packages")

    if not isinstance(packages, list):
        raise ValueError("Invalid packages list")

    return data


def list_packages():
    data = load_registry()
    packages = data["packages"]

    print(data.get("registry", {}).get("name", "Velto Registry"))
    print()

    if not packages:
        print("No packages registered")
        return 0

    print("Available packages:")

    for package in packages:
        print(
            package["name"]
            + " "
            + package["version"]
        )

    return 0


def search_packages(query):
    data = load_registry()
    query = query.lower()

    results = []

    for package in data["packages"]:
        name = str(package.get("name", ""))
        description = str(package.get("description", ""))

        if query in name.lower() or query in description.lower():
            results.append(package)

    if not results:
        print("No matching packages found")
        return 0

    print("Search results:")

    for package in results:
        print()
        print("Name:", package.get("name", ""))
        print("Version:", package.get("version", ""))
        print("Description:", package.get("description", ""))

    return 0


def package_info(name):
    data = load_registry()

    for package in data["packages"]:
        if package.get("name") == name:
            print("Package information")
            print("Name:", package.get("name", ""))
            print("Version:", package.get("version", ""))
            print("Description:", package.get("description", ""))
            print("Author:", package.get("author", ""))
            print("Source:", package.get("path", ""))
            return 0

    print("Package not found:", name)
    return 1


def show_help():
    print("Velto Package Registry")
    print()
    print("Commands:")
    print("  list")
    print("  search <keyword>")
    print("  info <package-name>")
    print("  help")


def main():
    if len(sys.argv) < 2:
        show_help()
        return 0

    command = sys.argv[1]

    try:
        if command == "list":
            return list_packages()

        if command == "search":
            if len(sys.argv) < 3:
                print("Search keyword is required")
                return 1

            return search_packages(" ".join(sys.argv[2:]))

        if command == "info":
            if len(sys.argv) < 3:
                print("Package name is required")
                return 1

            return package_info(sys.argv[2])

        if command in ("help", "--help", "-h"):
            show_help()
            return 0

        print("Unknown registry command")
        show_help()
        return 1

    except (OSError, ValueError, json.JSONDecodeError) as error:
        print("Velto Registry Error:", error)
        return 1


if __name__ == "__main__":
    sys.exit(main())
