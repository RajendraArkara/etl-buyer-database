# STEP 3 LOAD

import os
import psycopg2
import pandas as pd
from dotenv import load_dotenv
from extract import extract
from transform import transform

load_dotenv()

def get_or_create_country(cur, country_name):
    cur.execute(
        "INSERT INTO COUNTRY (country_name) VALUES(%s) ON CONFLICT (country_name) DO NOTHING",
        (country_name,),
    )
    cur.execute("SELECT country_id FROM country WHERE country_name = %s", (country_name,))
    return cur.fetchone()[0]

def load(df):
    df = df.astype(object).where(pd.notna(df), None) # NaN -> None (NULL)

    conn = psycopg2.connect(
        host = os.getenv("DB_HOST"), port = os.getenv("DB_PORT"),
        dbname = os.getenv("DB_NAME"), user = os.getenv("DB_USER"),
        password = os.getenv("DB_PASSWORD")
    )
    cur = conn.cursor()

    for _, row in df.iterrows():
        country_id = get_or_create_country(cur, row["country_name"])
        cur.execute(
            """
            INSERT INTO buyer (company_name, company_website, country_id, status_lead, source, buyers_type)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (company_name) DO NOTHING
            RETURNING buyer_id
            """,
            (row["company_name"], row["company_website"], country_id, row["status_lead"], row["source"], row["buyers_type"]), 
        )
        hasil = cur.fetchone()
        if hasil is None:
            continue
        buyer_id = hasil[0]

        if row["email"] is not None or row["telephone"] is not None:
            cur.execute(
                """
                INSERT INTO contact(telephone, email, last_contact, buyer_id)
                VALUES (%s, %s, %s, %s)
                """,
                (row["telephone"], row["email"], row["last_contact"], buyer_id)
            )

        if row["product_specifications"] is not None:
            cur.execute(
                """
                INSERT INTO detail_product(product_specifications, moq, buyer_id)
                VALUES (%s, %s, %s)
                """,
                (row["product_specifications"], row["moq"], buyer_id)
            )

    conn.commit()
    conn.close()

if __name__ == "__main__":
    df = transform(extract("data/Kandidat_Buyer_Eropa.xlsx"))
    load(df)
    print("Load selesai")