(() => {
  const root = document.querySelector('#referrers');
  if (!root) return;
  const list = root.querySelector('#ref-rows');
  const entries = Array.from(list.rows, node => {
    const [start, , end] = node.dataset.values.split(' ').map(Number);
    const loss = end - start;
    return {node, name: node.cells[0].textContent.toLowerCase(), start,
      percent: loss / start, loss, growth: -loss, volume: -start};
  });
  const search = root.querySelector('#ref-search');
  const minimum = root.querySelector('#ref-min');
  const order = root.querySelector('#ref-order');
  const region = root.querySelector('.ref-grid');
  function update() {
    const term = search.value.trim().toLowerCase();
    const key = order.value;
    let shown = 0;
    for (const r of entries.sort((a,b) => a[key]-b[key] || a.name.localeCompare(b.name))) {
      r.node.hidden = r.start < Number(minimum.value) || !r.name.includes(term);
      if (!r.node.hidden) shown++;
      list.append(r.node);
    }
    region.scrollTop = 0;
    root.querySelector('#ref-count').textContent = shown ? shown + ' of ' + entries.length + ' domains' : 'No matches. Try a shorter name or lower minimum.';
  }
  root.querySelector('.ref-controls').hidden = false;
  minimum.addEventListener('change',update);
  order.addEventListener('change',update);
  search.addEventListener('input',update);
  update();
})();
