(function () {
  const controls = document.querySelector('#filters');
  if (!controls) return;
  controls.hidden = false;
  const buttons = Array.from(controls.querySelectorAll('button'));
  const cards = Array.from(document.querySelectorAll('.collection'));
  const input = document.querySelector('#query');
  let age = 'すべて', cat = 'すべて';
  const normalize = value => value.normalize('NFKC').toLowerCase().replace(/\s+/g, '');
  function filter() {
    const query = normalize(input.value);
    let count = 0;
    cards.forEach(card => {
      const show = (age === 'すべて' || card.dataset.ages.split('|').includes(age)) &&
        (cat === 'すべて' || card.dataset.category === cat) &&
        normalize(card.dataset.search).includes(query);
      card.hidden = !show; if (show) count++;
    });
    document.querySelector('#result-count').textContent = count + 'テーマ';
    document.querySelector('#empty').hidden = count !== 0;
  }
  buttons.forEach(button => button.addEventListener('click', () => {
    const key = button.hasAttribute('data-age') ? 'age' : 'cat';
    if (key === 'age') age = button.dataset.age; else cat = button.dataset.cat;
    buttons.filter(b => b.hasAttribute('data-' + key)).forEach(b => b.setAttribute('aria-pressed', String(b === button)));
    filter();
  }));
  input.addEventListener('input', filter);
})();
