import re

class Router:
    def __init__(self):
        self.routes = []

    def add(self, method, path, handler):
        if not path.startswith("/"):
            raise ValueError("Route path must start with /")

        parameter_names = re.findall(
            r"\{([A-Za-z_][A-Za-z0-9_]*)\}", path
        )

        if len(parameter_names) != len(set(parameter_names)):
            raise ValueError("Duplicate route parameter")

        pattern = re.escape(path)

        for name in parameter_names:
            pattern = pattern.replace(
                re.escape("{" + name + "}"),
                r"(?P<" + name + r">[^/]+)"
            )

        compiled = re.compile("^" + pattern + "$")

        self.routes = [
            route for route in self.routes
            if not (
                route["method"] == method.upper()
                and route["path"] == path
            )
        ]

        self.routes.append({
            "method": method.upper(),
            "path": path,
            "handler": handler,
            "pattern": compiled,
            "parameters": len(parameter_names)
        })

        self.routes.sort(key=lambda route: route["parameters"])

    def get(self, path, handler):
        self.add("GET", path, handler)

    def post(self, path, handler):
        self.add("POST", path, handler)

    def put(self, path, handler):
        self.add("PUT", path, handler)

    def delete(self, path, handler):
        self.add("DELETE", path, handler)

    def resolve(self, method, path):
        for route in self.routes:
            match = route["pattern"].fullmatch(path)

            if match and route["method"] == method.upper():
                return route["handler"], match.groupdict()

        return None

    def allowed_methods(self, path):
        methods = []

        for route in self.routes:
            if route["pattern"].fullmatch(path):
                methods.append(route["method"])

        return sorted(set(methods))
