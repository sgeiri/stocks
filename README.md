# Stocks

**OUTDATED:**
Harvesting EoD stock prices from [eodhd.com](https://eodhd.com) and then trying to build an evaluation of it.

**UPDATE**
EoD provides insightful information about the exchanges and symbols. Turned to YAHOO FINANCE package in Python to harvest the EoD values. Benefit of that package is larger chunk of symbols to be harvested. EoD is limited to 20 calls per day.

## TASKLIST

First attempt is finding anomaly points in the two time-series harvested. One is Ørsted [ORSTED] stocks and the other is Royal Unibrew [RBREW].

## FURTHER DOWN THE ROAD

Find a strategy, including a model. Getting an inspiration for a formula and decission criteria is essential.

There are few factors worth keeping in mind:

* Minimum holding time:
	* The strategy is long term holding centric.
* Maximum revenue, based on EoD values.
	* Again, the strategy is slow - long term - centric.

How should the decission be calculated/evaluated ? Is it linear regression with specific window and if the close value drops below threshold then sell or buy - depending on if the stocks are in the port