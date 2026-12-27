def add_root_themes(themes: pd.DataFrame) -> pd.DataFrame:
    """Walk each theme's parent chain up to its top-level theme."""
    parent = dict(zip(themes["id"], themes["parent_id"]))
    name = dict(zip(themes["id"], themes["name"]))

    def root_of(theme_id: int) -> int:
        while pd.notna(parent.get(theme_id)):
            theme_id = int(parent[theme_id])
        return theme_id

    themes = themes.copy()
    themes["root_id"] = themes["id"].map(root_of)
    themes["root_theme"] = themes["root_id"].map(name)
    return themes


def clean_sets(sets: pd.DataFrame, themes: pd.DataFrame) -> pd.DataFrame:
    df = sets.merge(
        themes[["id", "name", "root_theme"]].rename(
            columns={"id": "theme_id", "name": "theme_name"}),
        on="theme_id",
    )
    steps = [
        ("excluded themes", lambda d: d[~d["root_theme"].isin(EXCLUDED_ROOT_THEMES)]),
        (f"< {MIN_PARTS} parts", lambda d: d[d["num_parts"] >= MIN_PARTS]),
        ("no image", lambda d: d[d["img_url"].notna()]),
        ("duplicate versions", dedupe_versions),
    ]
    print(f"{len(df):,} sets to start")
    for label, step in steps:
        before = len(df)
        df = step(df)
        print(f"  -{before - len(df):>6,}  {label}")
    print(f"{len(df):,} sets kept")
    return df


def dedupe_versions(df: pd.DataFrame) -> pd.DataFrame:
    """Keep the lowest version (-1, -2, ...) of each base set number."""
    parts = df["set_num"].str.rsplit("-", n=1, expand=True)
    df = df.assign(base=parts[0], version=pd.to_numeric(parts[1], errors="coerce"))
    df = df.sort_values("version").drop_duplicates("base", keep="first")
    return df.drop(columns=["base", "version"])