import re
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Student Feedback Analysis", layout="centered")


def clean_text(text):
    # same cleaning as in the notebook (the saved vectorizer needs this function)
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r"[^a-z0-9' ]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


@st.cache_resource
def load_bundle():
    return joblib.load(Path("models") / "best_classic_model.joblib")


def find_topics(text, topic_words):
    padded = " " + clean_text(text) + " "
    return [t for t, keys in topic_words.items() if any(" " + k + " " in padded for k in keys)]


def predict_comment(text, bundle):
    if not isinstance(text, str) or not clean_text(text):
        return None, [], "Type a comment first. It is empty or has no words."
    X = bundle["vectorizer"].transform([text])
    if X.nnz == 0:
        return None, [], "None of these words were seen in training, so I can't tell."
    return bundle["model"].predict(X)[0], find_topics(text, bundle["topic_words"]), ""


# the vectorizer was saved with clean_text from the notebook, so make it findable
import __main__
__main__.clean_text = clean_text

bundle = load_bundle()

st.title("Student Feedback Analysis")
st.write(f"Type a student comment and the page predicts if it is positive, negative or neutral. "
         f"Model: **{bundle['model_name']}** on TF-IDF features.")

comment = st.text_area("Comment", placeholder="e.g. The lectures were clear but the homework was too long.")
if st.button("Analyse"):
    label, topics, note = predict_comment(comment, bundle)
    if label is None:
        st.warning(note)
    else:
        st.success(f"Predicted sentiment: **{label}**")
        st.write("Topics found: " + (", ".join(topics) if topics else "none of the listed topics"))
        st.caption("Neutral comments are rare in the training data, so the model often misses them.")

st.divider()
st.subheader("Basic stats for the 566 comments")
data_path = Path("data") / "comments.csv"
if data_path.exists():
    data = pd.read_csv(data_path)
    st.bar_chart(data["label"].value_counts())
    topic_path = Path("outputs") / "topic_sentiment.csv"
    if topic_path.exists():
        st.write("Comments per topic, split by sentiment:")
        st.dataframe(pd.read_csv(topic_path).set_index("topic"))
else:
    st.info("Run the notebook first so data/comments.csv exists.")
