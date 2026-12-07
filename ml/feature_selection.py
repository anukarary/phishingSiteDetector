
from pathlib import Path
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parent

INPUT_PATH = BASE_DIR / "dataset" / "phishing.csv"
OUTPUT_PATH = BASE_DIR / "dataset" / "selected_data.csv"

URL_FEATURES = [
    "URLLength",
    "DomainLength",
    "IsDomainIP",
    "TLDLength",
    "NoOfSubDomain",
    "IsHTTPS",
    "NoOfLettersInURL",
    "LetterRatioInURL",
    "NoOfDegitsInURL",
    "DegitRatioInURL",
    "NoOfEqualsInURL",
    "NoOfQMarkInURL",
    "NoOfAmpersandInURL"
]

HTML_FEATURES = [
    "HasTitle",
    "HasFavicon",
    "HasDescription",
    "HasPasswordField",
    "HasHiddenFields",
    "HasSubmitButton",
    "HasExternalFormSubmit",
    "HasSocialNet",
    "HasCopyrightInfo",
    "NoOfiFrame",
    "NoOfImage",
    "NoOfJS",
    "NoOfCSS"
]

FEATURES = URL_FEATURES + HTML_FEATURES

# Dataset-ээ унших
df = pd.read_csv(INPUT_PATH)
print("Original shape:", df.shape)

# Хэрэгтэй баганууд буюу feature-ээ сонгох
required = ["URL"] + FEATURES + ["label"]
missing = [
    col for col in required
    if col not in df.columns
]
if missing:
    raise ValueError(f"Missing columns: {missing}")

# 3. Багануудаа сонгох
df = df[required].copy()

# 4. Feature-үүдээ тоон утгаруу хөрвүүлэх
for col in FEATURES + ["label"]:
    df[col] = pd.to_numeric(
        df[col], errors="coerce"
    )

# 5. Invalid утгуудыг хасах
df = df.replace([np.inf, -np.inf], np.nan)
df = df.dropna()

df["URL"] = df["URL"].astype(str).str.strip()
df = df[df["URL"] != ""]

# 6. Valid утгуудыг үлдээх
df = df[df["label"].isin([0, 1])]

# 7. 
conflicts = df.groupby("URL")["label"].nunique()
conflicts = conflicts[conflicts > 1].index

df = df[~df["URL"].isin(conflicts)]

# 8. Давхардлыг арилгах
df = df.drop_duplicates(subset=["URL"])

# 9. phishing утгыг 1, legitimate утгыг 0 болгох
# Original: 0 = phishing, 1 = legitimate
# New:      1 = phishing, 0 = legitimate

df["label"] = 1 - df["label"].astype(int)

df.to_csv(OUTPUT_PATH, index=False)

print("\nPreprocessing completed!")
print("Final shape:", df.shape)
print("Total features:", len(FEATURES))
print("URL features:", len(URL_FEATURES))
print("HTML features:", len(HTML_FEATURES))

print("\nLabel distribution:")
print(df["label"].value_counts())

print("\nMissing values:", df.isnull().sum().sum())
print("Saved to:", OUTPUT_PATH)
