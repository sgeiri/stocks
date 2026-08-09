#!/usr/bin/python

#%% INIT
import os
import pip
import json
import requests
import pandas as pd
import polars as pl
import polars.selectors as cs

from plotnine import *
from plotnine.options import set_option

# SUBSCRIBED WITH EODH
# TOKEN PROVIDED BY THEM
EOD_TOKEN = os.getenv('EOD_TOKEN')

variables = json.load(open('variables.json'))

#%%
# READ ALL EXCHANGES
# LIMITED AMOUNT OF CALLS
exchanges = pl.read_csv('exchanges.csv')

if exchanges.shape[0]==0:
  url = f'https://eodhd.com/api/exchanges-list/?api_token='+EOD_TOKEN+'&fmt=json'
  exchanges = pl.json_normalize(requests.get(url).json())

  exchanges.write_csv('exchanges.csv')
else:
  print("Exchange list already harvested")

#%%
# READ SELECTED EXCHANGES
symbols = pl.read_csv('symbols.csv')
exchangeList = variables['exchange list']

for exchange in [it['exchange'] for it in exchangeList]:
  if exchange not in symbols['Exchange']:
    url = f'https://eodhd.com/api/exchange-symbol-list/'+exchange+'?api_token='+EOD_TOKEN+'&fmt=json'
    # print(url)
    symbPerExch = pl.json_normalize(requests.get(url).json())
    symbols = pl.concat([symbols, symbPerExch])
  else:
    print(exchange+" is already harvested")

symbols.write_csv('symbols.csv')
