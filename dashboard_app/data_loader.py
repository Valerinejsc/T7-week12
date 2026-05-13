import pandas as pd


def load_netflix_data(csv_path):
    df = pd.read_csv(csv_path)

    df = df.dropna(subset=["title"])

    df["release_year"] = pd.to_numeric(df["release_year"], errors="coerce")

    return df


def get_types(df):
    types = sorted(df["type"].dropna().unique())

    return ["Semua"] + types


def get_countries(df):
    countries = sorted(df["country"].dropna().unique())

    return ["Semua"] + countries


def filter_by_type(df, selected_type):
    if selected_type == "Semua":
        return df

    return df[df["type"] == selected_type]


def filter_by_country(df, selected_country):
    if selected_country == "Semua":
        return df

    return df[df["country"] == selected_country]


def search_by_title(df, keyword):
    if keyword == "":
        return df

    return df[df["title"].str.contains(keyword, case=False, na=False)]


def summarize_type(df):
    summary = df["type"].value_counts().reset_index()

    summary.columns = ["type", "count"]

    return summary


def summarize_country(df, limit=10):
    summary = df["country"].value_counts().head(limit).reset_index()

    summary.columns = ["country", "count"]

    return summary


def summarize_release_year(df):
    summary = df.groupby("release_year").size().reset_index(name="count")

    summary = summary.sort_values("release_year")

    return summary


def get_total_content(df):
    return len(df)


def get_total_movies(df):
    return len(df[df["type"] == "Movie"])


def get_total_tvshows(df):
    return len(df[df["type"] == "TV Show"])


def get_most_common_rating(df):
    if df["rating"].dropna().empty:
        return "-"

    return df["rating"].mode()[0]