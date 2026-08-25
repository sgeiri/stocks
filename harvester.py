#%%
# INIT
import os
import io
import json
import boto3
import pandas as pd
import yfinance as yf

#%%
# OPENING THE R2 SESSION
r2 = boto3.client(
  service_name='s3',
  endpoint_url=os.environ['R2_ENDPOINT'],
  aws_access_key_id=os.environ['R2_ACCESS_KEY'],
  aws_secret_access_key=os.environ['R2_SECRET_KEY'],
  region_name="auto"
)

# THE BUCKET
r2_bucket = os.environ['R2_BUCKET']

# DOWNLOAD VARIABLE FILE
variables = json.load(r2.get_object(Bucket=r2_bucket, Key='variables.json')['Body'])

#%%
# DOWNLOAD THE STORAGE FILE
storage = pd.read_csv(r2.get_object(Bucket=r2_bucket, Key='storage.csv')['Body'])
storage['Date'] = pd.to_datetime(storage['Date'])
storage.set_index('Date', inplace=True)

#%%
# GET NEWEST DATA FOR THE TICKERS
yfRes = yf.download(
    tickers=variables['tickers'], 
    period="1y",      # 1 Year timeline
    interval="1d",    # Daily EOD candles
    group_by="ticker" # Structure data by symbol
  )

#%%
# PROCESS THE YF RESULT 
for ticker in yfRes.columns.levels[0]:
  chunk = yfRes[ticker].copy()
  chunk['Ticker'] = ticker

  storage = pd.concat([storage, chunk])

storage = storage.drop_duplicates()

# %%
# WRITE THE PARSED_DATA TO R2 BUCKET
buffer = io.BytesIO()
storage.to_csv(buffer, index=True)
buffer.seek(0)

# Upload directly from the buffer (streaming)
response = r2.put_object(
    Bucket=r2_bucket,
    Key="storage.csv",
    Body=buffer
)

# %%
