import os
import re
from pathlib import Path
import numpy as np
import pandas as pd


def load_workbook(file_path: str):
    readme_df = pd.read_excel(file_path, sheet_name="README", header=None)
    dataset_id = readme_df.loc[readme_df[0] == "dataset_id", 1].values[0]
    responses_df = pd.read_excel(file_path, sheet_name="responses")
    cb_hope = pd.read_excel(file_path, sheet_name="codebook_hope")
    cb_worry = pd.read_excel(file_path, sheet_name="codebook_worry")
    return dataset_id, responses_df, cb_hope, cb_worry


def clean_responses(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    raw_count = len(df)
    df = df.iloc[1:-1].copy()

    id_col = df.columns[0]
    df = df[~df[id_col].astype(str).str.contains("participant", case=False, na=False)]
    df[id_col] = df[id_col].astype(str).str.strip().str.lower()
    df = df.drop_duplicates(subset=id_col, keep="first")

    content_cols = df.columns[2:8]
    ghost_mask = df[content_cols].isnull().all(axis=1) | (df[content_cols] == "").all(axis=1)
    ghost_count = int(ghost_mask.sum())
    df = df[~ghost_mask].copy()

    consent_col = df.columns[-1]
    refused_mask = df[consent_col].astype(str).str.strip().str.lower() == "no, ask me first"
    unanswered_mask = df[consent_col].isnull() | (df[consent_col].astype(str).str.strip() == "")
    non_consent_count = int((refused_mask | unanswered_mask).sum())
    df = df[~(refused_mask | unanswered_mask)].copy()

    stats = {
        "raw_rows": raw_count,
        "ghosts_removed": ghost_count,
        "non_consent_removed": non_consent_count,
        "final_clean_rows": len(df),
    }
    return df, stats


def build_codebook_dict(cb_df: pd.DataFrame) -> dict:
    return dict(
        zip(
            cb_df.iloc[:, 0].astype(str).str.strip().str.lower(),
            cb_df.iloc[:, 1].astype(str).str.strip(),
        )
    )


def parse_categories(cell_value, codebook_dict: dict) -> set:
    if pd.isna(cell_value):
        return set()
    categories = set()
    for token in str(cell_value).split(","):
        clean_token = re.sub(r"\s+", " ", token.strip().lower())
        if clean_token in codebook_dict:
            categories.add(codebook_dict[clean_token])
    return categories


def normalize_features(df: pd.DataFrame, hope_dict: dict, worry_dict: dict) -> tuple[pd.DataFrame, int]:
    df = df.copy()

    # Engagement: handle both '88%' strings and 0-100 numbers per row
    eng_col = df.columns[1]
    eng_clean = df[eng_col].astype(str).str.replace("%", "", regex=False).str.strip()
    eng_num = pd.to_numeric(eng_clean, errors="coerce")
    df[eng_col] = np.where(eng_num > 1, eng_num / 100.0, eng_num)

    # Moodle comfort: keep valid 1-5 scores and nullify out-of-range values
    moodle_col = df.columns[4]
    present_mask = df[moodle_col].notnull() & (df[moodle_col].astype(str).str.strip() != "")
    valid_answers = {"1", "2", "3", "4", "5", "1.0", "2.0", "3.0", "4.0", "5.0"}
    invalid_mask = present_mask & ~df[moodle_col].astype(str).str.strip().isin(valid_answers)
    invalid_count = int(invalid_mask.sum())
    df.loc[invalid_mask, moodle_col] = np.nan
    df[moodle_col] = pd.to_numeric(df[moodle_col], errors="coerce")

    # Split combined 'Me<x> · <y>' column
    combined_col = df.columns[5]
    extracted = df[combined_col].astype(str).str.extract(r"(\d+)[^\d]+(\d+)")
    df["x_code"] = pd.to_numeric(extracted[0], errors="coerce")
    df["y_learn"] = pd.to_numeric(extracted[1], errors="coerce")

    # Map hope and worry tokens
    hope_col = [c for c in df.columns if "hope" in c.lower()][0]
    worry_col = [c for c in df.columns if "worr" in c.lower()][0]
    df["hope_cats"] = df[hope_col].apply(lambda v: parse_categories(v, hope_dict))
    df["worry_cats"] = df[worry_col].apply(lambda v: parse_categories(v, worry_dict))

    return df, invalid_count


def run_pipeline(data_path: str, output_path: str):
    dataset_id, raw_df, cb_hope, cb_worry = load_workbook(data_path)
    clean_df, clean_stats = clean_responses(raw_df)
    hope_dict = build_codebook_dict(cb_hope)
    worry_dict = build_codebook_dict(cb_worry)
    final_df, invalid_moodle = normalize_features(clean_df, hope_dict, worry_dict)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    export_df = final_df.drop(columns=["hope_cats", "worry_cats"], errors="ignore")
    export_df.to_csv(output_path, index=False)

    print(f"Dataset ID: {dataset_id}")
    print(f"Clean records: {clean_stats['final_clean_rows']} (removed {clean_stats['ghosts_removed']} ghosts, {clean_stats['non_consent_removed']} non-consenters)")
    print(f"Invalid moodle-comfort values nullified: {invalid_moodle}")
    print(f"Mean engagement: {final_df[final_df.columns[1]].mean():.4f}")
    print(f"Mean moodle-comfort: {final_df[final_df.columns[4]].mean():.4f}")
    print(f"Saved cleaned dataset to: {output_path}")


if __name__ == "__main__":
    input_file = os.getenv("DATA_PATH", "data/sample_data.xlsx")
    output_file = os.getenv("OUTPUT_PATH", "output/cleaned_responses.csv")
    run_pipeline(input_file, output_file)