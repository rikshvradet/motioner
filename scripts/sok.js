// Enter i sökrutan visar alla träffar på sok.html i stället för att hoppa till översta träffen.
// Parametern heter ?sok= och inte ?q=, eftersom Material öppnar sökrutan av sig själv vid ?q=.
const BAS = JSON.parse(document.getElementById('__config').textContent).base;

window.addEventListener('keydown', e => {
  const q = e.target.matches?.('.md-search__input') && e.target.value.trim();
  if (e.key !== 'Enter' || !q) return;
  e.preventDefault();
  e.stopImmediatePropagation();  // före Materials egen Enter-hantering
  location.href = `${BAS}/sok.html?sok=${encodeURIComponent(q)}`;
}, true);

const ut = document.getElementById('sok-traffar');
if (ut) {
  const q = new URLSearchParams(location.search).get('sok') || '';
  document.querySelector('.md-search__input').value = q;
  visaResultat(q);
}

function text(html) {
  return new DOMParser().parseFromString(html, 'text/html').body.textContent;
}

// shortcut: enkel delsträngsmatchning (alla ord måste finnas), utan Lunrs böjningar; räcker för några hundra sidor.
async function visaResultat(q) {
  const ord = q.toLowerCase().split(/\s+/).filter(Boolean);
  const { docs } = await (await fetch(`${BAS}/search/search_index.json`)).json();
  const sidor = new Map();
  for (const d of docs) {
    const sida = d.location.split('#')[0];
    const s = sidor.get(sida) || sidor.set(sida, { href: sida, titel: d.title, text: '', tags: d.tags }).get(sida);
    s.text += ' ' + text(d.text);
  }
  const traffar = [];
  for (const s of sidor.values()) {
    const titel = s.titel.toLowerCase(), t = s.text.toLowerCase();
    if (!ord.length || !ord.every(o => titel.includes(o) || t.includes(o))) continue;
    const poang = ord.reduce((p, o) => p + 10 * (titel.split(o).length - 1) + Math.min(t.split(o).length - 1, 5), 0);
    traffar.push({ ...s, poang, forsta: Math.max(0, t.indexOf(ord[0]) - 80) });
  }
  traffar.sort((a, b) => b.poang - a.poang);

  // Samma markup och klasser som Materials sökruta, så att listan ser likadan ut.
  // div i stället för ol/li, annars ger sidans .md-typeset-listor nummer och indrag.
  const el = (tagg, klass, ...barn) => {
    const e = document.createElement(tagg);
    if (klass) e.className = klass;
    e.append(...barn);
    return e;
  };
  const re = ord.length && new RegExp(`(${ord.map(o => o.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|')})`, 'gi');
  const markera = str => re ? str.split(re).map((del, i) => i % 2 ? el('mark', '', del) : del) : [str];

  const lista = el('div', 'md-search-result__list');
  for (const s of traffar) {
    const a = el('a', 'md-search-result__link', el('article', 'md-search-result__article md-typeset',
      el('div', 'md-search-result__icon md-icon'),
      el('h1', '', ...markera(s.titel)),
      el('p', '', ...markera('…' + s.text.slice(s.forsta, s.forsta + 240).trim() + '…')),
      ...(s.tags?.length ? [el('nav', 'md-tags', ...s.tags.map(t => el('span', 'md-tag', t)))] : [])));
    a.href = `${BAS}/${s.href}`;
    lista.append(el('div', 'md-search-result__item', a));
  }
  ut.append(el('div', 'md-search-result',
    el('div', 'md-search-result__meta', ord.length ? `${traffar.length} ${traffar.length === 1 ? "träff" : "träffar"} på ”${q}”` : 'Skriv ett sökord i rutan uppe till höger och tryck Enter.'),
    lista));
}
