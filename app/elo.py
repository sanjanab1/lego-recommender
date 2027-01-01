from collections import defaultdict

import pandas as pd

START_RATING = 1500
K = 32  # max points a single vote can move


def elo_ratings(votes: pd.DataFrame) -> pd.DataFrame:
    ratings = defaultdict(lambda: START_RATING)
    games = defaultdict(int)

    for winner, loser in zip(votes["winner"], votes["loser"]):
        expected = 1 / (1 + 10 ** ((ratings[loser] - ratings[winner]) / 400))
        change = K * (1 - expected)
        ratings[winner] += change
        ratings[loser] -= change
        games[winner] += 1
        games[loser] += 1

    return pd.DataFrame({"rating": ratings, "games": games})