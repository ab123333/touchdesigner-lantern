(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const sheets = book.chapters.flatMap((ch, section) =>
    ch.plates.map(([id, caption, title, detail, marker, note, pair], order) =>
      ({id, caption, title, detail, marker, note, pair, section, order})));
  const path = (id, old = false) => 'tidehall/' + (old ? 'old-' : '') + id + '.png';
  const two = i => String(i).padStart(2, '0');
  let index = -1, active = -1, comparing = false, wantCompare = false;
  const selected = [], nav = $('chapters'), strip = $('strip'), screen = $('canvas');
  const theatre = $('theatre'), video = $('video');
  const img = $('after'), old = $('before'), slider = $('slider');
  const button = (text, fn) => {
    const el = document.createElement('button');
    el.type = 'button';
    el.textContent = text;
    el.addEventListener('click', fn);
    return el;
  };
  const highlight = (el, yes) => yes ? el.setAttribute('aria-current','true') : el.removeAttribute('aria-current');
  const showPart = () => {
    screen.style.setProperty('--cut', slider.value + '%');
    slider.setAttribute('aria-valuetext', '调整前占 ' + slider.value + '%');
  };
  function comparison(enabled) {
    const item = sheets[index];
    comparing = !!item.pair && enabled;
    if (comparing) old.src = path(item.id,true);
    $('compare').hidden = !item.pair;
    $('compare').setAttribute('aria-pressed',String(comparing));
    $('compare').lastElementChild.textContent = comparing ? '只看本版' : '同机位对照';
    [old,slider,$('rule'),$('labels')].forEach(el => el.hidden = !comparing);
    showPart();
  }
  function toggleComparison() {
    if (!sheets[index].pair) return;
    wantCompare = !comparing;
    comparison(wantCompare);
  }
  function zoom(on) {
    const enable = on === undefined ? !document.body.classList.contains('zoomed') : on;
    document.body.classList.toggle('zoomed',enable);
    for (const el of document.querySelectorAll('header,aside,footer,.collection')) el.inert = enable;
    $('zoom').lastElementChild.textContent = enable ? '收起' : '放大';
    $('zoom').setAttribute('aria-pressed',String(enable));
    $('zoom').focus({preventScroll:true});
  }
  function show(i, push=true) {
    index = (i + sheets.length) % sheets.length;
    const item = sheets[index], ch = book.chapters[item.section];
    const page = path(item.id);
    if (push && location.hash !== '#'+item.id) history.replaceState(null,'','#'+item.id);
    document.title = item.title + ' · 暮雨海岸';
    $('problem').hidden = true;
    img.fetchPriority = 'high';
    img.src = page;
    img.alt = ch.name + ' · ' + item.title;
    $('title').textContent = item.title;
    $('detail').textContent = item.detail;
    $('marker').textContent = item.marker;
    $('tip').textContent = item.note;
    $('chapter').textContent = ch.label;
    $('counter').textContent = two(item.order+1) + ' / ' + two(ch.plates.length);
    $('number').textContent = two(index+1) + '　/　' + two(sheets.length);
    comparison(wantCompare);
    selected[item.section] = index;
    if (active !== item.section) {
      active = item.section;
      Array.from(nav.children).forEach((el,j) => highlight(el,j === active));
      strip.replaceChildren();
      for (const [offset,[id,cap,name]] of ch.plates.entries()) {
        const j = index - item.order + offset;
        const card = button(cap,() => show(j));
        card.title = name;
        const thumb = new Image();
        thumb.alt = '';
        thumb.src = path(id);
        thumb.decoding = 'async';
        thumb.loading = offset < 10 ? 'eager' : 'lazy';
        thumb.fetchPriority = 'low';
        card.prepend(thumb);
        strip.append(card);
      }
    }
    Array.from(strip.children).forEach((el,j) => highlight(el,j === item.order));
    const current = strip.children[item.order];
    const shift = current.getBoundingClientRect().left - strip.getBoundingClientRect().left;
    if (shift < 0 || shift + current.clientWidth > strip.clientWidth) {
      strip.scrollLeft += shift + current.clientWidth/2 - strip.clientWidth/2;
    }
  }
  const hash = () => {
    let n = sheets.findIndex(p => p.id === location.hash.slice(1));
    if (n < 0) n = 0;
    show(n,false);
  };
  book.chapters.forEach((ch,i) => {
    selected[i] = sheets.findIndex(p => p.section === i);
    nav.append(button(ch.name, () => show(selected[i])));
  });
  const films = [
    {button: $('filmTour'), src: 'tidehall.mp4', title: '逐帧取景 · 悬潮圣堂和三场首领战', cues: book.cues},
    {button: $('filmPlay'), src: 'playtime.mp4', title: '原速游玩 · 骑行、机关、响指点火和三场首领战',
     cues: [[0,'召马下坡'],[9,'转桥松索'],[18,'食星者'],[34,'摄政王'],[50,'响指点火'],[56,'铸钟人']]}
  ];
  let film = 0, activeCue = -1;
  function populateCues() {
    const bar = $('cues');
    bar.replaceChildren();
    bar.scrollLeft = 0;
    activeCue = -1;
    for (const [start,name] of films[film].cues) {
      const b = button(name,() => {
        video.currentTime = start;
        video.play().catch(() => {});
      });
      const t = document.createElement('time');
      t.textContent = two(Math.floor(start/60))+':'+two(Math.floor(start%60));
      b.prepend(t);
      bar.append(b);
    }
  }
  populateCues();
  films.forEach((movie,i) => {
    movie.button.onclick = () => {
      if (film === i && !video.error) return;
      film = i;
      video.pause();
      $('movieProblem').hidden = true;
      for (const entry of films) entry.button.setAttribute('aria-pressed',String(movie === entry));
      video.setAttribute('aria-label', movie.title);
      video.src = movie.src;
      populateCues();
      video.play().catch(() => {});
    };
  });
  video.addEventListener('error',() => { $('movieProblem').hidden = false; });
  video.addEventListener('timeupdate',() => {
    const i = films[film].cues.findLastIndex(cue => cue[0] <= video.currentTime+.02);
    if (activeCue === i) return;
    activeCue = i;
    const bar = $('cues');
    Array.from(bar.children).forEach((el,n) => highlight(el,n === i));
    if (bar.children[i]) {
      const active = bar.children[i].getBoundingClientRect(), bounds = bar.getBoundingClientRect();
      if (active.right > bounds.right - 6 || active.left < bounds.left + 6)
        bar.scrollLeft += active.left - bounds.left + (active.width - bounds.width) / 2;
    }
  });
  $('film').onclick = () => {
    theatre.showModal();
    activeCue = -1;
    video.play().catch(()=>{});
  };
  theatre.addEventListener('close', () => video.pause());
  theatre.addEventListener('click',event => {
    const r = theatre.getBoundingClientRect();
    if (event.target === theatre && (event.clientX<r.left || event.clientX>r.right ||
        event.clientY<r.top || event.clientY>r.bottom)) theatre.close();
  });
  window.addEventListener('hashchange',hash);
  window.addEventListener('keydown',e => {
    if (theatre.open || e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.key === 'Escape') {
      if (document.body.classList.contains('zoomed')) zoom(false);
      else if (comparing) toggleComparison();
      return;
    }
    if (e.target === slider && e.key.startsWith('Arrow')) return;
    if (e.key === 'ArrowLeft') show(index-1);
    else if (e.key === 'ArrowRight') show(index+1);
    else if (e.key.toLowerCase() === 'f' && !e.repeat) zoom();
    else if (e.key.toLowerCase() === 'd' && !e.repeat) toggleComparison();
    else return;
    e.preventDefault();
  });
  $('next').onclick = () => show(index+1);
  $('prev').onclick = () => show(index-1);
  $('zoom').onclick = () => zoom();
  $('compare').onclick = toggleComparison;
  slider.oninput = showPart;
  screen.addEventListener('click', () => { if (!comparing) zoom(); });
  let touchX = 0, touchY = 0;
  screen.addEventListener('touchstart',e => {
    touchX=e.touches[0].clientX;
    touchY=e.touches[0].clientY;
  },{passive:true});
  screen.addEventListener('touchend',e => {
    if (comparing) return;
    const dx=e.changedTouches[0].clientX-touchX, dy=e.changedTouches[0].clientY-touchY;
    if (Math.abs(dx)>52 && Math.abs(dx)>Math.abs(dy)*1.7) {
      e.preventDefault();
      show(index+(dx<0 ? 1 : -1));
    }
  },{passive:false});
  img.onerror = old.onerror = () => { $('problem').hidden = false; };
  hash();
})();
