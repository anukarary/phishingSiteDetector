
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "dataset" / "phishing.csv"
df = pd.read_csv(DATA_PATH) #dataset-ээ унших
print("Dataset shape:", df.shape) #мөр, баганын тоог шалгах

print("\nAll columns:")
for i, column in enumerate(df.columns, start=1):
    print(f"{i}. {column}")

print("\nLabel distribution:")
print(df["label"].value_counts()) #phishing, legitimate тоог шалгах

print("\nMissing values:")
print(df.isnull().sum().sum()) #Дутуу өгөгдлийг шалгах

print("\nDuplicate rows:")
print(df.duplicated().sum()) #Давхардсан өгөгдлийг шалгах

print("\nData types:") 
print(df.dtypes) #өгөгдлийн төрөл шалгах