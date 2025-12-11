from extractor.ml_heading_classifier import HeadingClassifier
from extractor.pdf_reader import extract_lines
from extractor.block_builder import group_lines_into_blocks

pdf = "sample_training.pdf"

lines = extract_lines(pdf)
blocks = group_lines_into_blocks(lines)

# MANUALLY label some blocks (for demo, label first 10)
labels = [
    1, 0, 0, 1, 0, 0, 1, 0, 0, 0
]

clf = HeadingClassifier()
clf.train(blocks[:10], labels)

import joblib
joblib.dump(clf, "heading_model.pkl")

print("Model saved!")
