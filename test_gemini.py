
from llm.reviewer import review_code


sample_code = """
def calculate(a, b):
    result = a + c
    return result
"""


try:

    print("\nConnecting to Gemini AI...")

    result = review_code(sample_code)

    print("\n===== GEMINI AI CODE REVIEW =====\n")

    print(result)

except Exception as error:

    print("\nGemini Error:")
    print(error)
