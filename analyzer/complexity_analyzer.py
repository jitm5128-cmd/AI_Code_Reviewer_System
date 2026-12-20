
import ast

from radon.complexity import cc_visit
from radon.metrics import mi_visit


class ComplexityVisitor(ast.NodeVisitor):

    def __init__(self):
        self.loop_depth = 0
        self.max_loop_depth = 0
        self.total_loops = 0
        self.collections = 0
        self.comprehensions = 0
        self.sorting_calls = 0
        self.recursive_functions = set()
        self.current_functions = []

    def visit_For(self, node):

        self.total_loops += 1
        self.loop_depth += 1

        self.max_loop_depth = max(
            self.max_loop_depth,
            self.loop_depth
        )

        self.generic_visit(node)
        self.loop_depth -= 1

    visit_AsyncFor = visit_For
    visit_While = visit_For

    def visit_FunctionDef(self, node):

        self.current_functions.append(node.name)
        self.generic_visit(node)
        self.current_functions.pop()

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Call(self, node):

        if isinstance(node.func, ast.Name):

            name = node.func.id

            if name in self.current_functions:
                self.recursive_functions.add(name)

            if name == "sorted":
                self.sorting_calls += 1
                self.collections += 1

            if name in ["list", "dict", "set"]:
                self.collections += 1

        elif isinstance(node.func, ast.Attribute):

            if node.func.attr == "sort":
                self.sorting_calls += 1

            if node.func.attr in [
                "append", "extend", "add", "update"
            ]:
                self.collections += 1

        self.generic_visit(node)

    def visit_List(self, node):
        self.collections += 1
        self.generic_visit(node)

    def visit_Dict(self, node):
        self.collections += 1
        self.generic_visit(node)

    def visit_Set(self, node):
        self.collections += 1
        self.generic_visit(node)

    def visit_comprehension_expression(self, node):

        self.comprehensions += 1
        self.collections += 1

        depth = len(node.generators)

        self.max_loop_depth = max(
            self.max_loop_depth,
            self.loop_depth + depth
        )

        self.loop_depth += depth
        self.generic_visit(node)
        self.loop_depth -= depth

    visit_ListComp = visit_comprehension_expression
    visit_SetComp = visit_comprehension_expression
    visit_DictComp = visit_comprehension_expression

    def visit_GeneratorExp(self, node):

        depth = len(node.generators)

        self.max_loop_depth = max(
            self.max_loop_depth,
            self.loop_depth + depth
        )

        self.loop_depth += depth
        self.generic_visit(node)
        self.loop_depth -= depth


def get_time_complexity(visitor):

    if visitor.recursive_functions:
        return "Unknown - recursive analysis required"

    depth = visitor.max_loop_depth

    if visitor.sorting_calls:

        if depth > 0:
            return "Unknown - loops and sorting detected"

        return "O(n log n) - estimated"

    if depth == 0:
        return "O(1) - estimated"

    if depth == 1:
        return "O(n) - estimated"

    if depth == 2:
        return "O(n²) - estimated"

    if depth == 3:
        return "O(n³) - estimated"

    return f"O(n^{depth}) - estimated"


def get_space_complexity(visitor):

    if visitor.recursive_functions:
        return "Unknown - recursion stack involved"

    if visitor.collections:
        return "Unknown - dynamic collections detected"

    return "O(1) - estimated"


def analyze_complexity(code):

    try:
        tree = ast.parse(code)

    except SyntaxError as error:

        return {
            "error": str(error)
        }

    visitor = ComplexityVisitor()
    visitor.visit(tree)

    functions = []

    for block in cc_visit(code):

        functions.append({
            "name": block.name,
            "line": block.lineno,
            "cyclomatic_complexity": block.complexity,
            "type": type(block).__name__
        })

    maintainability = round(
        mi_visit(code, multi=True), 2
    )

    recommendations = []

    if visitor.max_loop_depth >= 2:
        recommendations.append(
            "Review nested loops for possible optimization."
        )

    if visitor.recursive_functions:
        recommendations.append(
            "Review recursion depth and termination conditions."
        )

    if maintainability < 65:
        recommendations.append(
            "Consider simplifying and refactoring the code."
        )

    for function in functions:

        if function["cyclomatic_complexity"] > 10:

            recommendations.append(
                f"Reduce branching in {function['name']}."
            )

    if not recommendations:
        recommendations.append(
            "No major complexity warning detected."
        )

    return {
        "time_complexity": get_time_complexity(visitor),
        "space_complexity": get_space_complexity(visitor),
        "nested_loop_depth": visitor.max_loop_depth,
        "total_loops": visitor.total_loops,
        "comprehensions": visitor.comprehensions,
        "maintainability_index": maintainability,
        "recursive_functions": sorted(
            visitor.recursive_functions
        ),
        "functions": functions,
        "recommendations": recommendations
    }
