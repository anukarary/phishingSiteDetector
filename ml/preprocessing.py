# Энэ файлд өгөгдлөө цэвэрлэх, бэлтгэх кодуудыг бичнэ.

import pandas as pd
from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "dataset" / "phishing.csv"
OUTPUT_PATH = BASE_DIR / "dataset" / "cleaned_data.csv"

def preprocess_data():
    # 1. Dataset унших
    df = pd.read_csv(DATA_PATH)
    print("Original shape:", df.shape)

    # 2. Шаардлагатай багануудыг сонгох
    df = df[["URL", "label"]].copy()

    # 3. Хоосон өгөгдөл устгах
    df = df.dropna()

    # 4. URL-ийн илүү зайг арилгах
    df["URL"] = df["URL"].astype(str).str.strip()
    df = df[df["URL"] != ""]

    # 5. Label шалгах
    df["label"] = pd.to_numeric(
        df["label"], errors="coerce"
    )
    df = df[df["label"].isin([0, 1])]

    # 6. Зөрчилтэй label бүхий URL устгах
    conflicts = df.groupby("URL")["label"].nunique()
    conflicts = conflicts[conflicts > 1].index
    df = df[~df["URL"].isin(conflicts)]

    # 7. Давхардсан URL устгах
    df = df.drop_duplicates(subset=["URL"])

    # 8. Label хөрвүүлэх
    # 0 = Legitimate
    # 1 = Phishing
    df["label"] = 1 - df["label"].astype(int)

    # 9. Index шинэчлэх
    df = df.reset_index(drop=True)

    # 10. Үр дүн хадгалах
    df.to_csv(OUTPUT_PATH, index=False)

    print("\nPreprocessing completed!")
    print("Cleaned shape:", df.shape)
    print("\nClass distribution:")
    print(df["label"].value_counts())
    print("\nMissing values:")
    print(df.isnull().sum())
    print("\nFirst 5 rows:")
    print(df.head())
    print("\nSaved to:", OUTPUT_PATH)
    return df

if __name__ == "__main__":
    preprocess_data()