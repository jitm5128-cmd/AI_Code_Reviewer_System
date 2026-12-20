
import joblib
from pathlib import Path

# Model file location
BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "bug_model.pkl"


def load_model():

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "Trained model not found. "
            "Run ml/train_model.py first."
        )

    model = joblib.load(MODEL_PATH)

    return model
