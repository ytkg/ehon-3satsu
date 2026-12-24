(function () {
  const controls = document.querySelector('#filters');
  if (!controls) return;
  controls.hidden = false;
  const buttons = Array.from(controls.querySelectorAll('[data-age], [data-cat]'));
  const cards = Array.from(document.querySelectorAll('.collection'));
  const input = document.querySelector('#query');
  const subGroup = document.querySelector('#subcategory-group');
  const subChips = document.querySelector('#subcategory-chips');
  let age = 'すべて', cat = 'すべて', sub = 'すべて';
  const normalize = value => value.normalize('NFKC').toLowerCase().replace(/\s+/g, '');
  buttons.forEach(button => {
    const count = document.createElement('span');
    count.className = 'chip-count';
    button.append(' ', count);
  });
  function renderSubcategories() {
    if (!subGroup || !subChips) return;
    subChips.replaceChildren();
    subGroup.hidden = cat === 'すべて';
    if (subGroup.hidden) return;
    const names = ['すべて', ...new Set(cards.filter(card => card.dataset.category === cat).map(card => card.dataset.subcategory))];
    names.forEach(name => {
      const button = document.createElement('button');
      button.type = 'button';
      button.dataset.sub = name;
      button.textContent = name + ' ';
      const count = document.createElement('span');
      count.className = 'chip-count';
      button.append(count);
      button.addEventListener('click', () => {
        sub = name;
        filter();
      });
      subChips.append(button);
    });
    subChips.scrollLeft = 0;
  }
  function filter() {
    const query = normalize(input.value);
    const queried = cards.filter(card => normalize(card.dataset.search).includes(query));
    const matchesAge = (card, value) => value === 'すべて' || card.dataset.ages.split('|').includes(value);
    const matchesCat = (card, value) => value === 'すべて' || card.dataset.category === value;
    const matchesSub = card => sub === 'すべて' || card.dataset.subcategory === sub;
    const matches = queried.filter(card => matchesAge(card, age) && matchesCat(card, cat));
    buttons.forEach(button => {
      const count = button.hasAttribute('data-age')
        ? queried.filter(card => matchesAge(card, button.dataset.age) && matchesCat(card, cat) && matchesSub(card)).length
        : queried.filter(card => matchesAge(card, age) && matchesCat(card, button.dataset.cat)).length;
      button.querySelector('.chip-count').textContent = count;
    });
    const counts = new Map();
    matches.forEach(card => {
      const name = card.dataset.subcategory;
      counts.set(name, (counts.get(name) || 0) + 1);
    });
    const visible = new Set(matches.filter(matchesSub));
    cards.forEach(card => { card.hidden = !visible.has(card); });
    subChips?.querySelectorAll('button').forEach(button => {
      const name = button.dataset.sub;
      const count = name === 'すべて' ? matches.length : counts.get(name) || 0;
      button.querySelector('.chip-count').textContent = count;
      button.setAttribute('aria-pressed', String(name === sub));
      button.hidden = name !== 'すべて' && name !== sub && count === 0;
    });
    document.querySelector('#result-count').textContent = visible.size + 'テーマ';
    document.querySelector('#empty').hidden = visible.size !== 0;
  }
  buttons.forEach(button => button.addEventListener('click', () => {
    const key = button.hasAttribute('data-age') ? 'age' : 'cat';
    if (key === 'age') age = button.dataset.age;
    else if (cat !== button.dataset.cat) {
      cat = button.dataset.cat;
      sub = 'すべて';
      renderSubcategories();
    }
    buttons.filter(b => b.hasAttribute('data-' + key)).forEach(b => b.setAttribute('aria-pressed', String(b === button)));
    filter();
  }));
  input.addEventListener('input', filter);
  filter();
})();
