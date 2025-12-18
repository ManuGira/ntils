import pandas as pd

def load_csv_file(csv_file, sep=",") -> pd.DataFrame:
    try:
        # Read the CSV data into a Pandas DataFrame
        df = pd.read_csv(csv_file, sep=sep, engine="python")

        # Convert Timestamp to seconds for easier plotting
        df['Timestamp'] = pd.to_timedelta(df['Timestamp']).dt.total_seconds()
        df.rename(columns={"Timestamp": "Timestamp [s]"}, inplace=True)

        df.rename(columns={"IndenterLoad": f"IndenterLoad [N]"}, inplace=True)

        for micrometers in ["Depth", "X", "Y", "Z"]:
            if micrometers in df.columns:
                df[micrometers] = pd.to_numeric(df[micrometers])*1e6
                df.rename(columns={micrometers: f"{micrometers} [um]"}, inplace=True)

        return df
    except Exception as e:
        print(f"Error while processing the file: {e}")
        return None
    