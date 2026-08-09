#%%
# INIT
import os
import json
import pandas as pd
import yfinance as yf

# Define your active Euronext watchlists (Paris and Milan)
WATCHLIST = []
OUTPUT_FILE = ""

r2_access_key = os.environ['R2_ACCESS_KEY']
r2_secret_key = os.environ['R2_SECRET_KEY']
r2_endpoint = os.environ['R2_ENDPOINT']
r2_bucket_name = os.environ['R2_BUCKET']

#%%
# OPENING THE R2 SESSION
s3 = boto3.client(
  service_name='s3',
  endpoint_url=endpoint,
  aws_access_key_id=access_key,
  aws_secret_access_key=secret_key,
  region_name="auto"
)

#%%
# BIT TOO COMPLEX CODE, NOT SURE OF THE VALUE OF HAVING SUCH A LONG ROUTINE
def initialize_one_year_history(tickers, output_path):
  print(f"Requesting 1 year of daily history for {len(tickers)} tickers...")
  
  # Configure session headers to mirror a clean web browser
  # session = yf.utils.get_default_session()
  # session.headers.update({'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
  
  try:
    # yf.download fetches multiple tickers simultaneously in a single network request
    raw_df = yf.download(
      tickers=tickers, 
      period="1y",      # 1 Year timeline
      interval="1d",    # Daily EOD candles
      group_by="ticker"# ,# Structure data by symbol
      #session=session
    )
    
    if raw_df.empty:
      print("Failed to download data.")
      return

    parsed_records = []
    
    # Flatten Yahoo's multi-index DataFrame format into flat rows
    # for ticker in tickers:
    #   if ticker in raw_df.columns.levels[0]:
    #     ticker_data = raw_df[ticker].dropna(subset=['Close'])
        
    #     for timestamp, row in ticker_data.iterrows():
    #       high = float(row['High'])
    #       low = float(row['Low'])
    #       close = float(row['Close'])
    #       
    #       # Compute day range deviation
    #       dev_pct = ((high - low) / low * 100) if low > 0 else 0.0
          
    #       parsed_records.append({
    #           "Ticker": ticker,
    #           "Date": timestamp.strftime('%Y-%m-%d'),
    #           "Close": round(close, 4),
    #           "High": round(high, 4),
    #           "Low": round(low, 4),
    #           "Volume": int(row['Volume']),
    #           "Deviation_Pct": round(dev_pct, 2)
    #       })

    #### --------------------------------------------------
    #### ALTERNATIVE (PROBABLY SIMPLER)
    #### STUCK WITH PANDAS SINCE THE YFINANCE CALL RETURNS
    #### PANDAS DATAFRAME
    #### --------------------------------------------------
    parsed_records = pd.DataFrame()
    for ticker in raw_df.columns.levels[0]:
      chunk = raw_df[ticker].copy()
      chunk['Ticker'] = ticker

      parsed_records = pd.concat([parsed_records, chunk])
  
    # Save to database
    history_df = pd.DataFrame(parsed_records)
    history_df.to_csv(output_path, index=False)
    print(f"Successfully generated database! Saved {len(history_df)} historic rows to {output_path}.")
      
  except Exception as e:
      print(f"Error compiling historical baseline: {e}")

# Run once to establish your base data timeline
if not os.path.exists(OUTPUT_FILE):
  initialize_one_year_history(WATCHLIST, OUTPUT_FILE)
else:
  print(f"Database '{OUTPUT_FILE}' already exists. Use your harvest script to update it.")


# %%
