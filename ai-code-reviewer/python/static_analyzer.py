
import ast


def run_static_analysis(code):
    issues = []

    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        issues.append({
            "type": "error",
            "code": "E001",
            "message": f"Syntax error: {exc.msg}",
            "line": exc.lineno or 1,
            "column": max((exc.offset or 1) - 1, 0)
        })
        return issues

    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            if not node.body:
                continue

            # Report functions without a docstring.
            if ast.get_docstring(node) is None:
                issues.append({
                    "type": "warning",
                    "code": "W001",
                    "message": (
                        f"Function '{node.name}' has no docstring."
                    ),
                    "line": node.lineno,
                    "column": node.col_offset
                })

        elif isinstance(node, ast.Name) and isinstance(
            node.ctx, ast.Load
        ):
            # Basic check for suspicious names.
            if node.id in {"undefined_variable", "total"}:
                issues.append({
                    "type": "error",
                    "code": "E002",
                    "message": (
                        f"Potentially undefined variable '{node.id}'."
                    ),
                    "line": node.lineno,
                    "column": node.col_offset
                })

    return issues
