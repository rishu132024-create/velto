import os
import sys
import shutil
from pathlib import Path

from velto_config import find_config, read_config, validate_config


def get_project_root():
    config = find_config()
    return Path(config).parent if config else None


def get_packages_dir():
    root = get_project_root()

    if root is None:
        return None

    directory = root / ".velto" / "packages"
    directory.mkdir(parents=True, exist_ok=True)

    return directory


def valid_package_name(name):
    return bool(name) and name not in (".", "..") and all(
        character.isalnum() or character in "_-"
        for character in name
    )


def get_package_config(package_path):
    manifest = package_path / "velto.toml"

    if not manifest.is_file():
        raise ValueError("Package manifest not found")

    config = read_config(str(manifest))
    errors = validate_config(config)

    if errors:
        raise ValueError("; ".join(errors))

    if not valid_package_name(config["name"]):
        raise ValueError("Invalid package name")

    if not (package_path / config["entry"]).is_file():
        raise ValueError("Package entry file not found")

    return config


def dependency_status(dependencies, packages_dir):
    missing = []

    for name, required_version in dependencies.items():
        if not valid_package_name(name):
            missing.append(name + " (invalid name)")
            continue

        installed = packages_dir / name

        if not installed.is_dir():
            missing.append(name + " (not installed)")
            continue

        try:
            config = get_package_config(installed)
        except Exception:
            missing.append(name + " (invalid installation)")
            continue

        actual_version = config["version"]

        if required_version and actual_version != required_version:
            missing.append(
                name + " (requires " + required_version
                + ", installed " + actual_version + ")"
            )

    return missing


def install_package(source, upgrade=False):
    packages_dir = get_packages_dir()

    if packages_dir is None:
        print("Velto Error: velto.toml not found")
        return 1

    source = Path(source).expanduser().resolve()

    if not source.is_dir():
        print("Velto Error: Package directory not found")
        return 1

    try:
        config = get_package_config(source)
    except Exception as error:
        print("Velto Error:", error)
        return 1

    name = config["name"]
    version = config["version"]
    destination = packages_dir / name

    if destination.exists() and not upgrade:
        print("Velto Error: Package already installed")
        return 1

    missing = dependency_status(config["dependencies"], packages_dir)

    if missing:
        print("Velto Error: Missing or incompatible dependencies")

        for item in missing:
            print("  " + item)

        print("Install the required packages first")
        return 1

    temporary = packages_dir / (name + ".installing")

    if temporary.exists():
        shutil.rmtree(temporary)

    try:
        shutil.copytree(source, temporary)

        if destination.exists():
            old_version = get_package_config(destination)["version"]
            backup = packages_dir / (name + ".previous")

            if backup.exists():
                shutil.rmtree(backup)

            destination.rename(backup)

            try:
                temporary.rename(destination)
            except Exception:
                backup.rename(destination)
                raise

            shutil.rmtree(backup)

            print("Package upgraded successfully")
            print("Previous version:", old_version)
            print("New version:", version)
        else:
            temporary.rename(destination)
            print("Package installed successfully")
            print("Version:", version)

    except Exception as error:
        if temporary.exists():
            shutil.rmtree(temporary)

        print("Velto Error: Installation failed:", error)
        return 1

    return 0


def list_packages():
    packages_dir = get_packages_dir()

    if packages_dir is None:
        print("Velto Error: velto.toml not found")
        return 1

    packages = sorted(
        item for item in packages_dir.iterdir()
        if item.is_dir()
        and not item.name.endswith(".installing")
        and not item.name.endswith(".previous")
    )

    if not packages:
        print("No packages installed")
        return 0

    print("Installed packages:")

    for package in packages:
        try:
            config = get_package_config(package)
            print(config["name"] + " " + config["version"])
        except Exception:
            print(package.name + " (invalid package)")

    return 0


def package_info(name):
    packages_dir = get_packages_dir()

    if packages_dir is None:
        print("Velto Error: velto.toml not found")
        return 1

    if not valid_package_name(name):
        print("Velto Error: Invalid package name")
        return 1

    package = packages_dir / name

    if not package.is_dir():
        print("Velto Error: Package not installed")
        return 1

    try:
        config = get_package_config(package)
    except Exception as error:
        print("Velto Error:", error)
        return 1

    print("Package information")
    print("Name:", config["name"])
    print("Version:", config["version"])
    print("Description:", config["description"])
    print("Author:", config["author"])
    print("Entry:", config["entry"])
    print("Dependencies:")

    if config["dependencies"]:
        for dependency, version in config["dependencies"].items():
            print("  " + dependency + " = " + version)
    else:
        print("  None")

    missing = dependency_status(config["dependencies"], get_packages_dir())

    if missing:
        print("Dependency problems:")
        for item in missing:
            print("  " + item)
    else:
        print("All dependencies satisfied")

    return 0


def check_dependencies():
    root = get_project_root()

    if root is None:
        print("Velto Error: velto.toml not found")
        return 1

    try:
        config = read_config(str(root / "velto.toml"))
    except Exception as error:
        print("Velto Error:", error)
        return 1

    packages_dir = get_packages_dir()
    missing = dependency_status(config["dependencies"], packages_dir)

    if missing:
        print("Dependency problems found:")
        for item in missing:
            print("  " + item)
        return 1

    print("All project dependencies satisfied")
    return 0


def remove_package(name):
    packages_dir = get_packages_dir()

    if packages_dir is None:
        print("Velto Error: velto.toml not found")
        return 1

    if not valid_package_name(name):
        print("Velto Error: Invalid package name")
        return 1

    package = packages_dir / name

    if not package.is_dir():
        print("Velto Error: Package not installed")
        return 1

    shutil.rmtree(package)
    print("Package removed:", name)
    return 0


def show_help():
    print("Velto Package Manager")
    print()
    print("Commands:")
    print("  install <package-path>")
    print("  upgrade <package-path>")
    print("  list")
    print("  info <package-name>")
    print("  check")
    print("  remove <package-name>")
    print("  help")


def main():
    if len(sys.argv) < 2:
        show_help()
        return 0

    command = sys.argv[1]

    if command == "install":
        if len(sys.argv) < 3:
            print("Velto Error: Package path is required")
            return 1
        return install_package(sys.argv[2])

    if command == "upgrade":
        if len(sys.argv) < 3:
            print("Velto Error: Package path is required")
            return 1
        return install_package(sys.argv[2], upgrade=True)

    if command == "list":
        return list_packages()

    if command == "info":
        if len(sys.argv) < 3:
            print("Velto Error: Package name is required")
            return 1
        return package_info(sys.argv[2])

    if command == "check":
        return check_dependencies()

    if command == "remove":
        if len(sys.argv) < 3:
            print("Velto Error: Package name is required")
            return 1
        return remove_package(sys.argv[2])

    if command in ("help", "--help", "-h"):
        show_help()
        return 0

    print("Velto Error: Unknown command")
    show_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
