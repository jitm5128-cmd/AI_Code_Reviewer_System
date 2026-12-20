import ast


def extract_features(code):

    try:

        # Parse Python source code
        tree = ast.parse(code)

    except SyntaxError:

        return {
            "lines": len(code.splitlines()),
            "functions": 0,
            "classes": 0,
            "loops": 0,
            "conditions": 0,
            "imports": 0,
            "variables": 0,
            "function_calls": 0,
            "syntax_error": True
        }

    functions = 0
    classes = 0
    loops = 0
    conditions = 0
    imports = 0
    variables = 0
    function_calls = 0

    for node in ast.walk(tree):

        if isinstance(
            node,
            (ast.FunctionDef, ast.AsyncFunctionDef)
        ):
            functions += 1

        elif isinstance(node, ast.ClassDef):
            classes += 1

        elif isinstance(
            node,
            (ast.For, ast.While)
        ):
            loops += 1

        elif isinstance(
            node,
            (ast.If, ast.IfExp)
        ):
            conditions += 1

    
        elif isinstance(
            node,
            (ast.Import, ast.ImportFrom)
        ):
            imports += 1

    
        elif isinstance(node, ast.Name):

            if isinstance(
                node.ctx,
                ast.Store
            ):
                variables += 1


        elif isinstance(node, ast.Call):
            function_calls += 1

    return {

        "lines": len(
            code.splitlines()
        ),

        "functions": functions,

        "classes": classes,

        "loops": loops,

        "conditions": conditions,

        "imports": imports,

        "variables": variables,

        "function_calls": function_calls,

        "syntax_error": False
    }
    
