# Updates
### Kind of works
After a bit of (vibe)coding at school I was able to calculate the probability of touching.
I decided to ditch using the provided IV and calculated my own by using the black-76 formula, becuase the one provided by moomoo was 
absolute dogshit.

So I found a data source for the future option quotes, by scraping it off CME's delayed display (hopefully i dont get ip banned)
and wrote test.py which basically calcualtes the p_touch automatically given a strike price and call/put.

I also did a shit ton of debugging on the stupid ass maths code claude wrote because it got the signs and K/F the wrong way around
which makes it fail the calculation for put options.

Also with the new data source, the probability of everything is like 10%-30% (as in 0.1 - 0.3 in terms of price, not the percentage of difference)
different compared to polymarket, because at school with the moomoo quotes for options that expire in like 3 days
(compared to the ones that expire start of june that i have now) it calculated a perfect 79% probability, idk if 
this is coincidence or not, hopefully it is because if it isnt all my shit now is just wrong.

I need to now find a way to hedge this and do some paper trading tests.

So according to chatgpt the best way to hedge it is to use delta hedge and rebalance every once in a while. I have no idea
how it works but apparently it does the only problem is the trasactional costs that come with rebalancing, which I wont worry about rn
cus im not doing it for real.

Ok I figured out why there was a massive edge, the calculated IV is absolute shit because I think the premium is bad. I 
need a better data source. I might open a interactive broker account.