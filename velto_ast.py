from pathlib import Path

from velto_parser import (
    Program,
    NumberNode,
    StringNode,
    BooleanNode,
    NoneNode,
    IdentifierNode,
    ListNode,
    DictionaryNode,
    TupleNode,
    IndexNode,
    BinaryOpNode,
    AssignmentNode,
    IndexAssignmentNode,
    SayNode,
    ExpressionStatementNode,
    IfNode,
    WhileNode,
    ForNode,
    BreakNode,
    ContinueNode,
    FunctionDefNode,
    CallNode,
    ReturnNode,
    ImportNode,
    ParserError,
    parse
)

from velto_lexer import tokenize
from velto_stdlib import BUILTINS, StdLibError


class ASTInterpreterError(Exception):

    def __init__(self, message, line=None):
        self.message = message
        self.line = line
        super().__init__(message)


class BreakSignal(Exception):
    pass


class ContinueSignal(Exception):
    pass


class ReturnSignal(Exception):

    def __init__(self, value):
        self.value = value


class Scope:

    def __init__(self, parent=None):
        self.values = {}
        self.functions = {}
        self.parent = parent

    def define(self, name, value):
        self.values[name] = value

    def assign(self, name, value):
        self.values[name] = value

    def contains(self, name):
        if name in self.values:
            return True

        if self.parent is not None:
            return self.parent.contains(name)

        return False

    def get(self, name):
        if name in self.values:
            return self.values[name]

        if self.parent is not None:
            return self.parent.get(name)

        raise KeyError(name)

    def define_function(self, name, function):
        self.functions[name] = function

    def get_function(self, name):
        if name in self.functions:
            return self.functions[name]

        if self.parent is not None:
            return self.parent.get_function(name)

        raise KeyError(name)


class Function:

    def __init__(
        self,
        name,
        parameters,
        body,
        closure
    ):
        self.name = name
        self.parameters = parameters
        self.body = body
        self.closure = closure


class Module:

    def __init__(self, name):
        self.name = name
        self.variables = {}
        self.functions = {}
        self.scope = None


class ASTInterpreter:

    def __init__(self):
        self.scope = Scope()
        self.modules = {}
        self.loop_limit = 10000

    @property
    def variables(self):
        return self.scope.values

    @variables.setter
    def variables(self, values):
        self.scope.values = values

    @property
    def functions(self):
        return self.scope.functions

    @functions.setter
    def functions(self, functions):
        self.scope.functions = functions

    def error(self, message, node=None):
        line = None

        if node is not None:
            line = getattr(node, "line", None)

        raise ASTInterpreterError(
            message,
            line
        )

    def evaluate(self, node):

        if isinstance(node, NumberNode):
            return node.value

        if isinstance(node, StringNode):
            return node.value

        if isinstance(node, BooleanNode):
            return node.value

        if isinstance(node, NoneNode):
            return None

        if isinstance(node, IdentifierNode):

            if "." in node.name:
                parts = node.name.split(".")
                module_name = parts[0]
                member_name = ".".join(parts[1:])

                if module_name in self.modules:
                    module = self.modules[module_name]

                    if member_name in module.variables:
                        return module.variables[member_name]

                    self.error(
                        f"Module member not found: {node.name}",
                        node
                    )

            try:
                return self.scope.get(node.name)

            except KeyError:
                self.error(
                    f"Variable not found: {node.name}",
                    node
                )

        if isinstance(node, ListNode):
            return [
                self.evaluate(element)
                for element in node.elements
            ]

        if isinstance(node, TupleNode):
            return tuple(
                self.evaluate(element)
                for element in node.elements
            )

        if isinstance(node, DictionaryNode):
            result = {}

            for key_node, value_node in node.pairs:
                key = self.evaluate(key_node)
                value = self.evaluate(value_node)

                try:
                    result[key] = value

                except TypeError:
                    self.error(
                        "Dictionary key must be hashable",
                        key_node
                    )

            return result

        if isinstance(node, IndexNode):
            value = self.evaluate(node.value)
            index = self.evaluate(node.index)

            try:
                return value[index]

            except KeyError:
                self.error(
                    f"Key not found: {index}",
                    node
                )

            except (IndexError, TypeError):
                self.error(
                    f"Invalid index: {index}",
                    node
                )

        if isinstance(node, BinaryOpNode):
            return self.evaluate_binary(node)

        if isinstance(node, CallNode):
            return self.call_function(node)

        self.error(
            f"Unknown expression node: {type(node).__name__}",
            node
        )

    def evaluate_binary(self, node):
        left = self.evaluate(node.left)
        right = self.evaluate(node.right)
        operator = node.operator

        try:
            if operator == "+":
                return left + right

            if operator == "-":
                return left - right

            if operator == "*":
                return left * right

            if operator == "/":
                return left / right

            if operator == "%":
                return left % right

            if operator == "==":
                return left == right

            if operator == "!=":
                return left != right

            if operator == "<":
                return left < right

            if operator == ">":
                return left > right

            if operator == "<=":
                return left <= right

            if operator == ">=":
                return left >= right

        except (TypeError, ZeroDivisionError) as error:
            self.error(str(error), node)

        self.error(
            f"Unknown operator: {operator}",
            node
        )

    def execute(self, node):

        if isinstance(node, Program):
            for statement in node.statements:
                self.execute(statement)

            return

        if isinstance(node, ImportNode):
            self.import_module(node)
            return

        if isinstance(node, AssignmentNode):
            value = self.evaluate(node.value)

            self.scope.assign(
                node.name,
                value
            )

            return

        if isinstance(node, IndexAssignmentNode):
            target = self.evaluate(node.target)
            index = self.evaluate(node.index)
            value = self.evaluate(node.value)

            if not isinstance(target, (list, dict)):
                self.error(
                    "Index assignment requires a list or dictionary",
                    node
                )

            try:
                target[index] = value

            except (IndexError, KeyError, TypeError):
                self.error(
                    f"Invalid index: {index}",
                    node
                )

            return

        if isinstance(node, SayNode):
            print(self.evaluate(node.value))
            return

        if isinstance(node, ExpressionStatementNode):
            self.evaluate(node.expression)
            return

        if isinstance(node, IfNode):
            condition = self.evaluate(node.condition)

            if condition:
                self.execute_block(node.body)

            elif node.else_body is not None:
                self.execute_block(node.else_body)

            return

        if isinstance(node, WhileNode):
            count = 0

            while self.evaluate(node.condition):
                count += 1

                if count > self.loop_limit:
                    self.error(
                        "Possible infinite loop",
                        node
                    )

                try:
                    self.execute_block(node.body)

                except ContinueSignal:
                    continue

                except BreakSignal:
                    break

            return

        if isinstance(node, ForNode):
            iterable = self.evaluate(node.iterable)

            try:
                values = list(iterable)

            except TypeError:
                self.error(
                    "Object is not iterable",
                    node
                )

            if len(values) > self.loop_limit:
                self.error(
                    "For loop iteration limit exceeded",
                    node
                )

            for value in values:
                self.scope.assign(
                    node.variable,
                    value
                )

                try:
                    self.execute_block(node.body)

                except ContinueSignal:
                    continue

                except BreakSignal:
                    break

            return

        if isinstance(node, BreakNode):
            raise BreakSignal()

        if isinstance(node, ContinueNode):
            raise ContinueSignal()

        if isinstance(node, FunctionDefNode):
            parameters = []

            for parameter_name, default_expression, has_default in node.parameters:
                if has_default:
                    default_value = self.evaluate(default_expression)
                else:
                    default_value = None

                parameters.append((
                    parameter_name,
                    has_default,
                    default_value
                ))

            function = Function(
                node.name,
                parameters,
                node.body,
                self.scope
            )

            self.scope.define_function(
                node.name,
                function
            )

            return

        if isinstance(node, ReturnNode):
            if node.expression is None:
                raise ReturnSignal(None)

            value = self.evaluate(node.expression)
            raise ReturnSignal(value)

        self.error(
            f"Unknown statement node: {type(node).__name__}",
            node
        )

    def execute_block(self, statements):
        for statement in statements:
            self.execute(statement)

    def call_function(self, node):
        arguments = [
            self.evaluate(argument)
            for argument in node.arguments
        ]

        keyword_arguments = [
            (name, self.evaluate(value))
            for name, value in node.keyword_arguments
        ]

        if node.name in BUILTINS:
            if keyword_arguments:
                self.error(
                    "Built-in functions do not support keyword arguments yet",
                    node
                )

            try:
                return BUILTINS[node.name](arguments)

            except StdLibError as error:
                self.error(str(error), node)

        if "." in node.name:
            parts = node.name.split(".")
            module_name = parts[0]
            function_name = ".".join(parts[1:])

            if module_name not in self.modules:
                self.error(
                    f"Module not found: {module_name}",
                    node
                )

            return self.call_module_function(
                self.modules[module_name],
                function_name,
                node,
                arguments,
                keyword_arguments
            )

        try:
            function = self.scope.get_function(node.name)

        except KeyError:
            self.error(
                f"Function not found: {node.name}",
                node
            )

        return self.execute_function(
            function,
            node,
            arguments,
            keyword_arguments
        )

    def execute_function(
        self,
        function,
        node,
        arguments,
        keyword_arguments=None
    ):
        parameters = function.parameters
        keyword_arguments = keyword_arguments or []

        parameter_names = [
            name for name, has_default, value in parameters
        ]

        required_count = sum(
            1 for name, has_default, value in parameters
            if not has_default
        )

        total_count = len(parameters)

        if not keyword_arguments and (
            len(arguments) < required_count
            or len(arguments) > total_count
        ):
            self.error(
                f"Function {function.name} expects "
                f"{required_count} to {total_count} arguments, "
                f"got {len(arguments)}",
                node
            )

        if len(arguments) > total_count:
            self.error(
                f"Function {function.name} expects "
                f"{required_count} to {total_count} arguments, "
                f"got {len(arguments)}",
                node
            )

        assigned = {}

        for index, value in enumerate(arguments):
            assigned[parameter_names[index]] = value

        for name, value in keyword_arguments:
            if name not in parameter_names:
                self.error(
                    f"Function {function.name} got an unexpected keyword argument: {name}",
                    node
                )

            if name in assigned:
                self.error(
                    f"Function {function.name} got multiple values for argument: {name}",
                    node
                )

            assigned[name] = value

        for name, has_default, default_value in parameters:
            if name not in assigned:
                if has_default:
                    assigned[name] = default_value
                else:
                    self.error(
                        f"Function {function.name} is missing required argument: {name}",
                        node
                    )

        old_scope = self.scope
        local_scope = Scope(parent=function.closure)
        self.scope = local_scope

        try:
            for name in parameter_names:
                local_scope.define(name, assigned[name])

            try:
                self.execute_block(function.body)
            except ReturnSignal as signal:
                return signal.value

        finally:
            self.scope = old_scope

        return None

    def call_module_function(
        self,
        module,
        function_name,
        node,
        arguments,
        keyword_arguments=None
    ):
        if function_name not in module.functions:
            self.error(
                f"Module function not found: "
                f"{module.name}.{function_name}",
                node
            )

        function = module.functions[function_name]

        return self.execute_function(
            function,
            node,
            arguments,
            keyword_arguments
        )

    def import_module(self, node):
        module_name = node.module

        if module_name in self.modules:
            return

        module_path = None
        package_dir = None

        try:
            from velto_config import find_config, read_config

            config_path = find_config()

            if config_path is not None:
                project_root = Path(config_path).parent
                candidate = (
                    project_root
                    / ".velto"
                    / "packages"
                    / module_name
                )

                if candidate.is_dir():
                    package_dir = candidate
                    package_config_path = candidate / "velto.toml"

                    if not package_config_path.is_file():
                        self.error(
                            f"Package manifest not found: {module_name}",
                            node
                        )

                    package_config = read_config(
                        str(package_config_path)
                    )

                    entry = package_config.get("entry", "src/main.vlt")
                    module_path = candidate / entry

                    if not module_path.is_file():
                        self.error(
                            f"Package entry file not found: {module_name}",
                            node
                        )

            if module_path is None:
                module_path = (
                    Path(__file__).resolve().parent
                    / "examples"
                    / f"{module_name}.vlt"
                )

            if not module_path.is_file():
                self.error(
                    f"Module not found: {module_name}",
                    node
                )

            source = module_path.read_text(encoding="utf-8")
            tokens = tokenize(source)
            tree = parse(tokens)

        except ParserError as error:
            self.error(
                f"Module '{module_name}' parse error: {error.message}",
                node
            )

        except ASTInterpreterError:
            raise

        except Exception as error:
            self.error(
                f"Module '{module_name}' import error: {error}",
                node
            )

        module_interpreter = ASTInterpreter()

        try:
            module_interpreter.execute(tree)

        except ASTInterpreterError as error:
            self.error(
                f"Module '{module_name}' error: {error.message}",
                node
            )

        module = Module(module_name)
        module.scope = module_interpreter.scope
        module.variables = dict(module.scope.values)
        module.functions = dict(module.scope.functions)

        self.modules[module_name] = module


def run_ast(tree):
    interpreter = ASTInterpreter()
    interpreter.execute(tree)
