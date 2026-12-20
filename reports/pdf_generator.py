
from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape
from textwrap import wrap

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4


def generate_pdf_report(
    code="",
    complexity_results=None,
    test_cases=None,
    repository_results=None
):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    elements = []

    def add_heading(text):

        elements.append(
            Paragraph(escape(str(text)), styles["Heading2"])
        )

        elements.append(Spacer(1, 8))

    def add_text(text):

        safe_text = escape(str(text)).replace(
            "\n", "<br/>"
        )

        elements.append(
            Paragraph(safe_text, styles["BodyText"])
        )

        elements.append(Spacer(1, 6))

    def add_code(source):

        for line in source.splitlines():

            wrapped = wrap(
                line,
                width=85,
                replace_whitespace=False,
                drop_whitespace=False
            ) or [""]

            for part in wrapped:

                safe_line = escape(part).replace(
                    " ", "&#160;"
                )

                elements.append(
                    Paragraph(
                        '<font name="Courier" size="8">'
                        + safe_line +
                        "</font>",
                        styles["BodyText"]
                    )
                )

    def add_table(rows, widths):

        formatted = [
            [
                Paragraph(
                    escape(str(value)),
                    styles["BodyText"]
                )
                for value in row
            ]
            for row in rows
        ]

        table = Table(
            formatted,
            colWidths=widths,
            repeatRows=1
        )

        table.setStyle(TableStyle([
            (
                "BACKGROUND",
                (0, 0), (-1, 0),
                colors.HexColor("#DCE6F1")
            ),
            (
                "GRID",
                (0, 0), (-1, -1),
                0.5,
                colors.lightgrey
            ),
            (
                "VALIGN",
                (0, 0), (-1, -1),
                "TOP"
            ),
            (
                "BOTTOMPADDING",
                (0, 0), (-1, -1),
                8
            ),
            (
                "ROWBACKGROUNDS",
                (0, 1), (-1, -1),
                [colors.white, colors.whitesmoke]
            )
        ]))

        elements.append(table)
        elements.append(Spacer(1, 12))

    elements.append(
        Paragraph(
            "AI Code Reviewer",
            styles["Title"]
        )
    )

   


    add_heading("2. Complexity Analysis")

    if complexity_results:

        if "error" in complexity_results:

            add_text(complexity_results["error"])

        else:

            rows = [
                ["Metric", "Result"],
                [
                    "Time complexity",
                    complexity_results.get("time_complexity")
                ],
                [
                    "Space complexity",
                    complexity_results.get("space_complexity")
                ],
                [
                    "Nested loop depth",
                    complexity_results.get("nested_loop_depth")
                ],
                [
                    "Maintainability index",
                    complexity_results.get("maintainability_index")
                ]
            ]

            add_table(rows, [180, 320])

            add_heading("Recommendations")

            for item in complexity_results.get(
                "recommendations", []
            ):
                add_text(item)

    else:

        add_text("Complexity analysis was not performed.")

    add_heading("3. Generated Test Cases")

    if test_cases:

        add_text(
            "AI-generated tests. Execution and correctness "
            "have not been verified."
        )

        add_code(test_cases)

    else:

        add_text("Test cases were not generated.")

    add_heading("4. GitHub Repository Analysis")

    if repository_results:

        add_text(
            "Repository: "
            + repository_results["repository"]
        )

        add_text(
            "Commit: "
            + repository_results["commit_sha"]
        )

        add_text(
            f"Analyzed files: "
            f"{repository_results['analyzed_files']}"
        )

      

        
        rows = [
            [
                "File",
                "Lines",
                "Time Complexity",
                "Space Complexity",
                "Maintainability"
            ]
        ]

        for item in repository_results["results"]:

            complexity = item.get("complexity", {})

            rows.append([
                item["file"],
                item.get("lines", 0),
                complexity.get("time_complexity", "N/A"),
                complexity.get("space_complexity", "N/A"),
                complexity.get("maintainability_index", "N/A")
            ])

        add_table(rows, [180, 40, 90, 90, 100])


        if repository_results.get("truncated"):
            add_text(
                "Warning: GitHub returned a partial file tree."
            )

        for item in repository_results.get("errors", []):

            add_text(
                f"Analysis failed: {item['file']} - "
                f"{item['error']}"
            )

    else:

        add_text("Repository analysis was not performed.")

    if code:

        add_heading("5. Original Source Code")

        add_code(code)

    add_heading("Limitations")

    add_text(
        "Complexity results are heuristic estimates. "
        "software. Generated tests require manual validation."
    )

    def add_page_number(canvas, doc):

        canvas.setFont("Helvetica", 9)

        canvas.drawRightString(
            A4[0] - 40,
            20,
            f"Page {doc.page}"
        )

    document.build(
        elements,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )

    buffer.seek(0)

    return buffer.getvalue()
