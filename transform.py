# STEP 2 TRANSFORM
from extract import extract

def transform(df):
    # 1. Ganti nama kolom sesuai database
    df = df.rename(columns={
        "Nama perusahaan": "company_name",
        "Website": "company_website",
        "Kontak": "telephone",
        "Spesifikasi produk": "product_specifications",
        "Negara": "country_name",
        "Email": "email",
        "Tipe Buyer": "buyers_type",
        "MOQ": "moq",
        "Status Lead": "status_lead",
        "Source": "source",
        "Last contact": "last_contact",
    })

    # 2. Buang kolom yang nggak dipakai
    df = df.drop(columns=["Kecocokan", "Notes"])

    # 3. Buang spasi di semua kolom teks
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].str.strip()

    # 4. Email huruf kecil
    df["email"] = df["email"].str.lower()

    # 5. Samain nama negara
    df["country_name"] = df["country_name"].replace({
        "Belanda": "Netherlands",
        "Belgia": "Belgium",
        "Jerman": "Germany",
        "Prancis": "France",
        "Inggris": "UK",
        })

    # 6. Tambah https:// kalau belum ada
    belum_ada_http = (
        df["company_website"].notna()
        & ~df["company_website"].str.startswith("http", na=False)
    )
    df.loc[belum_ada_http, "company_website"] = "https://" + df.loc[belum_ada_http, "company_website"]

    # 7. Buang duplikat
    df = df.drop_duplicates(subset="company_name")

    # 8. Buang NaN
    df = df.dropna(subset=["country_name"])

    return df

if __name__ == "__main__":
    df = extract("data/Kandidat_Buyer_Eropa.xlsx")
    df = transform(df)
    print(df.head())
    print(df["country_name"].unique())
    # print(df[df["country_name"].isna()])