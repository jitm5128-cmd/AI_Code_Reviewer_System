import subprocess
import tempfile
import os
import json


def run_static_analysis(code):
    """
    Run Pylint static analysis on Python source code.
    The submitted code is analyzed, not executed.
    """

    temp_file = None

    try:

        code = code.replace("\r\n", "\n")
        code = code.replace("\r", "\n")


        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".py",
            delete=False,
            encoding="utf-8",
            newline="\n"
        ) as file:

            file.write(code)
            temp_file = file.name



        result = subprocess.run(
            [
                "python",
                "-m",
                "pylint",
                temp_file,
                "--output-format=json",
                "--disable=C0304,C0114,C0116"
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30
        )



        output = result.stdout.strip()

        if not output:
            return []


        try:

            pylint_results = json.loads(output)

        except json.JSONDecodeError:

            return [
                {
                    "type": "Error",
                    "code": "PARSER_ERROR",
                    "message": output,
                    "line": None,
                    "column": None
                }
            ]



        issues = []

        for item in pylint_results:

            message_type = item.get(
                "type",
                "info"
            )

            message_id = item.get(
                "message-id",
                ""
            )

            message = item.get(
                "message",
                ""
            )

            line = item.get(
                "line",
                None
            )

            column = item.get(
                "column",
                None
            )


            if message_type == "error":

                issue_type = "Error"

            elif message_type == "fatal":

                issue_type = "Fatal"

            elif message_type == "warning":

                issue_type = "Warning"

            elif message_type == "convention":

                issue_type = "Convention"

            elif message_type == "refactor":

                issue_type = "Refactor"

            else:

                issue_type = "Info"

            issues.append(
                {
                    "type": issue_type,
                    "code": message_id,
                    "message": message,
                    "line": line,
                    "column": column
                }
            )

        return issues

    except subprocess.TimeoutExpired:

        return [
            {
                "type": "Error",
                "code": "TIMEOUT",
                "message": "Pylint analysis timed out.",
                "line": None,
                "column": None
            }
        ]

    except Exception as error:

        return [
            {
                "type": "Error",
                "code": "ANALYZER_ERROR",
                "message": str(error),
                "line": None,
                "column": None
            }
        ]

    finally:


        if temp_file is not None:

            if os.path.exists(temp_file):

                os.remove(temp_file)