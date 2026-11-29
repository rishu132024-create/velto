# Velto Package System

## Package Structure

A Velto package uses this structure:

    hello_package/
    ├── velto.toml
    ├── README.md
    ├── src/
    │   ├── main.vlt
    │   └── __init__.vlt
    └── tests/
        └── test_main.vlt

## Package Manifest

The package configuration file is named velto.toml.

Example:

    [project]
    name = "hello_package"
    version = "0.2.0"
    description = "A sample Velto package"
    author = "Velto Developer"
    language = "velto"
    entry = "src/main.vlt"

    [dependencies]

## Install

    python velto_packages.py install examples/packages/hello_package

## List

    python velto_packages.py list

## Package Information

    python velto_packages.py info hello_package

## Upgrade

    python velto_packages.py upgrade examples/packages/hello_package

## Remove

    python velto_packages.py remove hello_package

## Dependency Check

    python velto_packages.py check

## Registry

    python velto_registry.py list
    python velto_registry.py search math
    python velto_registry.py info hello_package

## Publish

    python velto_publish.py examples/packages/hello_package

Publishing currently updates the local JSON registry. It does not upload packages to an online server.
