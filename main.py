from extract import extract
from transform import transform
from load import load

if __name__ == "__main__":
    df = extract("data/Kandidat_Buyer_Eropa.xlsx")
    df = transform(df)
    load(df)
    print("ETL Selesai")

