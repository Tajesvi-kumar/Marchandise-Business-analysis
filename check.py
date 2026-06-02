from data_generator import get_data
df = get_data()
print("Data OK, rows:", len(df))
print("Columns:", list(df.columns))
