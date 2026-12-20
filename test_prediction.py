
from ml.bug_prediction import predict_bug


sample_code = """
def calculate(a, b):
    result = a + c
    return result
"""

try:
    result = predict_bug(sample_code)

    print("\n===== AI CODE REVIEWER: ML RESULT =====")

    print("Prediction:", result["result"])

    print(
        "Bug probability:",
        result["confidence"],
        "%"
    )

    print("\nExtracted Features:")

    for key, value in result["features"].items():
        print(key, ":", value)

except Exception as error:
    print("Prediction Error:", error)
