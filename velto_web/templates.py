import html
import re
from pathlib import Path


class TemplateError(Exception):
    pass


class TemplateEngine:
    TOKEN_PATTERN = re.compile(r"({{.*?}}|{%.*?%})", re.DOTALL)

    def __init__(self, template_dir="templates"):
        self.template_dir = Path(template_dir).resolve()

    def _load(self, filename):
        path = (self.template_dir / filename).resolve()

        if path != self.template_dir and self.template_dir not in path.parents:
            raise TemplateError("Invalid template path")

        if not path.is_file():
            raise TemplateError(f"Template not found: {filename}")

        return path.read_text(encoding="utf-8")

    def _tokenize(self, source):
        return self.TOKEN_PATTERN.split(source)

    def _parse(self, tokens, index=0, endings=()):
        nodes = []

        while index < len(tokens):
            token = tokens[index]

            if token.startswith("{%") and token.endswith("%}"):
                tag = token[2:-2].strip()
                command = tag.split()[0] if tag else ""

                if command in endings:
                    return nodes, index + 1, command

                if command == "if":
                    expression = tag[3:].strip()
                    yes_nodes, index, ending = self._parse(
                        tokens, index + 1, ("else", "endif")
                    )

                    no_nodes = []

                    if ending == "else":
                        no_nodes, index, ending = self._parse(
                            tokens, index, ("endif",)
                        )

                    if ending != "endif":
                        raise TemplateError("Missing endif")

                    nodes.append(("if", expression, yes_nodes, no_nodes))
                    continue

                if command == "for":
                    match = re.fullmatch(
                        r"for\s+([A-Za-z_]\w*)\s+in\s+(.+)",
                        tag
                    )

                    if not match:
                        raise TemplateError("Invalid for statement")

                    variable, expression = match.groups()

                    body, index, ending = self._parse(
                        tokens, index + 1, ("endfor",)
                    )

                    if ending != "endfor":
                        raise TemplateError("Missing endfor")

                    nodes.append(("for", variable, expression, body))
                    continue

                if command == "block":
                    name = tag[6:].strip()

                    if not re.fullmatch(r"[A-Za-z_]\w*", name):
                        raise TemplateError("Invalid block name")

                    body, index, ending = self._parse(
                        tokens, index + 1, ("endblock",)
                    )

                    if ending != "endblock":
                        raise TemplateError("Missing endblock")

                    nodes.append(("block", name, body))
                    continue

                if command == "extends":
                    match = re.fullmatch(
                        r"""extends\s+["']([^"']+)["']""",
                        tag
                    )

                    if not match:
                        raise TemplateError("Invalid extends statement")

                    nodes.append(("extends", match.group(1)))
                    index += 1
                    continue

                raise TemplateError(f"Unknown template tag: {command}")

            if token.startswith("{{") and token.endswith("}}"):
                expression = token[2:-2].strip()
                nodes.append(("variable", expression))
            else:
                nodes.append(("text", token))

            index += 1

        if endings:
            raise TemplateError(f"Missing template tag: {endings[0]}")

        return nodes, index, None

    def _value(self, expression, context):
        expression = expression.strip()

        if expression.startswith("not "):
            return not self._condition(expression[4:], context)

        for operator in ("==", "!=", ">=", "<=", ">", "<"):
            if operator in expression:
                left, right = expression.split(operator, 1)
                a = self._value(left, context)
                b = self._value(right, context)

                try:
                    if operator == "==":
                        return a == b
                    if operator == "!=":
                        return a != b
                    if operator == ">=":
                        return a >= b
                    if operator == "<=":
                        return a <= b
                    if operator == ">":
                        return a > b
                    if operator == "<":
                        return a < b
                except TypeError:
                    return False

        if expression in ("True", "true"):
            return True

        if expression in ("False", "false"):
            return False

        if expression in ("None", "none", "null"):
            return None

        if (
            len(expression) >= 2
            and expression[0] == expression[-1]
            and expression[0] in ("'", '"')
        ):
            return expression[1:-1]

        if re.fullmatch(r"-?\d+", expression):
            return int(expression)

        if re.fullmatch(r"-?\d+\.\d+", expression):
            return float(expression)

        value = context

        for part in expression.split("."):
            if isinstance(value, dict):
                value = value.get(part)
            elif part.isdigit() and isinstance(value, (list, tuple)):
                position = int(part)
                value = value[position] if position < len(value) else None
            else:
                value = getattr(value, part, None)

            if value is None:
                break

        return value

    def _condition(self, expression, context):
        expression = expression.strip()

        if " or " in expression:
            return any(
                self._condition(part, context)
                for part in expression.split(" or ")
            )

        if " and " in expression:
            return all(
                self._condition(part, context)
                for part in expression.split(" and ")
            )

        return bool(self._value(expression, context))

    def _render_nodes(self, nodes, context, overrides=None):
        output = []

        if overrides is None:
            overrides = {}

        for node in nodes:
            kind = node[0]

            if kind == "text":
                output.append(node[1])

            elif kind == "variable":
                value = self._value(node[1], context)
                output.append(html.escape(str(value if value is not None else "")))

            elif kind == "if":
                branch = node[2] if self._condition(node[1], context) else node[3]
                output.append(
                    self._render_nodes(branch, context, overrides)
                )

            elif kind == "for":
                variable, expression, body = node[1], node[2], node[3]
                values = self._value(expression, context)

                if values is None:
                    values = []

                try:
                    for item in values:
                        child_context = dict(context)
                        child_context[variable] = item
                        output.append(
                            self._render_nodes(body, child_context, overrides)
                        )
                except TypeError:
                    raise TemplateError(
                        f"Value is not iterable: {expression}"
                    )

            elif kind == "block":
                block_nodes = overrides.get(node[1], node[2])
                output.append(
                    self._render_nodes(block_nodes, context, overrides)
                )

        return "".join(output)

    def _collect_blocks(self, nodes):
        blocks = {}

        for node in nodes:
            if node[0] == "block":
                blocks[node[1]] = node[2]
                blocks.update(self._collect_blocks(node[2]))

            elif node[0] == "if":
                blocks.update(self._collect_blocks(node[2]))
                blocks.update(self._collect_blocks(node[3]))

            elif node[0] == "for":
                blocks.update(self._collect_blocks(node[3]))

        return blocks

    def render(self, filename, context=None):
        context = dict(context or {})
        source = self._load(filename)
        nodes, _, _ = self._parse(self._tokenize(source))

        parent = None

        for node in nodes:
            if node[0] == "extends":
                parent = node[1]
                break

        if parent:
            overrides = self._collect_blocks(nodes)
            parent_source = self._load(parent)
            parent_nodes, _, _ = self._parse(
                self._tokenize(parent_source)
            )
            return self._render_nodes(
                parent_nodes, context, overrides
            )

        return self._render_nodes(nodes, context)
