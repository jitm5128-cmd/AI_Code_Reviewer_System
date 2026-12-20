import streamlit as st
from streamlit_ace import st_ace
from llm.reviewer import review_code
from ml.bug_prediction import predict_bug
from database.db import init_db
from analyzer.features import extract_features
from analyzer.static_analyzer import run_static_analysis
from advanced_features import render_advanced_features

st.set_page_config(
    page_title="AI Code Reviewer",
    page_icon="🤖",
    layout="wide"
)
init_db()

st.title("🤖 AI Code Reviewer")

st.write(
    """
    An AI-powered code review system that combines
    static analysis, machine learning and large
    language models to identify potential problems
    and suggest improvements.
    """
)

st.divider()

st.subheader("Project Overview")

st.write(
    """
    The system will analyze source code and provide:

    • Static code analysis
    • Bug-risk prediction
    • AI-based code review
    • Bug explanation
    • Suggested code fixes
    • Review history
    """
)


st.subheader("💻 Source Code")

code = st_ace(
    language="python",
    theme="monokai",
    height=350,
    font_size=15,
    tab_size=4,
    show_gutter=True,
    wrap=True,
    auto_update=True,
    placeholder="""def add(a, b):
    return a + b
""",
    key="code_editor"
)

st.subheader("Machine Learning Bug Prediction")

if st.button("Predict Bugs Using ML"):

    if not code or not code.strip():
        st.warning("Please enter Python code first.")

    else:
        try:
            with st.spinner("ML model analyzing your code..."):

                result = predict_bug(code)

            st.write("### Prediction Result")

            if result["prediction"] == 1:
                st.warning("Potentially Buggy Code")
            else:
                st.success("Not Predicted as Buggy")

            st.metric(
                "Estimated Bug Probability",
                f'{result["confidence"]}%'
            )

            st.write("### Extracted Code Features")

            st.json(result["features"])

        except Exception as error:
            st.error(f"ML Prediction Error: {error}")


if code and code.strip():

    features = extract_features(code)

    if features["syntax_error"]:

        st.error(
            "❌ Invalid Python syntax."
        )

    else:

        st.subheader(
            "📊 Code Analysis"
        )


        col1, col2, col3, col4 = st.columns(4)

        with col1:

            st.metric(
                "Lines",
                features["lines"]
            )

        with col2:

            st.metric(
                "Functions",
                features["functions"]
            )

        with col3:

            st.metric(
                "Classes",
                features["classes"]
            )

        with col4:

            st.metric(
                "Loops",
                features["loops"]
            )

      

        col5, col6, col7, col8 = st.columns(4)

        with col5:

            st.metric(
                "Conditions",
                features["conditions"]
            )

        with col6:

            st.metric(
                "Imports",
                features["imports"]
            )

        with col7:

            st.metric(
                "Variables",
                features["variables"]
            )

        with col8:

            st.metric(
                "Function Calls",
                features["function_calls"]
            )


if st.button(
    "🔍 Review Code",
    type="primary"
):

    if not code or not code.strip():

        st.warning(
            "⚠️ Please enter some Python code first."
        )

    else:

        with st.spinner(
            "🔎 Analyzing your code..."
        ):

            static_results = run_static_analysis(
                code
            )

        st.success(
            "✅ Static analysis completed."
        )

       

        st.subheader(
            "🔎 Static Analysis Results"
        )

        if not static_results:

            st.success(
                "🎉 No Pylint issues were detected."
            )

        else:

            st.warning(
                f"⚠️ {len(static_results)} "
                "issue(s) detected."
            )


            for issue in static_results:

                issue_type = issue.get(
                    "type",
                    "Info"
                )

                message = issue.get(
                    "message",
                    "Unknown issue"
                )

                line = issue.get(
                    "line",
                    "Unknown"
                )

                code_name = issue.get(
                    "code",
                    ""
                )

               

                if issue_type in [
                    "Error",
                    "Fatal"
                ]:

                    st.error(
                        f"❌ **{issue_type}** | "
                        f"{code_name}\n\n"
                        f"{message}\n\n"
                        f"Line: {line}"
                    )

            

                elif issue_type == "Warning":

                    st.warning(
                        f"⚠️ **Warning** | "
                        f"{code_name}\n\n"
                        f"{message}\n\n"
                        f"Line: {line}"
                    )

              

                else:

                    st.info(
                        f"ℹ️ **{issue_type}** | "
                        f"{code_name}\n\n"
                        f"{message}\n\n"
                        f"Line: {line}"
                    )
                    
                    

# ==========================================
# DAY 6 - GEMINI AI CODE REVIEW
# ==========================================

st.divider()

st.subheader("🤖 Gemini AI Code Review")

if st.button("✨ Get AI Code Review"):

    if not code or not code.strip():

        st.warning("Please enter Python code first.")

    else:

        features = extract_features(code)

        if features["syntax_error"]:

            st.error("Please correct Python syntax errors first.")

        else:

            try:

                with st.spinner(
                    "Gemini AI is reviewing your code..."
                ):

                    ai_result = review_code(code)

                st.success("✅ AI Code Review Completed!")

                st.markdown(ai_result)

            except Exception as error:

                st.error(
                    f"Gemini Review Error: {error}"
                )

render_advanced_features(code)

