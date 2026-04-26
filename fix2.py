c=open("scraper.js","r",encoding="utf-8").read()
old = 'if (street) loc = street[1].trim()'
new = 'if (street && street[1].length < 30) loc = street[1].trim()'
c = c.replace(old, new)
open("scraper.js","w",encoding="utf-8").write(c)
print("Fixed")
