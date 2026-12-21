import pandas as pd
from sklearn.tree import DecisionTreeClassifier


# Train the Decision Tree model
def train_model(df):

    if len(df) < 4:
        return None, None

    # Calculate rejection rate
    df = df.copy()

    df["rejection_rate"] = (
        df["rejected"] / df["total_produced"]
    )

    # Classify production risk
    df["risk"] = (
        df["rejection_rate"] >= 0.05
    ).astype(int)

    # Select input features
    X = pd.get_dummies(
        df[["machine", "total_produced"]],
        columns=["machine"]
    )

    y = df["risk"]

    # Check whether both risk categories exist
    if y.nunique() < 2:
        return None, None

    model = DecisionTreeClassifier(
        max_depth=3,
        random_state=42
    )

    model.fit(X, y)

    return model, X.columns


# Predict production risk
def predict_risk(model, columns, machine, total_produced):

    input_data = pd.DataFrame({
        "machine": [machine],
        "total_produced": [total_produced]
    })

    input_data = pd.get_dummies(
        input_data,
        columns=["machine"]
    )

    input_data = input_data.reindex(
        columns=columns,
        fill_value=0
    )

    prediction = model.predict(input_data)[0]

    if prediction == 1:
        return "High Risk"

    return "Low Risk"
