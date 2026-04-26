const puppeteer = require('puppeteer-extra');
puppeteer.use(require('puppeteer-extra-plugin-stealth')());
const url = process.argv[2];
if (!url) { console.error('No URL'); process.exit(1); }

(async () => {
  const browser = await puppeteer.launch({
    headless: 'new',
    executablePath: process.env.PUPPETEER_EXECUTABLE_PATH || undefined,
    args: ['--disable-blink-features=AutomationControlled', '--no-sandbox', '--disable-setuid-sandbox', '--disable-dev-shm-usage']
  });
  const page = await browser.newPage();

  let finalUrl = url;
  // Handle Google share links
  if (url.includes('share.google')) {
    await page.goto(url, { waitUntil: 'networkidle2', timeout: 30000 });
    finalUrl = page.url();
  }

  await page.goto(finalUrl, { waitUntil: 'networkidle2', timeout: 45000 });
  let text = await page.evaluate(() => document.body.innerText);
  
  // If madlan returned a bot challenge (very short text), try Google Cache
  if (finalUrl.includes('madlan.co.il') && text.length < 500) {
    const listingId = finalUrl.match(/listings\/([^?/]+)/);
    if (listingId) {
      const cacheUrl = 'https://webcache.googleusercontent.com/search?q=cache:www.madlan.co.il/listings/' + listingId[1];
      try {
        await page.goto(cacheUrl, { waitUntil: 'networkidle2', timeout: 30000 });
        const cacheText = await page.evaluate(() => document.body.innerText);
        if (cacheText.length > text.length) text = cacheText;
      } catch(e) { /* cache not available */ }
    }
  }

  const result = { location: '', price: '', details: '', condition: '-', notes: '', link: finalUrl };

  // Parse Madlan listing
  if (finalUrl.includes('madlan.co.il')) {
    // Price: handle RTL marks - find pattern like "5,900,000" followed by "₪"
    const priceMatch = text.match(/([0-9,]{5,})\s*[^\n]*₪/);
    if (priceMatch) {
      const p = parseInt(priceMatch[1].replace(/,/g, ''));
      if (p > 100000) result.price = (p / 1000000).toFixed(2).replace(/\.?0+$/, '') + 'M';
    }

    // Location: line right before "דירה למכירה"
    const locMatch = text.match(/([^\n]+)\n\u05d3\u05d9\u05e8\u05d4 \u05dc\u05de\u05db\u05d9\u05e8\u05d4/);
    if (locMatch) result.location = locMatch[1].trim();

    // Rooms: number on its own line before "חדרים" 
    const roomMatch = text.match(/(\d+\.?\d*)\n\u05d7\u05d3\u05e8\u05d9\u05dd/);
    // Floor: number on its own line before "קומה"
    const floorMatch = text.match(/(\d+)\n\u05e7\u05d5\u05de\u05d4/);
    // Size: number on its own line before "מ״ר"
    const sizeMatch = text.match(/(\d+)\n\u05de\u05f4\u05e8/);

    let details = '';
    if (roomMatch) details += roomMatch[1] + 'R';
    const balcMatch = text.match(/\u05de\u05e8\u05e4\u05e1\u05ea/);
    if (balcMatch) details += ', \u05de\u05e8\u05e4\u05e1\u05ea';
    if (sizeMatch) details += (details ? ', ' : '') + sizeMatch[1] + ' \u05de\u05f4\u05e8';
    result.details = details || '\u05dc\u05d0 \u05d6\u05d5\u05d4\u05d4';

    // Add floor to location
    if (floorMatch && result.location && result.location !== '\u05dc\u05d0 \u05d6\u05d5\u05d4\u05d4') {
      result.location += ', \u05e7\u05d5\u05de\u05d4 ' + floorMatch[1];
    }

    // Condition: "מצב הנכס\n<value>"
    const condMatch = text.match(/\u05de\u05e6\u05d1 \u05d4\u05e0\u05db\u05e1\n([^\n]+)/);
    if (condMatch) {
      const cv = condMatch[1].trim();
      if (cv === '\u05d7\u05d3\u05e9') result.condition = '\u05d7\u05d3\u05e9';
      else if (cv === '\u05e9\u05de\u05d5\u05e8') result.condition = '\u05e9\u05de\u05d5\u05e8';
      else if (cv === '\u05de\u05e9\u05d5\u05e4\u05e5') result.condition = '\u05de\u05e9\u05d5\u05e4\u05e5';
      else if (cv.includes('\u05e9\u05d9\u05e4\u05d5\u05e5')) result.condition = '\u05e6\u05e8\u05d9\u05da \u05e9\u05d9\u05e4\u05d5\u05e5';
      else result.condition = cv;
    }

    // Notes: description after "תיאור הנכס\n"
    const descMatch = text.match(/\u05ea\u05d9\u05d0\u05d5\u05e8 \u05d4\u05e0\u05db\u05e1\n+([\s\S]*?)(?:\u05e7\u05e8\u05d0\u05d5 \u05e2\u05d5\u05d3|\u05de\u05e4\u05e8\u05d8 \u05de\u05dc\u05d0)/);
    if (descMatch) result.notes = descMatch[1].replace(/\n/g, ' ').trim().substring(0, 300);
  }

  // Parse Yad2 listing
  if (finalUrl.includes('yad2.co.il')) {
    // Price: find lines like '4,700,000 \u20aa' - take first one > 500K
    const priceLines = text.match(/^[\s]*([0-9,]{7,})\s*\u20aa/gm);
    if (priceLines) {
      for (const pl of priceLines) {
        const m = pl.match(/([0-9,]+)/);
        if (m) { const v = parseInt(m[1].replace(/,/g,'')); if (v > 500000) { result.price = (v/1000000).toFixed(2).replace(/\.?0+$/,'') + 'M'; break; } }
      }
    }
    // Rooms/size/floor - handle no-space variants like 4\u05d7\u05d3\u05e8\u05d9\u05dd, 90\u05de\u05f4\u05e8
    const roomMatch = text.match(/(\d+\.?\d*)\s*\u05d7\u05d3\u05e8\u05d9\u05dd/);
    const mMatch = text.match(/(\d+)\s*\u05de[\u05f4\u0022]\u05e8/);
    const floorFull = text.match(/\u05e7\u05d5\u05de\u05d4\s*(\d+\/\d+)/);
    const floorNum = text.match(/\u05e7\u05d5\u05de\u05d4\s*(\d+)/);
    let details = '';
    if (roomMatch) details += roomMatch[1] + 'R';
    if (mMatch) details += (details?', ':'') + mMatch[1] + ' \u05de\u05f4\u05e8';
    result.details = details || '\u05dc\u05d0 \u05d6\u05d5\u05d4\u05d4';
    // Location: find '\u05d3\u05d9\u05e8\u05d4, X, Y' line
    const locLine = text.match(/\u05d3\u05d9\u05e8\u05d4,\s*([^\n]+)/);
    let loc = locLine ? locLine[1].trim() : '';
    // Add floor
    if (floorFull) loc += (loc?', \u05e7\u05d5\u05de\u05d4 ':'\u05e7\u05d5\u05de\u05d4 ') + floorFull[1];
    else if (floorNum) loc += (loc?', \u05e7\u05d5\u05de\u05d4 ':'\u05e7\u05d5\u05de\u05d4 ') + floorNum[1];
    // Add street name (line before \u05d3\u05d9\u05e8\u05d4)
    const street = text.match(/^([\u05d0-\u05ea\u0022\u05f3\u05f4]+(?:\s+[\u05d0-\u05ea\u0022\u05f3\u05f4]+)*)\n\s*\u05d3\u05d9\u05e8\u05d4/m);
    if (street && street[1].length < 30) loc = street[1].trim() + ', ' + loc;
    result.location = loc || '\u05dc\u05d0 \u05d6\u05d5\u05d4\u05d4';
    // Condition
    const cond = text.match(/\u05de\u05e6\u05d1 \u05d4\u05e0\u05db\u05e1([^\n]*?)(?:\u05e7\u05d5\u05de\u05d5\u05ea|\u05d7\u05e0\u05d9\u05d5\u05ea|\u05de\u05d7\u05d9\u05e8)/);
    if (cond) {
      const cv = cond[1];
      if (cv.includes('\u05e9\u05de\u05d5\u05e8')) result.condition = '\u05e9\u05de\u05d5\u05e8';
      else if (cv.includes('\u05d7\u05d3\u05e9')) result.condition = '\u05d7\u05d3\u05e9';
      else if (cv.includes('\u05de\u05e9\u05d5\u05e4\u05e5')) result.condition = '\u05de\u05e9\u05d5\u05e4\u05e5';
      else if (cv.includes('\u05e9\u05d9\u05e4\u05d5\u05e5')) result.condition = '\u05e6\u05e8\u05d9\u05da \u05e9\u05d9\u05e4\u05d5\u05e5';
    }
    // Notes - description block
    const desc = text.match(/\u05d3\u05d9\u05e8\u05ea?\s+\d+\s*\u05d7\u05d3\u05e8\u05d9\u05dd([\s\S]*?)(?:\u05e1\u05d5\u05d2 \u05d4\u05e2\u05e1\u05e7\u05d4|\u05e4\u05e8\u05d8\u05d9\u05dd \u05e0\u05d5\u05e1\u05e4\u05d9\u05dd|\u05de\u05e4\u05e8\u05d8)/);
    if (desc) result.notes = desc[0].replace(/\n/g,' ').trim().substring(0, 300);
  }

  console.log(JSON.stringify(result));
  await browser.close();
})();
