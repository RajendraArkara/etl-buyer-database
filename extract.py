# STEP 1 EXTRACT
import pandas as pd

def extract(path):
    df = pd.read_excel(path)
    return df

if __name__ == "__main__":
    df = extract("data/Kandidat_Buyer_Eropa.xlsx")
    print(df.head())
    print(df.columns)
    print(len(df), "baris")