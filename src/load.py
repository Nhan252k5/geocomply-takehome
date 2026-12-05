"""Load CSV files and normalise column names."""
import pandas as pd
TZ_VN = "Asia/Ho_Chi_Minh"

def normalise_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Normalise column names to lowercase and replace spaces with underscores."""
    df = df.copy()
    df.columns = df.columns.str.lower().str.replace(' ', '_')
    return df

def load_transactions(path: str) -> pd.DataFrame:
    """Load transactions, parse GMT+7 timestamps, sort by customer and time."""
    df = normalise_columns(pd.read_csv(path, dtype=str))                    

    df["txn_id"] = df["txn_id"].astype(int)
    df["amount_vnd"] = pd.to_numeric(df["amount_vnd"], errors="coerce")
    df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")        
    df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")
    df["ip_address"] = df["ip_address"].str.strip()
    df["device_id"] = df["device_id"].str.strip()

    df["time_gmt7"] = pd.to_datetime(df["time_gmt7"]).dt.tz_localize(TZ_VN) 

    return df.sort_values(["customer", "time_gmt7"]).reset_index(drop=True)  

def load_customers(path: str) -> pd.DataFrame:
    """Load customers CSV file and normalise column names."""
    df= normalise_columns(pd.read_csv(path, dtype=str))
    return df
