
import pandas as pd

from ml.bug_model import load_model
from analyzer.features import extract_features


FEATURE_COLUMNS = [
    "lines",
    "functions",
    "classes",
    "loops",
    "conditions",
    "imports",
    "variables",
    "function_calls",
    "syntax_error"
]


def predict_bug(code):

    features = extract_features(code)

 
    input_data = {}

    for column in FEATURE_COLUMNS:
        value = features.get(column, 0)


        if isinstance(value, bool):
            value = int(value)

        input_data[column] = value


    input_df = pd.DataFrame(
        [input_data],
        columns=FEATURE_COLUMNS
    )

 
    model = load_model()

    prediction = int(model.predict(input_df)[0])

  
    probabilities = model.predict_proba(input_df)[0]

    classes = list(model.classes_)
    bug_probability = float(
        probabilities[classes.index(1)]
    ) if 1 in classes else 0.0

    if prediction == 1:
        result = "Potentially Buggy"
    else:
        result = "Not Predicted as Buggy"

    return {
        "prediction": prediction,
        "result": result,
        "confidence": round(bug_probability * 100, 2),
        "features": input_data
    }
