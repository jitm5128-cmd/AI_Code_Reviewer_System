
import hashlib
import streamlit as st

from analyzer.complexity_analyzer import analyze_complexity
from llm.test_generator import generate_test_cases
from github_analysis.repo_analyzer import analyze_repository
from reports.pdf_generator import generate_pdf_report


def render_advanced_features(code):

    code = code or ""

    code_hash = hashlib.sha256(
        code.encode("utf-8")
    ).hexdigest()

    if st.session_state.get("advanced_code_hash") != code_hash:

        st.session_state["advanced_code_hash"] = code_hash
        st.session_state["complexity_results"] = None
        st.session_state["generated_tests"] = None

    st.divider()

    st.header("Advanced Code Analysis")

    complexity_tab, test_tab, github_tab, report_tab = (
        st.tabs([
            "Complexity",
            "Test Cases",
            "GitHub",
            "PDF Report"
        ])
    )


    with complexity_tab:

        st.subheader("Algorithm Complexity Analysis")

        if st.button(
            "Analyze Code Complexity",
            key="complexity_scan"
        ):

            if not code.strip():

                st.warning("Please enter Python code.")

            else:

                st.session_state["complexity_results"] = None

                try:

                    with st.spinner(
                        "Analyzing complexity..."
                    ):

                        st.session_state["complexity_results"] = (
                            analyze_complexity(code)
                        )

                except Exception as error:

                    st.error(str(error))

        result = st.session_state.get("complexity_results")

        if result:

            if "error" in result:

                st.error(result["error"])

            else:

                col1, col2 = st.columns(2)

                col1.metric(
                    "Estimated Time Complexity",
                    result["time_complexity"]
                )

                col2.metric(
                    "Estimated Space Complexity",
                    result["space_complexity"]
                )

                col3, col4 = st.columns(2)

                col3.metric(
                    "Nested Loop Depth",
                    result["nested_loop_depth"]
                )

                col4.metric(
                    "Maintainability Index",
                    result["maintainability_index"]
                )

                st.caption(
                    "Complexity values are heuristic estimates."
                )

                if result["functions"]:

                    st.subheader("Function-wise Complexity")

                    st.dataframe(
                        result["functions"],
                        use_container_width=True
                    )

                if result["recursive_functions"]:

                    st.warning(
                        "Recursive functions: "
                        + ", ".join(
                            result["recursive_functions"]
                        )
                    )

                st.subheader("Recommendations")

                for item in result["recommendations"]:

                    st.info(item)


    with test_tab:

        st.subheader("AI Test Case Generator")

        st.caption(
            "Source code is sent to the configured Gemini API."
        )

        if st.button(
            "Generate Test Cases",
            key="generate_tests"
        ):

            if not code.strip():

                st.warning("Please enter Python code.")

            else:

                st.session_state["generated_tests"] = None

                try:

                    with st.spinner(
                        "Gemini is generating test cases..."
                    ):

                        st.session_state["generated_tests"] = (
                            generate_test_cases(code)
                        )

                except Exception as error:

                    st.error(str(error))

        tests = st.session_state.get("generated_tests")

        if tests:

            st.success("Test cases generated successfully.")

            st.code(tests, language="python")

            st.download_button(
                label="Download Pytest File",
                data=tests,
                file_name="test_solution.py",
                mime="text/x-python",
                key="download_tests"
            )

            st.download_button(
                label="Download Original Source",
                data=code,
                file_name="solution.py",
                mime="text/x-python",
                key="download_solution"
            )

            st.warning(
                "Generated tests are not executed automatically. "
                "Review both files before running them."
            )

  

    with github_tab:

        st.subheader("GitHub Repository Analyzer")

        repo_url = st.text_input(
            "Enter Public GitHub Repository URL",
            placeholder=(
                "https://github.com/username/repository"
            ),
            key="repo_url"
        )

        max_files = st.slider(
            "Maximum Python files to analyze",
            min_value=1,
            max_value=20,
            value=5
        )

        if st.button(
            "Analyze Repository",
            key="github_scan"
        ):

            if not repo_url.strip():

                st.warning("Enter a GitHub repository URL.")

            else:

                st.session_state["repository_results"] = None

                progress = st.progress(0.0)

                try:

                    with st.spinner(
                        "Analyzing repository files..."
                    ):

                        st.session_state["repository_results"] = (
                            analyze_repository(
                                repo_url,
                                max_files=max_files,
                                progress_callback=progress.progress
                            )
                        )

                except Exception as error:

                    st.error(str(error))

                finally:

                    progress.empty()

        repo_result = st.session_state.get(
            "repository_results"
        )

        if repo_result:

            st.write(
                "Repository:",
                repo_result["repository"]
            )

            st.caption(
                "Commit: " + repo_result["commit_sha"]
            )

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Files Analyzed",
                repo_result["analyzed_files"]
            )

            col2.metric(
                "Total Lines",
                repo_result["total_lines"]
            )

            col3.metric(
                "Security Issues",
                repo_result.get("total_security_issues", "N/A")
            )

            st.caption(
                f"Selected {repo_result['selected_files']} "
                f"of {repo_result['total_python_files']} "
                "eligible Python files."
            )

            if repo_result["truncated"]:

                st.warning(
                    "GitHub returned a partial file tree."
                )

            table_data = []

            for item in repo_result["results"]:

                table_data.append({
                    "File": item["file"],
                    "Lines": item["lines"],
                    "Security Issues": item.get("security_issues", "N/A"),
                    "Time Complexity": item["complexity"].get(
                        "time_complexity", "N/A"
                    ),
                    "Maintainability": item["complexity"].get(
                        "maintainability_index", "N/A"
                    )
                })

            st.dataframe(
                table_data,
                use_container_width=True
            )

            for item in repo_result["results"]:

                with st.expander(item["file"]):

                    st.write(
                        "Security issues:",
                        item.get("security_issues", "N/A")
                    )

                    st.json(item["complexity"])

                    if item.get("security_details"):

                        st.json(item["security_details"])

            for error in repo_result["errors"]:

                st.warning(
                    f"{error['file']}: {error['error']}"
                )

  

    
    with report_tab:

        st.subheader("Download Analysis Report")

        include_source = st.checkbox(
            "Include original source code",
            value=False
        )

        complexity = st.session_state.get(
            "complexity_results"
        )

        tests = st.session_state.get("generated_tests")

        repository = st.session_state.get(
            "repository_results"
        )

        has_results = any([
            complexity is not None,
            tests is not None,
            repository is not None
        ])

        if not has_results:

            st.info(
                "Perform at least one analysis "
                "to generate a PDF report."
            )

        else:

            st.write("Available report sections:")

            st.write(
                "Complexity:",
                "Available" if complexity is not None
                else "Not analyzed"
            )

            st.write(
                "Test Cases:",
                "Available" if tests
                else "Not generated"
            )

            st.write(
                "GitHub:",
                repository["repository"] if repository
                else "Not analyzed"
            )

            try:

                pdf_data = generate_pdf_report(
                    code=code if include_source else "",
                    complexity_results=complexity,
                    test_cases=tests,
                    repository_results=repository
                )

                st.download_button(
                    label="Download PDF Report",
                    data=pdf_data,
                    file_name="AI_Code_Review_Report.pdf",
                    mime="application/pdf",
                    key="download_pdf"
                )

            except Exception as error:

                st.error(
                    f"PDF generation failed: {error}"
                )


        