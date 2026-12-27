// A match from the archive supplies the two sites and the small gap to find.
// Rotate the starting year so the answer isn't always the middle button.
export function photoRounds(data, pairs) {
  const priority = ['atlantic', 'ships', 'canal'];
  const order = p => priority.includes(p.id) ? priority.indexOf(p.id) : priority.length;
  const games = [];
  for (const pair of [...pairs].sort((a,b) => order(a) - order(b))) {
    const {id, a, b, years: base, gaps} = pair;
    const target = data.years.indexOf(base[1]);
    const preferred = id === 'atlantic' ? 1 : id === 'ships' ? 0 : id === 'canal' ? 2 :
      [...id].reduce((n, c) => n + c.charCodeAt(0), 0) % 3;
    const possibilities = [];
    for (const answer of [preferred, (preferred+1)%3, (preferred+2)%3]) {
      const start = target-answer;
      if (start < 0) continue;
      const years = data.years.slice(start, start+3);
      if (years.length !== 3 || parseInt(years[2])-parseInt(years[0]) !== 2) continue;
      const rows = years.map(year => {
        const counts = [data.sites[a.name][year], data.sites[b.name][year]];
        return {year, counts, gap: Math.abs(counts[0]-counts[1])};
      });
      if (!rows.every(r => r.counts.every(n => Number.isInteger(n) && n > 0))) continue;
      if (rows.filter(r => r.gap === gaps[1]).length !== 1) continue;
      possibilities.push({id, sides:[a,b], rows, answer, gap:gaps[1]});
    }
    const round = possibilities.find(p => p.rows.every(r => r.gap >= p.gap)) || possibilities[0];
    if (round) {
      // The original archive ID begins with the answer year. Keep it out of quiz links.
      if (!priority.includes(id)) round.id = id.slice(8) + "." + round.gap;
      games.push(round);
    }
  }
  return games;
}

export function photoRoute({hash, search}) {
  const old = ['first', 'second', 'year', 'town', 'tie', 'at'];
  if (old.some(key => new URLSearchParams(search).has(key))) return null;
  if (hash && !hash.startsWith('#photo=')) return null;
  const params = new URLSearchParams(hash.slice(1));
  return {id:params.get('photo') || 'atlantic', answer:params.get('view') === 'answer', year:params.get('year')};
}

export function photoLink(round, selected) {
  const params = new URLSearchParams({photo:round.id, view:selected == null ? 'play' : 'answer'});
  if (selected != null && selected !== round.answer) params.set('year', round.rows[selected].year);
  return '#' + params;
}

export function historyLink({sides}, year) {
  const [a,b] = sides;
  return '?' + new URLSearchParams({first:a.name,second:b.name,year}) + '#explore';
}
