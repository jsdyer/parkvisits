import {fmt} from './ui.mjs';
import {photoRounds, photoRoute, photoLink, historyLink} from './photo-model.mjs';

const get = id => document.getElementById('photo-' + id);
const pretty = year => year.replace('-', '–');
const places = {
  atlantic:['Nova Scotia','Newfoundland and Labrador'],
  ships:['Hamilton, Ontario','Whitehorse, Yukon'],
  canal:['Nova Scotia','Quebec']
};
const visits = n => fmt(n) + (n === 1 ? ' visit' : ' visits');

function make(tag, text) {
  const e = document.createElement(tag);
  e.textContent = text;
  return e;
}

function counter(slot, count) {
  const text = fmt(count);
  const el = get('count-' + slot);
  el.style.setProperty('--places', String(count).length);
  el.setAttribute('role', 'img');
  el.setAttribute('aria-label', text + ' visits');
  el.replaceChildren(...Array.from(text, c => make(c === ',' ? 'span' : 'b', c)));
}

export function mountPhoto(data, pairs) {
  const panel = document.getElementById('photo');
  let games, game, selected, timer;
  const picker = get('pair');
  const buttons = [];
  const replay = get('replay');
  function stop() {
    clearTimeout(timer);
    timer = null;
    replay.textContent = 'Replay 3 years';
    panel.classList.remove('is-replaying');
  }

  function draw(index, {guess, save=true, playing=false} = {}) {
    if (!playing) stop();
    const open = index != null;
    const row = game.rows[index ?? game.answer];
    selected = index;
    panel.classList.toggle('is-open', open);
    const prettyGap = game.gap === 1 ? 'One visit' : visits(game.gap);
    get('title').textContent = !open ? (game.gap ? prettyGap + ' apart' : 'A perfect tie')
      : pretty(row.year) + ' · ' + (row.gap ? visits(row.gap) + ' apart' : 'Tied');
    const winner = row.counts[0] > row.counts[1] ? 0 : 1;
    const lead = row.gap ? game.sides[winner].short + ' had more visits.' : 'Both sites recorded the same number of visits.';
    const feedback = guess == null ? '' : guess === game.answer
      ? 'Correct! ' : 'Your pick had a gap of ' + visits(game.rows[guess].gap) + '. ';
    get('verdict').textContent = open ? feedback + lead : 'Which fiscal year? Pick one below.';
    counter('a', row.counts[0]);
    counter('b', row.counts[1]);
    for (const [i,button] of buttons.entries()) {
      button.replaceChildren(make('span',pretty(game.rows[i].year)));
      button.classList.toggle('is-answer',open && game.answer === i);
      if (open) {
        button.append(make('small', 'Gap ' + fmt(game.rows[i].gap)));
        button.setAttribute('aria-pressed', i === index);
        button.setAttribute('aria-label', pretty(game.rows[i].year) + ', gap of ' + visits(game.rows[i].gap) +
          (game.answer === i ? ', correct year' : ''));
      } else {
        button.removeAttribute('aria-pressed');
        button.removeAttribute('aria-label');
      }
    }
    replay.hidden = get('reset').hidden = !open;
    get('reset').href = photoLink(game, null);
    get('source').href = data.sources[row.year];
    get('source').title = 'Parks Canada · Retrieved ' + data.retrieved;
    get('open').href = historyLink(game,row.year);
    get('note').hidden = !open;
    get('note').textContent = 'Years run April to March. Parks Canada counts repeat visits.';
    if (save) history.replaceState(null, '', photoLink(game, index));
  }

  function choose(round, index=null, save=true) {
    game = round;
    panel.dataset.pair = Object.hasOwn(places, game.id) ? game.id : 'other';
    for (const [i,slot] of ['a','b'].entries()) {
      const side = game.sides[i];
      get(slot).textContent = side.short.replace(/ National Historic Sites$/, '');
      get(slot).title = side.name;
      get('place-' + slot).textContent = places[game.id]?.[i] ||
        (side.name.includes('Historic Site') ? 'Historic site' : 'Parks Canada');
    }
    picker.selectedIndex = 0;
    draw(index,{save});
  }

  function play(round) {
    choose(round);
    buttons[0].focus({preventScroll:true});
    panel.scrollIntoView({block:'start'});
  }

  function setup() {
    games = photoRounds(data, pairs);
    if (!games.length) return;
    picker.add(new Option('Browse ' + fmt(games.length) + ' pairs', ''));
    picker.options[0].disabled = true;
    for (const p of games) picker.add(new Option(p.sides.map(s => s.short).join(' / ') + ' · ' + visits(p.gap), p.id));
    picker.onchange = () => play(games[picker.selectedIndex-1]);
    get('next').onclick = () => play(games[(games.indexOf(game)+1) % games.length]);
    get('reset').onclick = event => {
      event.preventDefault();
      play(game);
    };
    for (let i=0; i<3; i++) {
      const button = document.createElement('button');
      button.type = 'button';
      button.onclick = () => {
        if (selected == null) draw(game.answer, {guess:i});
        else draw(i);
        if (get('title').getBoundingClientRect().top < 60) panel.scrollIntoView();
      };
      buttons.push(button);
      get('years').append(button);
    }
    replay.onclick = () => {
      if (timer != null) {
        draw(selected);
        return;
      }
      let i = 0;
      function advance() {
        if (i === 3) {
          draw(game.answer);
          return;
        }
        draw(i++, {playing:true});
        timer = setTimeout(advance, 1800);
      }
      panel.scrollIntoView({block:'start'});
      panel.classList.add('is-replaying');
      replay.textContent = 'Stop replay';
      advance();
    };
  }

  function fromLink() {
    const route = photoRoute(location);
    if (!route) return;
    if (!games) setup();
    if (!games.length) return;
    const match = games.find(p => p.id === route.id);
    const at = match?.rows.findIndex(row => row.year === route.year);
    choose(match || games[0], match && route.answer ? (at >= 0 ? at : match.answer) : null, false);
    panel.hidden = false;
  }
  fromLink();
  window.addEventListener('hashchange', () => {
    stop();
    if (location.hash.startsWith('#photo=')) {
      fromLink();
      panel.scrollIntoView();
    }
  });
}
