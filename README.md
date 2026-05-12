# Polymarket vs Options market mispricings

I've seen lots of stuff online to do with PM mispricings which is what lead me to this idea. 
Basically, PM has these markets where you bet on whether a stock (or future or anything really) hits a certain price 
within a timeframe (usually monthly). I've thought to compare these prices to implied probabilities I can calculate from 
option premiums. I will be testing this on crude oil futures.

### Calculating the implied probability of an option
I will only be looking at call options for now. The premium for futures markets is often calculated with the Black-76 formula.

$$C = e^{-rT}\left[F \cdot N(d_1) - K \cdot N(d_2)\right]$$

Where:

$$d_1 = \frac{\ln(F/K) + \frac{\sigma^2}{2}T}{\sigma\sqrt{T}}, \quad d_2 = d_1 - \sigma\sqrt{T}$$

We could caculate 𝜎 manually with Newtons method, but most brokers and apis supply the greeks, and it eliminates any room for error.
So I will be using that instead.

Now with 𝜎, the risk-neutral probability of future closing above K is:

$$P_{terminal} = N(d_2)$$

$$d_2 = \frac{\ln(F/K) - \frac{\sigma^2}{2}T}{\sigma\sqrt{T}}$$

and for puts being ITM its:

$$P_{terminal} = N(-d_2)$$

However, the PM market closes when the price touches a certain limit, instead of an option, which 
only counts the price before expiary date. To account for this, we do some fancy maths. Ts is the part I don't understand 
so I asked chatgpt, and this here is the formula:

$$P_{touch} = N\left(\frac{\ln(F/K) + \mu T}{\sigma\sqrt{T}}\right) + \left(\frac{F}{K}\right)^{2\mu/\sigma^2} \cdot N\left(\frac{\ln(K/F) + \mu T}{\sigma\sqrt{T}}\right)$$

Now in this formula, there is a drift (μ). But future options are risk-neutral, so in theory we can do μ = 0.
But if we sub that in we will get $P_{touch} = 1$ which is just wrong so we need some other value for that.

A good way to calculate drift in futures markets according to ChatGPT is just to use the price of the same future, but with
two different expiration dates. With this formula:

$$\mu = \frac{\ln(F_{T_2}/F_{T_1})}{T_2 - T_1}$$

Where

$F_{T_i}$ = Futures price with expiry date $T_i$ \
$T_1, T_2$ = Expiry dates (in years)

### Problems with ts
As I previously mentioned, these options premiums do not account for risk, where as the PM prices does, so 
I will need a way to seperate these two, or just apply a constant value for the volatility risk premium.