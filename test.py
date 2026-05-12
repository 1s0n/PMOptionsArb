from utils import algo, drift, iv
from scraper.scraper import *
from datetime import date, timedelta
import calendar
# calculates the implied probability for one price automatically


# premium = 2.63 # No api for ts yet cus all of them cost a shit ton of money
K = 100
call = True # Call option

# Calculates drift using forward curve with T1 = June 26, and T2 = July 26
mu = drift.forward_curve_drift(6, 2026, 7, 2026)['mu']

# Fetches current (well delayed) market price of crude oil
futures_quote = float(fetch_cme_futures_quote())
# options = fetch_options_quote()
# filtered_options = filter_range(options, K, K)
# if call:
#     premium = filtered_options[0]['call']['last']
# else:
#     premium = filtered_options[0]['put']['last']
premium = 2.03

premium = float(premium)

print(f"Fetched all data!")
print(f"Quote: {futures_quote}  Premium: {premium}")

today = date.today()

# last day of current month
last_day = calendar.monthrange(today.year, today.month)[1]
end_of_month = date(today.year, today.month, last_day)

delta = (end_of_month - today).days

days_left = delta + 1

if call:
    opt_type = "call"
else:
    opt_type = "put"

sigma = iv.black76_implied_vol(premium, futures_quote, K, 0, 2/365, option_type=opt_type)

# sigma = 0.7215

print("Greeks calculated:")
print(f"Sigma: {sigma}  Mu: {mu}")
print(f"There are {days_left} days left until option exp")


probability = algo.implied_probability(futures_quote, K, days_left/365, sigma, mu, call)
print(probability)