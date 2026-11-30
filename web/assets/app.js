'use strict';

const $ = id => document.getElementById(id);
const papers = JSON.parse($('paper-data').textContent);
const priorities = JSON.parse(document.body.dataset.priorities);
const burmesePapers = papers.filter(paper => paper.burmeseKind);
const groups = [...new Set(papers.map(paper => paper.group))].sort();
const narrow = matchMedia('(max-width: 860px)');
const colorPreference = matchMedia('(prefers-color-scheme: dark)');
const catalog = document.querySelector('.catalog');
const query = $('query');
const year = $('year');
const priority = $('priority');
const order = $('sort');
const codeOnly = $('code-only');
const results = $('results');
const reader = $('reader');
const detail = $('paper-detail');
const reset = $('clear-filters');
const back = $('back');
const topicButtons = new Map();

let burmese = false;
let selectedId = '';
let topic = '';
let filtered = [];
let terms = [];
let highlighter = null;
let paperLinks = new Map();
let renderedPaper = '';

const specs = [
  ['模型与底座', 'models'],
  ['数据集与基准', 'datasets'],
  ['关键词', 'keywords'],
];
const searchFields = [
  'id', 'title', 'authors', 'year', 'venue', 'group', 'category', 'arxiv_id', 'priority',
  'tldr', 'models', 'datasets', 'keywords', 'motivation', 'method', 'result', 'limitations', 'takeaways',
];
const byId = (a, b) => a.id.localeCompare(b.id, undefined, {numeric: true});
const byYear = (a, b) => Number(b.year) - Number(a.year) || byId(a, b);
const comparators = {
  priority: (a, b) => priorities.indexOf(a.priority) - priorities.indexOf(b.priority) || byYear(a, b),
  recent: byYear,
  number: byId,
};

function element(tag, className = '', value = '') {
  const node = document.createElement(tag);
  if (className) node.className = className;
  node.textContent = value;
  return node;
}

function highlight(parent, value) {
  if (!highlighter) {
    parent.append(value);
    return;
  }
  let start = 0;
  for (const match of value.matchAll(highlighter)) {
    parent.append(value.slice(start, match.index), element('mark', '', match[0]));
    start = match.index + match[0].length;
  }
  parent.append(value.slice(start));
}

function inline(parent, value) {
  let start = 0;
  for (const match of value.matchAll(/\*\*([^*]+)\*\*/g)) {
    highlight(parent, value.slice(start, match.index));
    const strong = element('strong');
    highlight(strong, match[1]);
    parent.append(strong);
    start = match.index + match[0].length;
  }
  highlight(parent, value.slice(start));
}

function renderProse(parent, value) {
  let list = null;
  let paragraph = [];
  function flushParagraph() {
    if (!paragraph.length) return;
    const node = element('p');
    inline(node, paragraph.join(' '));
    parent.append(node);
    paragraph = [];
  }
  for (const raw of value.split('\n')) {
    const line = raw.trim();
    if (line.startsWith('- ')) {
      flushParagraph();
      if (!list) {
        list = element('ul');
        parent.append(list);
      }
      const item = element('li');
      inline(item, line.slice(2));
      list.append(item);
    } else {
      list = null;
      if (line) paragraph.push(line);
      else flushParagraph();
    }
  }
  flushParagraph();
}

function route(id = '') {
  if (burmese) return id ? '#burmese/' + id : '#burmese';
  return id ? '#' + id : '#catalog';
}

function paperMeta(paper, isReader) {
  const meta = element('div', 'meta');
  meta.append(element('span', 'mono', paper.id), element('span', 'mono', paper.year));
  meta.append(element('span', '', paper.venue));
  if (isReader) meta.append(element('span', '', paper.group));
  meta.append(element('span', '', paper.priority));
  if (!isReader && paper.project) meta.append(element('span', 'code-label', 'Code'));
  return meta;
}

function paperRow(paper) {
  const row = element('li');
  const link = element('a', 'record');
  link.href = route(paper.id);
  const title = element('span', 'record-title');
  highlight(title, paper.title);
  const teaser = element('span', 'preview');
  const firstSentence = paper.motivation.match(/^.+?(?:[。！？]|[.!?](?=\s|$))/u)?.[0];
  inline(teaser, paper.tldr || firstSentence || paper.motivation.split('\n')[0]);
  link.append(paperMeta(paper, false), title, teaser, element('span', 'record-topic', paper.group));
  link.addEventListener('click', event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    selectPaper(paper.id, {focusTitle: narrow.matches});
  });
  paperLinks.set(paper.id, link);
  row.append(link);
  return row;
}

function actionLink(label, url, newTab = true) {
  const link = element('a', '', label);
  link.href = url;
  if (newTab) {
    link.target = '_blank';
    link.rel = 'noopener';
  }
  return link;
}

function bibtexValue(value) {
  const escapes = {
    '\\': '\\textbackslash{}', '{': '\\{', '}': '\\}', '&': '\\&', '%': '\\%',
    '#': '\\#', '$': '\\$', '_': '\\_', '~': '\\textasciitilde{}', '^': '\\textasciicircum{}',
  };
  return value.replace(/[\\{}&%#$_~^]/g, char => escapes[char]).replace(/\s+/g, ' ');
}

function bibtex(paper) {
  const article = /^(nature|science|transactions|journal)\b/i.test(paper.venue);
  const preprint = /arxiv|technical report|openreview/i.test(paper.venue);
  const type = article ? 'article' : preprint || !paper.venue ? 'misc' : 'inproceedings';
  const fields = [
    ['title', bibtexValue(paper.title)],
    ['author', paper.authors.map(bibtexValue).join(' and ')],
    ['year', bibtexValue(paper.year)],
  ];
  if (type !== 'misc') fields.push([article ? 'journal' : 'booktitle', bibtexValue(paper.venue)]);
  if (paper.source) fields.push(['url', paper.source]);
  if (paper.arxiv_id) fields.push(['eprint', paper.arxiv_id], ['archivePrefix', 'arXiv']);
  return '@' + type + '{' + paper.id + ',\n' +
    fields.map(([key, value]) => '  ' + key + ' = {' + value + '}').join(',\n') + '\n}';
}

async function copyText(value) {
  try {
    await navigator.clipboard.writeText(value);
    return true;
  } catch {
    // File URLs and browsers without clipboard permission can use native selection.
    const previous = document.activeElement;
    const input = element('textarea', 'sr-only');
    input.value = value;
    input.readOnly = true;
    document.body.append(input);
    input.select();
    try {
      return document.execCommand('copy');
    } catch {
      return false;
    } finally {
      input.remove();
      previous?.focus({preventScroll: true});
    }
  }
}

function copyButton(label, value, feedback) {
  const button = element('button', '', label);
  button.type = 'button';
  let timer;
  button.addEventListener('click', async () => {
    const copied = await copyText(value);
    feedback.textContent = copied ? label + ' · 已复制' : '复制失败';
    clearTimeout(timer);
    timer = setTimeout(() => { feedback.textContent = ''; }, 2400);
  });
  return button;
}

function buildReader(paper) {
  const fragment = document.createDocumentFragment();
  const title = element('h2');
  title.tabIndex = -1;
  highlight(title, paper.title);
  fragment.append(paperMeta(paper, true), title, element('p', 'authors', paper.authors.join('、')));

  const actions = element('div', 'actions');
  if (paper.source) actions.append(actionLink('原文 ↗', paper.source));
  if (paper.project) actions.append(actionLink('代码 ↗', paper.project));
  if (paper.pdf) actions.append(actionLink('本地 PDF ↗', paper.pdf));
  if (paper.note) actions.append(actionLink('笔记源文件', paper.note));
  const feedback = element('span', 'copy-feedback');
  feedback.setAttribute('role', 'status');
  const share = new URL(route(paper.id), location.href).href;
  actions.append(copyButton('复制 BibTeX', bibtex(paper), feedback), copyButton('复制链接', share, feedback), feedback);
  fragment.append(actions);

  if (paper.tldr) {
    const summary = element('div', 'tldr');
    summary.append(element('strong', 'tldr-label', '一句话总结'));
    renderProse(summary, paper.tldr);
    fragment.append(summary);
  }

  const details = element('dl', 'specs');
  for (const [label, field] of specs) {
    if (!paper[field]) continue;
    const pair = element('div');
    const value = element('dd');
    inline(value, paper[field]);
    pair.append(element('dt', '', label), value);
    details.append(pair);
  }
  if (details.childElementCount) fragment.append(details);

  if (burmese && paper.burmeseKind) {
    const evidence = element('div', 'evidence');
    evidence.append(element('strong', '', '缅甸语证据 · ' + paper.burmeseKind));
    renderProse(evidence, paper.burmeseEvidence);
    fragment.append(evidence);
  }

  const chapters = $('chapters').content.cloneNode(true);
  for (const chapter of chapters.querySelectorAll('[data-field]')) {
    const value = paper[chapter.dataset.field];
    if (value) renderProse(chapter.lastElementChild, value);
    else chapter.remove();
  }
  fragment.append(chapters);
  detail.replaceChildren(fragment);
}

function updateSelection({focusTitle = false, force = false} = {}) {
  const paper = filtered.find(item => item.id === selectedId) || (!narrow.matches ? filtered[0] : null);
  const active = paper?.id || '';
  for (const [id, link] of paperLinks) {
    if (id === active) link.setAttribute('aria-current', 'true');
    else link.removeAttribute('aria-current');
  }
  catalog.dataset.reading = String(Boolean(paper && narrow.matches));
  reader.hidden = !paper;
  if (!paper) {
    detail.replaceChildren();
  } else if (force || active !== renderedPaper) {
    buildReader(paper);
    if (active !== renderedPaper) reader.scrollTop = 0;
  }
  renderedPaper = active;
  if (focusTitle && paper) {
    window.scrollTo(0, 0);
    detail.querySelector('h2').focus({preventScroll: true});
  }
}

function renderFilters() {
  const scope = burmese ? burmesePapers : papers;
  terms = [...new Set(query.value.toLowerCase().trim().split(/\s+/).filter(Boolean))];
  const escaped = terms.sort((a, b) => b.length - a.length)
    .map(term => term.replace(/[.*+?$^{}()|[\]\\]/g, '\\$&'));
  highlighter = escaped.length ? new RegExp(escaped.join('|'), 'giu') : null;

  const available = scope.filter(paper => {
    if ((year.value && paper.year !== year.value) ||
        (priority.value && paper.priority !== priority.value) ||
        (codeOnly.getAttribute('aria-pressed') === 'true' && !paper.project)) return false;
    const searchable = searchFields.map(field => paper[field]).join(' ') +
      (burmese ? ' ' + paper.burmeseKind + ' ' + paper.burmeseEvidence : '');
    return terms.every(term => searchable.toLowerCase().includes(term));
  });
  const counts = new Map();
  for (const paper of available) counts.set(paper.group, (counts.get(paper.group) || 0) + 1);
  for (const [group, button] of topicButtons) {
    button.lastElementChild.textContent = group ? counts.get(group) || 0 : available.length;
    button.setAttribute('aria-pressed', String(group === topic));
  }

  filtered = (topic ? available.filter(paper => paper.group === topic) : available).sort(comparators[order.value]);
  $('status').textContent = '匹配 ' + filtered.length + ' / ' + scope.length + ' 篇';
  reset.hidden = !(query.value || year.value || priority.value || topic || order.value !== 'priority' ||
    codeOnly.getAttribute('aria-pressed') === 'true');
  paperLinks = new Map();
  results.replaceChildren(...(filtered.length ? filtered.map(paperRow) :
    [element('li', 'empty', '没有匹配的论文。试试其他关键词或清除筛选。')]));
  updateSelection({force: true});
}

function clearFilters() {
  $('controls').reset();
  codeOnly.setAttribute('aria-pressed', 'false');
  topic = '';
}

function selectPaper(id, {focusTitle = false} = {}) {
  const hash = route(id);
  if (location.hash !== hash) history.pushState(null, '', hash);
  selectedId = id;
  updateSelection({focusTitle});
}

function showList() {
  const previous = selectedId;
  selectPaper('');
  paperLinks.get(previous)?.focus();
}

function syncRoute() {
  const [, view = '', id = ''] = location.hash.match(/^#([^/]+)(?:\/(R\d+))?$/) || [];
  const wasBurmese = burmese;
  burmese = view === 'burmese';
  const scope = burmese ? burmesePapers : papers;
  const requested = burmese ? id : view;
  selectedId = scope.some(paper => paper.id === requested) ? requested : '';
  if (wasBurmese !== burmese || (selectedId && !filtered.some(paper => paper.id === selectedId))) clearFilters();
  for (const [tab, current] of [[$('all-tab'), !burmese], [$('burmese-tab'), burmese]]) {
    if (current) tab.setAttribute('aria-current', 'page');
    else tab.removeAttribute('aria-current');
  }
  $('burmese-note').hidden = !burmese;
  back.href = route();
  renderFilters();
  if (narrow.matches && selectedId) window.scrollTo(0, 0);
}

$('all-tab').querySelector('.count').textContent = papers.length;
$('burmese-tab').querySelector('.count').textContent = burmesePapers.length;
for (const value of [...new Set(papers.map(paper => paper.year))].filter(Boolean).sort((a, b) => b - a)) {
  year.add(new Option(value, value));
}
for (const value of priorities) priority.add(new Option(value, value));
for (const group of ['', ...groups]) {
  const button = element('button', 'chip', group || '全部专题');
  button.type = 'button';
  button.append(element('span', 'count'));
  button.addEventListener('click', () => {
    topic = topic === group ? '' : group;
    renderFilters();
  });
  topicButtons.set(group, button);
  $('topics').append(button);
}

$('controls').addEventListener('submit', event => event.preventDefault());
query.addEventListener('input', renderFilters);
for (const control of [year, priority, order]) control.addEventListener('change', renderFilters);
codeOnly.addEventListener('click', () => {
  codeOnly.setAttribute('aria-pressed', String(codeOnly.getAttribute('aria-pressed') !== 'true'));
  renderFilters();
});
reset.addEventListener('click', () => {
  clearFilters();
  renderFilters();
  query.focus();
});
back.addEventListener('click', event => {
  if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  showList();
});

document.addEventListener('keydown', event => {
  const editable = event.target.closest('input, select, textarea, [contenteditable]');
  if (event.isComposing || event.ctrlKey || event.metaKey || event.altKey) return;
  if (event.key === 'Escape' && (event.target === query || (!editable && query.value))) {
    query.value = '';
    renderFilters();
    query.blur();
    return;
  }
  if (editable) return;
  if (event.key === '/') {
    event.preventDefault();
    if (narrow.matches && selectedId) showList();
    query.focus();
    return;
  }
  const direction = {j: 1, ArrowDown: 1, k: -1, ArrowUp: -1}[event.key];
  if (!direction || !filtered.length) return;
  event.preventDefault();
  const current = filtered.findIndex(paper => paper.id === renderedPaper);
  const next = current < 0 ? (direction > 0 ? 0 : filtered.length - 1) :
    Math.max(0, Math.min(filtered.length - 1, current + direction));
  const id = filtered[next].id;
  const rowHadFocus = results.contains(document.activeElement);
  selectPaper(id, {focusTitle: narrow.matches});
  if (!narrow.matches) {
    if (rowHadFocus) paperLinks.get(id)?.focus({preventScroll: true});
    paperLinks.get(id)?.scrollIntoView({block: 'nearest'});
  }
});

const themeToggle = $('theme-toggle');
let manualTheme;
try { manualTheme = localStorage.getItem('paperbase-theme'); } catch {}
function updateTheme() {
  const active = ['dark', 'light'].includes(manualTheme) ? manualTheme : colorPreference.matches ? 'dark' : 'light';
  document.documentElement.dataset.theme = active;
  themeToggle.setAttribute('aria-pressed', String(active === 'dark'));
}
themeToggle.addEventListener('click', () => {
  manualTheme = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
  try { localStorage.setItem('paperbase-theme', manualTheme); } catch {}
  updateTheme();
});
colorPreference.addEventListener('change', updateTheme);
narrow.addEventListener('change', () => updateSelection());
window.addEventListener('hashchange', syncRoute);
updateTheme();
syncRoute();
