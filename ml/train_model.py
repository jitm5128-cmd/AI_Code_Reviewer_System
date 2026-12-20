
import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)


# Find the ml folder
BASE_DIR = Path(__file__).resolve().parent

# Dataset location
DATASET_PATH = BASE_DIR / "bug_dataset.csv"

# Trained model location
MODEL_PATH = BASE_DIR / "bug_model.pkl"


def train_model():

    print("\n===== AI CODE REVIEWER: ML TRAINING =====")

    # Step 1: Load dataset
    if not DATASET_PATH.exists():
        print("Dataset not found:", DATASET_PATH)
        return

    data = pd.read_csv(DATASET_PATH)

    print("\nDataset loaded successfully!")
    print("Total records:", len(data))

    # Step 2: Separate features and target
    X = data.drop("bug", axis=1)
    y = data["bug"]

    print("\nFeatures used:")
    print(list(X.columns))

    print("\nClass distribution:")
    print(y.value_counts())

    # Step 3: Split training and testing data
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        random_state=42,
        stratify=y
    )

    print("\nTraining records:", len(X_train))
    print("Testing records:", len(X_test))

    # Step 4: Create Random Forest model
    model = RandomForestClassifier(
        n_estimators=100,
        random_state=42,
        class_weight="balanced"
    )

    # Step 5: Train model
    model.fit(X_train, y_train)

    print("\nModel training completed!")

    # Step 6: Test model
    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    print("\n===== MODEL EVALUATION =====")
    print("Accuracy:", round(accuracy * 100, 2), "%")

    print("\nClassification Report:")
    print(
        classification_report(
            y_test,
            predictions,
            zero_division=0
        )
    )

    print("Confusion Matrix:")
    print(confusion_matrix(y_test, predictions))

    # Step 7: Save trained model
    joblib.dump(model, MODEL_PATH)

    print("\nModel saved successfully!")
    print("Location:", MODEL_PATH)

    print("\n===== DAY 4 COMPLETED =====")


if __name__ == "__main__":
    train_model()
