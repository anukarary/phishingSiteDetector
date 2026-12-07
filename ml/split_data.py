#Энэ файлд dataset-ээ хуваарьлана. 
# Training set 70%, validation set 15%, test set 15% гэсэн байдлаар хуваарьласан.
# domain-based хуваалт ашиглана. 
from pathlib import Path
import pandas as pd
import tldextract
from urllib.parse import urlsplit
from sklearn.model_selection import GroupShuffleSplit

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "dataset"

INPUT_PATH = DATA_DIR / "selected_data.csv"

# 1. Load dataset
df = pd.read_csv(INPUT_PATH)

print("Total samples:", len(df))

# 2. Domain extractor
extractor = tldextract.TLDExtract(
    suffix_list_urls=(),
    include_psl_private_domains=True
)

def get_domain(url):
    try:
        url = str(url).strip()

        if "://" not in url:
            url = "https://" + url

        hostname = urlsplit(url).hostname

        if not hostname:
            return None

        result = extractor(hostname)

        if result.suffix:
            return f"{result.domain}.{result.suffix}".lower()

        return hostname.lower()

    except (ValueError, UnicodeError):
        return None

# 3. Create domain groups
df["domain_group"] = df["URL"].apply(get_domain)

df = df.dropna(subset=["domain_group"])
df = df.reset_index(drop=True)

print("Valid samples:", len(df))
print("Unique domains:", df["domain_group"].nunique())

# 4. Training 70%, remaining 30%
splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.30,
    random_state=42
)

train_idx, remaining_idx = next(
    splitter.split(
        df,
        groups=df["domain_group"]
    )
)

train_df = df.iloc[train_idx].copy()
remaining_df = df.iloc[remaining_idx].copy()

# 5. Validation 15%, Test 15%
splitter2 = GroupShuffleSplit(
    n_splits=1,
    test_size=0.50,
    random_state=42
)

val_idx, test_idx = next(
    splitter2.split(
        remaining_df,
        groups=remaining_df["domain_group"]
    )
)

val_df = remaining_df.iloc[val_idx].copy()
test_df = remaining_df.iloc[test_idx].copy()

# 6. Check domain leakage
train_domains = set(train_df["domain_group"])
val_domains = set(val_df["domain_group"])
test_domains = set(test_df["domain_group"])

assert not train_domains.intersection(val_domains)
assert not train_domains.intersection(test_domains)
assert not val_domains.intersection(test_domains)

print("\nDomain overlap: 0")

# 7. Save datasets
datasets = {
    "train": train_df,
    "validation": val_df,
    "test": test_df
}

for name, data in datasets.items():

    if data["label"].nunique() != 2:
        raise ValueError(
            f"{name} does not contain both classes"
        )

    output_path = DATA_DIR / f"{name}.csv"

    data.to_csv(output_path, index=False)

    print(f"\n{name.upper()} SET")
    print("Samples:", len(data))
    print("Percentage:", round(len(data) / len(df) * 100, 2))
    print("Unique domains:", data["domain_group"].nunique())

    print("Label distribution:")
    print(data["label"].value_counts())

    print("Class percentages:")
    print(data["label"].value_counts(normalize=True) * 100)

print("\nDataset split completed successfully!")