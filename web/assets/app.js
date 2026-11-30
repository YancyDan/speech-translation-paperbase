const papers = JSON.parse(document.querySelector('#paper-data').textContent);
    const ranks = JSON.parse(document.body.dataset.priorities);
    const $ = selector => document.querySelector(selector);
    const narrow = matchMedia('(max-width: 800px)');
    const query = $('#query');
    const field = $('#field');
    const topic = $('#topic');
    const evidence = $('#evidence');
    const sort = $('#sort');
    const results = $('#results');
    const host = $('#reader-host');
    const status = $('#status');
    const reset = $('#reset');
    const form = $('#controls');
    let priority = '';
    let selected = '';
    let burmese = false;
    let scope = papers;

    const normalize = value => value.normalize('NFKC').toLowerCase();
    for (const paper of papers) {
      paper.searchText = normalize([
        paper.id, paper.title, ...paper.authors, paper.year, paper.venue, paper.group,
        paper.motivation, paper.method, paper.result, paper.relevance, paper.burmeseEvidence,
      ].join(' '));
    }
    $('#all-tab span').textContent = papers.length;
    $('#burmese-tab span').textContent = papers.filter(paper => paper.burmeseKind).length;

    const facets = new Map();
    for (const rank of ['', ...ranks]) {
      const button = document.createElement('button');
      button.className = 'facet';
      button.type = 'button';
      button.textContent = rank || '全部优先级';
      button.addEventListener('click', () => {
        priority = rank;
        render();
      });
      facets.set(rank, button);
      $('#priority-list').append(button);
    }

    function options(select, values, label, shortLabels = {}) {
      select.replaceChildren(new Option(label, ''));
      for (const value of new Set(values.filter(Boolean))) {
        select.add(new Option(shortLabels[value] ?? value, value));
      }
    }

    function clearFilters() {
      form.reset();
      priority = '';
      selected = '';
    }

    function syncScope() {
      burmese = location.hash === '#burmese';
      const active = burmese ? '#burmese-tab' : '#all-tab';
      for (const tab of document.querySelectorAll('.views .view')) tab.removeAttribute('aria-current');
      $(active).setAttribute('aria-current', 'page');
      scope = burmese ? papers.filter(paper => paper.burmeseKind) : papers;
      $('#burmese-note').hidden = !burmese;
      $('#evidence-field').hidden = !burmese;
      options(topic, scope.map(paper => paper.group), '全部专题');
      options(evidence, scope.map(paper => paper.burmeseKind), '全部证据', {
        '真实语音翻译': '真实语音',
        '合成语音辅助文本翻译': '合成语音辅助',
        '缅语文本评测': '文本评测',
      });
      clearFilters();
      render();
    }

    function makeLink(href, label) {
      const link = document.createElement('a');
      link.href = href;
      link.textContent = label;
      link.target = '_blank';
      link.rel = 'noopener';
      return link;
    }

    function readingPanel(paper) {
      const pane = $('#reading-template').content.firstElementChild.cloneNode(true);
      pane.querySelector('h2').textContent = paper.title;
      pane.querySelector('.reading-meta').textContent = [
        paper.id, paper.year, paper.venue, paper.group, paper.priority,
      ].filter(Boolean).join(' · ');
      const links = pane.querySelector('.reference-links');
      if (paper.note) {
        if (paper.pdf) links.append(makeLink(paper.pdf, '本地 PDF'));
        else links.append(document.createTextNode('本地暂无 PDF '));
        links.append(makeLink(paper.note, '阅读笔记源文件'));
      }
      if (paper.source) links.append(makeLink(paper.source, '原文页面'));
      if (paper.project) links.append(makeLink(paper.project, '代码或项目'));
      if (burmese && paper.burmeseEvidence) {
        const note = pane.querySelector('.evidence');
        note.hidden = false;
        note.querySelector('h3').textContent = paper.burmeseKind;
        note.querySelector('p').textContent = paper.burmeseEvidence;
      }
      for (const field of pane.querySelectorAll('[data-field]')) field.textContent = paper[field.dataset.field];
      return pane;
    }

    function record(paper) {
      const row = $('#paper-template').content.firstElementChild.cloneNode(true);
      const button = row.querySelector('button');
      button.dataset.id = paper.id;
      button.setAttribute('aria-controls', 'reading-pane');
      button.setAttribute('aria-current', String(selected === paper.id));
      if (narrow.matches) button.setAttribute('aria-expanded', String(selected === paper.id));
      row.querySelector('.record-number').textContent = paper.id;
      row.querySelector('.record-title').textContent = paper.title;
      row.querySelector('.record-meta').textContent = [
        paper.year, paper.venue, burmese ? paper.burmeseKind : paper.priority,
      ].filter(Boolean).join(' · ');
      button.addEventListener('click', () => {
        selected = narrow.matches && selected === paper.id ? '' : paper.id;
        render();
        results.querySelector('button[data-id="' + paper.id + '"]').focus({preventScroll: true});
      });
      if (narrow.matches && selected === paper.id) row.append(readingPanel(paper));
      return row;
    }

    const compareId = (a, b) => Number(a.id.slice(1)) - Number(b.id.slice(1));
    const comparators = {
      id: compareId,
      priority: (a, b) => ranks.indexOf(a.priority) - ranks.indexOf(b.priority) || compareId(a, b),
      year: (a, b) => Number(b.year) - Number(a.year) || compareId(a, b),
    };

    function render() {
      const terms = normalize(query.value.trim()).split(/\s+/).filter(Boolean);
      const available = scope.filter(paper =>
        (!topic.value || paper.group === topic.value) &&
        (!evidence.value || paper.burmeseKind === evidence.value) &&
        terms.every(term => {
          if (!field.value) return paper.searchText.includes(term);
          const value = field.value === 'result' ? [paper.result, paper.burmeseEvidence].join(' ') : paper[field.value];
          return normalize(value).includes(term);
        })
      );
      const filtered = available.filter(paper => !priority || paper.priority === priority).sort(comparators[sort.value]);
      for (const [rank, button] of facets) {
        const count = rank ? available.filter(paper => paper.priority === rank).length : available.length;
        button.setAttribute('aria-pressed', String(rank === priority));
        button.hidden = Boolean(rank && rank !== priority && count === 0);
        button.textContent = rank ? rank + ' ' + count : '全部优先级';
      }
      status.textContent = '显示 ' + filtered.length + ' / ' + scope.length + ' 篇';
      reset.hidden = !(terms.length || field.value || topic.value || evidence.value || priority || sort.value !== 'priority');

      if (!filtered.some(paper => paper.id === selected)) selected = narrow.matches ? '' : (filtered[0]?.id ?? '');
      const resolved = filtered.find(paper => paper.id === selected);
      host.replaceChildren();
      if (filtered.length) {
        results.replaceChildren(...filtered.map(record));
      } else {
        const empty = document.createElement('li');
        empty.className = 'empty';
        empty.textContent = '没有匹配的论文。试试别的关键词或清除筛选。';
        results.replaceChildren(empty);
      }
      host.hidden = narrow.matches || !resolved;
      if (!host.hidden) host.append(readingPanel(resolved));
    }

    form.addEventListener('submit', event => event.preventDefault());
    query.addEventListener('input', render);
    for (const control of [field, topic, evidence, sort]) control.addEventListener('change', render);
    reset.addEventListener('click', () => {
      clearFilters();
      render();
      query.focus();
    });
    narrow.addEventListener('change', () => {
      if (narrow.matches) selected = '';
      render();
    });
    window.addEventListener('hashchange', syncScope);
    syncScope();
