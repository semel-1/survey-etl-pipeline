import pandas as pd
from src.cleaning_pipeline import clean_responses, normalize_features


def test_clean_responses_filters_duplicates_ghosts_and_non_consent():
    df = pd.DataFrame(
        [
            ["scale", "0-1", "t", "t", "1-5", "xy", "h", "w", "consent"],
            ["p1", 0.8, "Schedule", "Schedule", 4, "Me7 · 8", "grades", "space", "Yes"],
            ["P1", 0.8, "Schedule", "Schedule", 4, "Me7 · 8", "grades", "space", "Yes"],
            ["p2", 0.9, None, None, None, None, None, None, "Yes"],
            ["p3", 0.7, "Career", "Schedule", 5, "Me8 · 6", "credits", "exam", "No, ask me first"],
            ["footer", "", "", "", "", "", "", "", ""],
        ],
        columns=["id", "eng", "c_reason", "o_reason", "moodle", "xy", "hope", "worry", "consent"],
    )

    cleaned, stats = clean_responses(df)
    assert len(cleaned) == 1
    assert stats["ghosts_removed"] == 1
    assert stats["non_consent_removed"] == 1


def test_normalize_features_parses_percentages_and_xy():
    df = pd.DataFrame(
        [["p1", "88%", "Schedule", "Schedule", 6, "Me7 · 9", "grades", "space", "Yes"]],
        columns=["id", "eng", "c_reason", "o_reason", "moodle", "xy", "hope", "worry", "consent"],
    )

    normalized, invalid_count = normalize_features(df, {"grades": "CREDITS_GRADES"}, {"space": "ATTENDANCE_SPACE"})
    assert normalized["eng"].iloc[0] == 0.88
    assert invalid_count == 1
    assert pd.isna(normalized["moodle"].iloc[0])
    assert normalized["x_code"].iloc[0] == 7
    assert normalized["y_learn"].iloc[0] == 9