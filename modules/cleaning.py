import pandas as pd
import numpy as np
from sklearn.impute import KNNImputer

# --- Missing Value Handling ---
def handle_missing(df, method="Mean"):
    df_copy = df.copy()
    numeric_cols = df_copy.select_dtypes(include=['number']).columns
    if method == "Mean":
        df_copy[numeric_cols] = df_copy[numeric_cols].fillna(df_copy[numeric_cols].mean())
    elif method == "Median":
        df_copy[numeric_cols] = df_copy[numeric_cols].fillna(df_copy[numeric_cols].median())
    elif method == "KNN":
        imputer = KNNImputer(n_neighbors=3)
        df_copy[numeric_cols] = imputer.fit_transform(df_copy[numeric_cols])
    return df_copy

# --- Outlier Detection ---
def detect_outliers(df, column, method="IQR"):
    df_copy = df.copy()
    if method == "IQR":
        Q1 = df_copy[column].quantile(0.25)
        Q3 = df_copy[column].quantile(0.75)
        IQR = Q3 - Q1
        outliers = df_copy[(df_copy[column] < Q1 - 1.5*IQR) | (df_copy[column] > Q3 + 1.5*IQR)]
    elif method == "Z-score":
        mean = df_copy[column].mean()
        std = df_copy[column].std()
        outliers = df_copy[(df_copy[column] < mean - 3*std) | (df_copy[column] > mean + 3*std)]
    elif method == "Winsorization":
        lower = df_copy[column].quantile(0.05)
        upper = df_copy[column].quantile(0.95)
        df_copy[column] = np.where(df_copy[column] < lower, lower, df_copy[column])
        df_copy[column] = np.where(df_copy[column] > upper, upper, df_copy[column])
        outliers = df_copy[(df_copy[column] == lower) | (df_copy[column] == upper)]
    return outliers

# --- Rule-based Validation ---
def validate_rules(df):
    issues = {}
    numeric_cols = df.select_dtypes(include=['number']).columns
    for col in numeric_cols:
        if (df[col] < 0).any():
            issues[col] = "Negative values detected"
    if 'gender' in df.columns:
        invalid_gender = df[~df['gender'].isin(['Male','Female','Other'])]
        if not invalid_gender.empty:
            issues['gender'] = f"Invalid entries: {invalid_gender.shape[0]}"
    return issues
