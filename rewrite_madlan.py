c = open('scraper.js', 'r', encoding='utf-8').read()

# Find madlan section boundaries
start = c.index('// Parse Madlan listing')
# Find the yad2 section (or end marker)
end = c.index('// Parse Yad2 listing')
before = c[:start]
after = c[end:]

madlan = r'''// Parse Madlan listing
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

  '''

c = before + madlan + after
open('scraper.js', 'w', encoding='utf-8').write(c)
print('Madlan parser rewritten')
