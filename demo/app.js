const $ = (id) => document.getElementById(id);
const formatter = new Intl.NumberFormat('zh-CN');
const colors = ['#069886', '#4c7ddd', '#f4b157', '#b0bfc9'];
const statusNames = ['已就业', '灵活就业', '升学', '待就业'];

function sum(rows) {
  return rows.reduce((totals, row) => {
    for (let i = 0; i < 6; i++) totals[i] += row[i + 3];
    return totals;
  }, [0, 0, 0, 0, 0, 0]);
}

function fillOptions(select, values) {
  values.sort((a, b) => a.localeCompare(b, 'zh-CN', { numeric: true }));
  for (const value of values) select.add(new Option(value, value));
}

function render(data) {
  const year = $('year-filter').value;
  const major = $('major-filter').value;
  const province = $('province-filter').value;
  const rows = data.groups.filter((row) => (!year || row[0] === year) && (!major || row[1] === major) && (!province || row[2] === province));
  const [total, employed, flexible, studying, unemployed, salary] = sum(rows);
  const employment = employed + flexible;
  const percent = (part, whole) => whole ? `${(part / whole * 100).toFixed(1)}%` : '—';

  $('metric-total').textContent = formatter.format(total);
  $('metric-employed').textContent = percent(employment, total);
  $('metric-placed').textContent = percent(employment + studying, total);
  $('metric-salary').textContent = employment ? `¥${formatter.format(Math.round(salary / employment))}` : '—';
  $('ring-total').textContent = formatter.format(total);
  $('result-count').textContent = `当前筛选：${formatter.format(total)} 条模拟记录`;

  const counts = [employed, flexible, studying, unemployed];
  let cursor = 0;
  const stops = counts.map((count, i) => {
    const start = cursor;
    cursor += total ? count / total * 100 : 0;
    return `${colors[i]} ${start}% ${cursor}%`;
  });
  $('status-ring').style.background = total ? `conic-gradient(${stops.join(',')})` : '#e2e9e5';
  $('status-legend').replaceChildren(...counts.map((count, i) => {
    const item = document.createElement('div');
    const name = document.createElement('span');
    name.className = 'legend-name';
    const dot = document.createElement('span');
    dot.className = 'legend-dot';
    dot.style.background = colors[i];
    name.append(dot, statusNames[i]);
    const value = document.createElement('b');
    value.textContent = percent(count, total);
    item.append(name, value);
    return item;
  }));

  const trendRows = data.groups.filter((row) => (!major || row[1] === major) && (!province || row[2] === province));
  const years = [...new Set(data.groups.map((row) => row[0]))].sort();
  const chart = $('trend-chart');
  chart.replaceChildren(...years.map((item) => {
    const [n, e, f] = sum(trendRows.filter((row) => row[0] === item));
    const rate = n ? (e + f) / n * 100 : 0;
    const column = document.createElement('div');
    column.className = `trend-col${year === item ? ' selected' : ''}`;
    const label = document.createElement('span');
    label.className = 'rate';
    label.textContent = n ? `${rate.toFixed(1)}%` : '—';
    const bar = document.createElement('span');
    bar.className = 'bar';
    bar.style.height = `${Math.max(2, rate * 1.42)}px`;
    const yearLabel = document.createElement('span');
    yearLabel.className = 'year';
    yearLabel.textContent = item;
    column.append(label, bar, yearLabel);
    return column;
  }));
  chart.setAttribute('aria-label', `历届就业率：${years.map((item, i) => `${item} 年 ${chart.children[i].firstChild.textContent}`).join('，')}`);
}

fetch('data.json').then((response) => {
  if (!response.ok) throw new Error('data');
  return response.json();
}).then((data) => {
  fillOptions($('year-filter'), [...new Set(data.groups.map((row) => row[0]))]);
  fillOptions($('major-filter'), [...new Set(data.groups.map((row) => row[1]))]);
  fillOptions($('province-filter'), [...new Set(data.groups.map((row) => row[2]))]);
  for (const id of ['year-filter', 'major-filter', 'province-filter']) $(id).addEventListener('change', () => render(data));
  $('reset-filters').addEventListener('click', () => {
    for (const id of ['year-filter', 'major-filter', 'province-filter']) $(id).value = '';
    render(data);
  });
  render(data);
}).catch(() => { $('demo-error').hidden = false; $('result-count').textContent = '演示数据暂不可用'; });

const film = $('film');
const playFilm = $('play-film');
film.controls = false;
playFilm.hidden = false;
playFilm.addEventListener('click', () => film.play());
film.addEventListener('click', () => { if (!film.controls) film.play(); });
film.addEventListener('play', () => {
  film.controls = true;
  playFilm.hidden = true;
}, { once: true });

const chapters = [...document.querySelectorAll('.chapters button')];
for (const button of chapters) {
  button.addEventListener('click', () => {
    film.currentTime = Number(button.dataset.start);
    film.play();
    film.scrollIntoView({block: 'nearest'});
  });
}
function highlightChapter() {
  const active = chapters.filter(button => film.currentTime >= Number(button.dataset.start)).pop();
  for (const button of chapters) {
    if (button === active) button.setAttribute('aria-current', 'true');
    else button.removeAttribute('aria-current');
  }
}
film.addEventListener('timeupdate', highlightChapter);
film.addEventListener('seeked', highlightChapter);
