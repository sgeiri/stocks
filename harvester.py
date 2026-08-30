#%%
# INIT
import os
import io
import json
import boto3
import requests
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

#%% -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-
# YAHOO DATA
# -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-
# DOWNLOAD THE CURRENT STORAGE
yahooStore = pd.read_csv(r2.get_object(Bucket=r2_bucket, Key='yahoo_store.csv')['Body'])
yahooStore['Date'] = pd.to_datetime(yahooStore['Date'])
yahooStore.set_index('Date', inplace=True)

# GET NEWEST DATA FOR THE TICKERS
yfRes = yf.download(
    tickers=variables['yahooTick'], 
    period="1y",      # 1 Year timeline
    interval="1d",    # Daily EOD candles
    group_by="ticker" # Structure data by symbol
  )

# PROCESS THE YAHOO RESULTS
for ticker in yfRes.columns.levels[0]:
  chunk = yfRes[ticker].copy()
  chunk['Ticker'] = ticker

  yahooStore = pd.concat([yahooStore, chunk])

yahooStore = yahooStore.drop_duplicates()

# WRITE THE PROCESSED DATA TO R2 BUCKET
buffer = io.BytesIO()
yahooStore.to_csv(buffer, index=True)
buffer.seek(0)

response = r2.put_object(
    Bucket=r2_bucket,
    Key="yahoo_store.csv",
    Body=buffer
)

#%% -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-
# EODHD DATA
# -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-
# DOWNLOAD THE CURRENT STORAGE
eodStore = pd.read_csv(r2.get_object(Bucket=r2_bucket, Key='eod_store.csv')['Body'])

# COLLECT DATA
with requests.Session() as s:
  tickGroup = variables['eodTick']

  for tick in tickGroup:
    download = s.get('https://eodhd.com/api/eod/'+tick+'?api_token='+os.environ['EOD_TOKEN'])

    eodRes = pd.read_csv(io.StringIO(download.content.decode('utf-8')))
    eodRes['Ticker'] = tick

    eodStore = pd.concat([eodStore, eodRes])

eodStore.drop_duplicates(inplace=True)

# WRITE THE PROCESSED DATA TO R2 BUCKET
buffer = io.BytesIO()
eodStore.to_csv(buffer, index=False)
buffer.seek(0)

response = r2.put_object(
    Bucket=r2_bucket,
    Key="eod_store.csv",
    Body=buffer
)

# %%
