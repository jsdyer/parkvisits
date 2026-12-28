import { mountPairs } from './pairs.mjs?v=photo';
import { pairList } from './near-ties.mjs';
import { mountPhoto } from './photo.mjs';
import { nearby } from './nearby.mjs';
import { plotAttendance } from './charts.mjs';
import { el, fmt, put, setOptions, showLink, start, table } from './ui.mjs';
import { change, display } from './model.mjs';
start(data => {
  nearby(data).catch(() => put('near-status','Nearby places are unavailable. You can still compare the attendance records below.'));
  const sites = Object.keys(data.sites).sort((a,b) => a.localeCompare(b,'en-CA'));
  const params = new URLSearchParams(location.search);
  const bookings = JSON.parse(el('explore').dataset.bookings || '{}');
  const pairs = pairList(data);
  mountPhoto(data, pairs);
  mountPairs(data, pairs);
  // A bookmarked comparison should open directly on its values.
  if (params.has('first') && location.hash !== '#nearby') el('nearby').before(el('explore'));
  const examples = ['Fort Langley National Historic Site', 'Halifax Citadel National Historic Site'];
  const first = [params.get('first'), ...examples, sites[0]].find(place => sites.includes(place));
  setOptions('first', sites, first);
  const second = sites.includes(examples[1]) && first !== examples[1] ? examples[1] :
    sites.includes(examples[0]) && first !== examples[0] ? examples[0] : sites.find(place => place !== first);
  const requestedSecond = params.get('second');
  setOptions('second', sites, sites.includes(requestedSecond) ? requestedSecond : second ?? first);
  setOptions('year', [...data.years].reverse(), data.years.includes(params.get('year')) ? params.get('year') : data.end);
  function render() {
    const a = el('first').value, b = el('second').value, year = el('year').value;
    const va = data.sites[a][year], vb = data.sites[b][year], diff = change(va, vb);
    put('label1', a); put('label2', b);
    put('value1', display(va)); put('value2', display(vb));
    for (const [index, place] of [a, b].entries()) {
      const link = el('booking' + (index + 1));
      link.hidden = !Object.hasOwn(bookings, place) || (index === 1 && a === b);
      if (link.hidden) {
        link.removeAttribute('href');
        link.removeAttribute('aria-label');
      } else {
        link.href = bookings[place];
        link.setAttribute('aria-label', 'Reservation dates for ' + place + ' in Camp Calendar');
      }
    }
    const attendance = value => typeof value === 'number' ? display(value) + ' visits' : display(value).toLowerCase();
    let finding;
    if (a === b) {
      finding = a + ' in ' + year + ' — ' + attendance(va) + '. Choose a second place to compare.';
    } else if (diff === null) {
      finding = 'In ' + year + ', ' + a + ' — ' + attendance(va) + '. ' + b + ' — ' + attendance(vb) + '.';
    } else if (diff === 0) {
      finding = a + ' and ' + b + ' each recorded ' + fmt(va) + ' visits in ' + year + '.';
    } else {
      const lead = Math.abs(diff) === 1 ? 'one more visit' : fmt(Math.abs(diff)) + ' more visits';
      finding = (diff > 0 ? b : a) + ' recorded ' + lead + ' than ' + (diff > 0 ? a : b) + ' in ' + year + '.';
    }
    put('finding', finding);
    table('history', ['Fiscal year', a, b], [...data.years].reverse().map(y =>
      [y, display(data.sites[a][y]), display(data.sites[b][y])]));
    showLink('source', data.sources[year]);
    put('bar-title', 'Visits in '+year);
    plotAttendance(data, [a,b], year);
  }
  el('explore').addEventListener('change', () => {
    render();
    const url = new URL(location.href);
    for (const field of ['first', 'second', 'year']) url.searchParams.set(field, el(field).value);
    url.searchParams.delete('tie');
    url.searchParams.delete('at');
    if(url.hash==='#near-ties'||url.hash.startsWith('#photo='))url.hash='#explore';
    history.replaceState(null, '', url);
  });
  new ResizeObserver(render).observe(el('trend').parentElement);
  render();
}).then(() => {
  // A fragment can resolve while the async chart is still hidden on slow connections.
  if (location.hash === '#explore' && !el('explore').hidden) {
    el('explore').scrollIntoView({block:'start'});
  }
});
