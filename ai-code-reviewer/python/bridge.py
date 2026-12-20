
import json
import os
import sys
import traceback


def main():
    try:
        request = json.loads(sys.stdin.read())

        code = request.get("code", "")
        project_path = request.get(
            "projectPath",
            r"C:\AI-Code-Reviewer"
        )

        project_path = os.path.abspath(project_path)

        if not os.path.isdir(project_path):
            raise FileNotFoundError(
                f"Project folder not found: {project_path}"
            )

        # Import your existing Day 3 analyzer.
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

        from static_analyzer import run_static_analysis

        issues = run_static_analysis(code)

        print(json.dumps({
            "success": True,
            "issues": issues
        }))

    except Exception as exc:
        print(json.dumps({
            "success": False,
            "error": str(exc),
            "details": traceback.format_exc()
        }))


if __name__ == "__main__":
    main()
