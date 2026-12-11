
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


class MLPAttack:

    def __init__(
        self,
        hidden_layer_sizes=(128, 64),
        max_iter=500,
        random_state=42,
    ):

        self.model = Pipeline([
            ("scaler", StandardScaler()),
            (
                "mlp",
                MLPClassifier(
                    hidden_layer_sizes=hidden_layer_sizes,
                    activation="relu",
                    solver="adam",
                    alpha=0.0001,
                    batch_size=256,
                    learning_rate_init=0.001,
                    max_iter=max_iter,
                    early_stopping=False,
                    random_state=random_state,
                    tol=0.0001,
                ),
            ),
        ])

    def train(self, X_train, y_train):
        self.model.fit(X_train, y_train)

    def predict(self, X):
        return self.model.predict(X)

    def predict_proba(self, X):
        return self.model.predict_proba(X)

    def get_iterations(self):
        return self.model.named_steps["mlp"].n_iter_
