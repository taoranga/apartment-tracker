c = open('scraper.js', 'r', encoding='utf-8').read()

old = "const puppeteer = require('puppeteer');"
new = "const puppeteer = require('puppeteer-extra');\npuppeteer.use(require('puppeteer-extra-plugin-stealth')());"
c = c.replace(old, new)

c = c.replace("  await page.setUserAgent('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36');\n", "")
c = c.replace("  await page.setUserAgent('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36');\n", "")

c = c.replace("  await page.evaluateOnNewDocument(() => {\n    Object.defineProperty(navigator, 'webdriver', { get: () => false });\n  });\n", "")

open('scraper.js', 'w', encoding='utf-8').write(c)
print('scraper.js updated with stealth')
