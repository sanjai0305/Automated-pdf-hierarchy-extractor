import re
import numpy as np
from sklearn.linear_model import LogisticRegression

class HeadingClassifier:
    def __init__(self):
        self.model = LogisticRegression()
        self.trained = False

    def extract_features(self, block):
        """
        Convert block metadata into numeric ML features.
        """
        text = block["text"]
        font_size = block["font_size"]

        return np.array([
            font_size,
            len(text),
            len(text.split()),
            text.isupper(),
            bool(re.match(r"^\d+(\.\d+)*", text)),
        ], dtype=float)

    def prepare_training_data(self, blocks, labels):
        """
        blocks: list of block dictionaries
        labels: list of 0/1 values where 1 = heading
        """
        X = np.array([self.extract_features(b) for b in blocks])
        y = np.array(labels)
        return X, y

    def train(self, blocks, labels):
        X, y = self.prepare_training_data(blocks, labels)
        self.model.fit(X, y)
        self.trained = True
        print("[ML] Heading classifier trained.")

    def predict(self, block):
        if not self.trained:
            raise RuntimeError("Heading classifier not trained!")

        X = self.extract_features(block).reshape(1, -1)
        return int(self.model.predict(X)[0])
