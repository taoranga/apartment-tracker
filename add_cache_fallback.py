c = open('scraper.js', 'r', encoding='utf-8').read()

old = "await page.goto(finalUrl, { waitUntil: 'networkidle2', timeout: 45000 });\n  const text = await page.evaluate(() => document.body.innerText);"

new = """await page.goto(finalUrl, { waitUntil: 'networkidle2', timeout: 45000 });
  let text = await page.evaluate(() => document.body.innerText);
  
  // If madlan returned a bot challenge (very short text), try Google Cache
  if (finalUrl.includes('madlan.co.il') && text.length < 500) {
    const listingId = finalUrl.match(/listings\\/([^?/]+)/);
    if (listingId) {
      const cacheUrl = 'https://webcache.googleusercontent.com/search?q=cache:www.madlan.co.il/listings/' + listingId[1];
      try {
        await page.goto(cacheUrl, { waitUntil: 'networkidle2', timeout: 30000 });
        const cacheText = await page.evaluate(() => document.body.innerText);
        if (cacheText.length > text.length) text = cacheText;
      } catch(e) { /* cache not available */ }
    }
  }"""

if old in c:
    c = c.replace(old, new)
    open('scraper.js', 'w', encoding='utf-8').write(c)
    print('Added Google Cache fallback for madlan')
else:
    print('Pattern not found - checking what exists...')
    idx = c.find('await page.goto(finalUrl')
    if idx >= 0:
        print('Found at:', idx)
        print('Context:', repr(c[idx:idx+150]))
    else:
        print('No goto(finalUrl found at all')