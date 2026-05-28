from langchain_community.document_loaders import PyPDFLoader
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from collections import Counter
import pandas as pd
import json
import joblib


df = pd.read_csv("financial_pages_dataset.csv")

dataset = []
with open("financial_pages_dataset.jsonl", "r") as f:
    for line in f:
        dataset.append(json.loads(line))

texts = [d["text"] for d in dataset]
labels = [d["label"] for d in dataset]



X_train, X_test, y_train, y_test = train_test_split(texts, labels, test_size=0.2, random_state=42, stratify=labels)


pipeline = Pipeline([
    ("tfidf", TfidfVectorizer(
        max_features=5000,
        ngram_range=(1,2),
        stop_words="english"
    )),
    ("clf", LogisticRegression(
        max_iter=1000,
        class_weight="balanced" 
    ))
])

pipeline.fit(X_train, y_train)


y_pred = pipeline.predict(X_test)

print(classification_report(y_test, y_pred))


sample = texts[0]
print(pipeline.predict([sample]))


print(Counter(labels))


joblib.dump(pipeline, "financial_page_classifier.joblib")
