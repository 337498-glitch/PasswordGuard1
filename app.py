
import streamlit as st
import pandas as pd

from pathlib import Path
from io import StringIO

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score


# -------------------------------
# Page Setup
# -------------------------------

st.set_page_config(
    page_title="HelpDesk AI",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 HelpDesk AI")

st.write(
    "Welcome to HelpDesk AI! Enter a support request "
    "and let artificial intelligence predict its category."
)

st.divider()


# -------------------------------
# Load and Validate Dataset
# -------------------------------

CSV_PATH = Path(__file__).parent / "tickets.csv"

EXPECTED_COUNTS = {
    "Technology": 30,
    "Billing": 30,
    "Account Access": 30
}


def validate_data(data):
    required_columns = ["request", "category"]

    if not all(column in data.columns for column in required_columns):
        raise ValueError(
            "Your CSV must contain the columns request and category."
        )

    data = data[required_columns].copy()

    if data.isnull().any().any():
        raise ValueError(
            "Your dataset contains missing values. Please check tickets.csv."
        )

    for column in required_columns:
        if data[column].dtype != object:
            raise ValueError(
                f"The {column} column must contain text."
            )

        data[column] = data[column].str.strip()

        if data[column].eq("").any():
            raise ValueError(
                f"The {column} column contains blank values."
            )

    if len(data) != 90:
        raise ValueError(
            "The dataset must contain exactly 90 support requests."
        )

    counts = data["category"].value_counts().to_dict()

    if counts != EXPECTED_COUNTS:
        raise ValueError(
            "Each category must contain exactly 30 requests: "
            "Technology, Billing, and Account Access."
        )

    if data["request"].duplicated().any():
        raise ValueError(
            "The dataset contains duplicate support requests."
        )

    return data


# -------------------------------
# Train and Evaluate AI Model
# -------------------------------

@st.cache_data
def train_model(csv_contents):

    data = pd.read_csv(StringIO(csv_contents))

    data = validate_data(data)

    X = data["request"]
    y = data["category"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        stratify=y,
        random_state=42
    )

    model = Pipeline([
        ("tfidf", TfidfVectorizer()),
        ("classifier", LogisticRegression(max_iter=1000))
    ])

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    counts = data["category"].value_counts().reindex(
        ["Technology", "Billing", "Account Access"]
    )

    return model, accuracy, len(X_test), counts


# -------------------------------
# Read Dataset and Handle Errors
# -------------------------------

if not CSV_PATH.exists():
    st.error(
        "Could not find tickets.csv. Please place it in the same "
        "folder as app.py."
    )
    st.stop()

try:
    csv_contents = CSV_PATH.read_text(encoding="utf-8")

    model, accuracy, test_examples, counts = train_model(
        csv_contents
    )

except Exception as error:
    st.error(
        f"Unable to load or train the AI model: {error}"
    )
    st.stop()


# -------------------------------
# Dataset Information
# -------------------------------

st.header("📊 Dataset Information")

col1, col2 = st.columns(2)

with col1:
    st.metric("Total Requests", int(counts.sum()))

with col2:
    st.metric("Test Examples", test_examples)

st.subheader("Requests Per Category")

st.dataframe(
    counts.rename("Number of Requests"),
    use_container_width=True
)

st.metric(
    "Test Accuracy",
    f"{accuracy:.1%}"
)

st.caption(
    "Accuracy measures performance on fictional test data. "
    "It does not represent confidence in an individual prediction."
)

st.divider()


# -------------------------------
# Request Classification
# -------------------------------

st.header("🔎 Classify a Support Request")

st.write(
    "Describe your computer problem, billing issue, "
    "or account access problem below."
)

request = st.text_area(
    "Enter your support request:",
    height=180,
    placeholder="Example: My computer keeps freezing..."
)

if st.button("🚀 Classify Request", use_container_width=True):

    if not request.strip():
        st.warning(
            "Please enter a support request before classifying."
        )

    else:
        prediction = model.predict([request.strip()])[0]

        st.success("Classification Complete!")

        st.subheader("Predicted Category")

        st.markdown(
            f"### 📌 {prediction}"
        )

        st.info(
            "This is an AI prediction and may not always be correct."
        )


# -------------------------------
# Example Requests
# -------------------------------

st.divider()

st.header("💡 Try These Example Requests")

st.write("Enter one of these examples into the request box:")

st.markdown("""
1. **Technology:** My computer keeps freezing.
2. **Billing:** I was charged twice this month.
3. **Account Access:** I forgot my password.
""")


# -------------------------------
# How It Works
# -------------------------------

st.divider()

st.header("⚙️ How It Works")

st.markdown("""
1. **Dataset:** The app reads 90 fictional support requests.
2. **Training:** The AI learns patterns from the training data.
3. **Testing:** The model is evaluated using separate test examples.
4. **Prediction:** The AI analyzes your request and predicts a category.
""")

st.divider()

st.warning(
    "Classroom prototype trained on fictional examples. "
    "Predictions may be incorrect. Unrelated requests may still receive a category."
)

st.caption("HelpDesk AI | Beginner Machine Learning Project")
