"""Quick look at the raw data."""
import pandas as pd

sets = pd.read_csv("data/raw/sets.csv")
themes = pd.read_csv("data/raw/themes.csv")

print(f"{len(sets):,} sets, {len(themes):,} themes\n")
print(sets.head(), "\n")
print("Piece counts:\n", sets["num_parts"].describe(), "\n")
print("Sets with 0 parts:", (sets["num_parts"] == 0).sum())

top = (sets.merge(themes, left_on="theme_id", right_on="id", suffixes=("", "_theme"))
           ["name_theme"].value_counts().head(15))
print("\nTop themes:\n", top)