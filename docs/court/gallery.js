(() => {
  "use strict";
  const byId = id => document.getElementById(id);
  const rail = byId("rail"), menu = byId("categories"), views = byId("views");
  const viewport = byId("viewport"), photo = byId("main"), early = byId("early");
  const wipe = byId("wipe"), comparison = byId("history"), compare = byId("compare");
  const zoom = byId("zoom"), scope = byId("scope"), modal = byId("cinema");
  const film = modal.querySelector("video");
  const number = n => String(n).padStart(2, "0");
  const clamp = (x, limit) => Math.max(-limit, Math.min(limit, x));
  const chapterOf = id => chapters.find(c => c.items.some(i => i.id === id));
  const selected = () => current.items[index];
  let current, index = 0, angle = 0, pan = null, drag = null;

  function text(id, value) {
    byId(id).textContent = value;
  }

  function button(container, label, action) {
    const b = document.createElement("button");
    b.textContent = label;
    b.addEventListener("click", action);
    container.appendChild(b);
    return b;
  }

  function highlight(container, test, attribute = "aria-current") {
    Array.from(container.children).forEach((el, i) => el.setAttribute(attribute, test(i)));
  }

  function revealEntry() {
    if (document.body.classList.contains("focus")) return;
    const a = rail.children[index].getBoundingClientRect();
    const b = rail.getBoundingClientRect();
    rail.scrollBy({
      left: Math.min(0, a.left - b.left) + Math.max(0, a.right - b.right),
      top: Math.min(0, a.top - b.top) + Math.max(0, a.bottom - b.bottom),
      behavior: "instant"
    });
  }

  function buildRail() {
    highlight(menu, i => chapters[i] === current);
    text("directory", current.directory);
    text("count", current.items.length + " 项");
    rail.replaceChildren();
    current.items.forEach((item, i) => {
      const entry = button(rail, "", () => choose(item.id));
      entry.className = "entry";
      const thumb = new Image();
      thumb.alt = "";
      thumb.loading = "lazy";
      thumb.src = item.thumb || item.photos[0][1];
      const meta = document.createElement("span");
      const title = document.createElement("b");
      title.textContent = item.title;
      const info = document.createElement("small");
      info.textContent = item.measure;
      meta.append(title, info);
      entry.append(thumb, meta);
    });
  }

  function renderPan() {
    if (!pan) {
      photo.style.transform = "";
      return;
    }
    const width = Math.min(viewport.clientWidth, viewport.clientHeight * 16 / 9);
    const height = width * 9 / 16;
    pan.x = clamp(pan.x, Math.max(0, width - viewport.clientWidth / 2));
    pan.y = clamp(pan.y, Math.max(0, height - viewport.clientHeight / 2));
    photo.style.transform = "translate(" + pan.x + "px," + pan.y + "px) scale(2)";
  }

  function setPan(point) {
    drag = null;
    pan = point;
    viewport.classList.toggle("magnified", !!pan);
    zoom.setAttribute("aria-pressed", !!pan);
    zoom.querySelector("span").textContent = pan ? "还原" : "放大";
    renderPan();
  }
  zoom.onclick = () => setPan(pan ? null : {x: 0, y: 0});
  viewport.ondblclick = e => {
    if (!comparison.hidden) return;
    const r = viewport.getBoundingClientRect();
    setPan(pan ? null : {x: r.left + r.width / 2 - e.clientX, y: r.top + r.height / 2 - e.clientY});
  };
  viewport.onpointerdown = e => {
    if (!pan || !e.isPrimary || e.button !== 0) return;
    viewport.setPointerCapture(e.pointerId);
    drag = {id: e.pointerId, x: e.clientX - pan.x, y: e.clientY - pan.y};
  };
  viewport.onpointermove = e => {
    if (!drag || drag.id !== e.pointerId) return;
    pan = {x: e.clientX - drag.x, y: e.clientY - drag.y};
    renderPan();
  };
  viewport.onlostpointercapture = () => { drag = null; };
  window.addEventListener("resize", () => { renderPan(); revealEntry(); });

  function focus(value) {
    document.body.classList.toggle("focus", value);
    scope.setAttribute("aria-label", value ? "退出全屏" : "全屏");
    scope.title = scope.getAttribute("aria-label") + "  F";
    scope.setAttribute("aria-pressed", value);
    renderPan();
    revealEntry();
    scope.focus({preventScroll: true});
  }
  scope.onclick = () => focus(!document.body.classList.contains("focus"));

  function loadImage(img, [label, path]) {
    byId("error").hidden = true;
    img.alt = selected().title + " · " + label;
    img.onerror = () => { byId("error").hidden = false; };
    img.src = path;
  }

  wipe.oninput = () => comparison.style.setProperty("--x", wipe.value + "%");
  function showCompare(enabled) {
    if (enabled && !selected().early) return;
    setPan(null);
    comparison.hidden = !enabled;
    zoom.hidden = enabled;
    compare.setAttribute("aria-pressed", enabled);
    const horse = selected().id === "bridle";
    const label = horse ? "马头对照" : "身形对照";
    wipe.setAttribute("aria-label", label + "分界线");
    compare.querySelector("span").textContent = enabled ? "退出对照" : label;
    if (enabled) {
      if (angle !== 0) showPhoto(0, true);
      loadImage(early, ["调整前", selected().early]);
      wipe.value = 50;
      wipe.oninput();
      wipe.focus({preventScroll: true});
    }
    const tip = horse
      ? "左右拖动分界线，看眼睑、鼻翼、下颌和额甲的变化。两边的镜头相对马头固定。"
      : "左右拖动分界线，对照同一机位的身形。每组镜头距离不同，实际身高请看上方标注。";
    text("caption", enabled ? tip : selected().note);
    text("source", enabled ? (horse ? "同机位 · 近景" : "同机位 · 站姿") : selected().photos[angle][2] || selected().source);
  }
  compare.onclick = () => showCompare(comparison.hidden);

  function showPhoto(n, keepCompare = false) {
    const photos = selected().photos;
    angle = (n + photos.length) % photos.length;
    if (!keepCompare) showCompare(false);
    loadImage(photo, photos[angle]);
    highlight(views, i => i === angle, "aria-pressed");
  }

  function choose(id) {
    const chapter = chapterOf(id) || chapters[0];
    if (current !== chapter) {
      current = chapter;
      buildRail();
    }
    index = Math.max(0, current.items.findIndex(item => item.id === id));
    const item = selected();
    highlight(rail, i => i === index);
    revealEntry();
    text("number", number(index + 1));
    text("name", item.title);
    text("measure", item.measure);
    compare.hidden = !item.early;
    byId("heights").hidden = item.id !== "company";
    views.replaceChildren();
    item.photos.forEach(([name], i) => button(views, name, () => showPhoto(i)));
    showPhoto(0);
    if (location.hash !== "#" + item.id) history.replaceState(null, "", "#" + item.id);
  }

  function move(n) {
    const items = current.items;
    const on = !comparison.hidden;
    choose(items[(index + n + items.length) % items.length].id);
    if (on) showCompare(true);
  }
  byId("prev").onclick = () => move(-1);
  byId("next").onclick = () => move(1);

  // Chapter markers are the first frame numbers in the 30 fps film.
  const scene = byId("scene");
  const marks = Array.from(scene.options, option => Number(option.value));
  const tracksOpenPicker = CSS.supports("selector(select:open)");
  scene.onchange = () => {
    film.currentTime = Number(scene.value) / 30;
    film.play().catch(() => {});
  };
  function syncChapter() {
    if (film.seeking || (tracksOpenPicker ? scene.matches(":open") : document.activeElement === scene)) return;
    const frame = Math.floor(film.currentTime * 30 + .001);
    const next = marks.findIndex(mark => mark > frame);
    scene.selectedIndex = (next < 0 ? marks.length : next) - 1;
  }
  film.addEventListener("timeupdate", syncChapter);
  film.addEventListener("seeked", syncChapter);
  scene.addEventListener("blur", syncChapter);

  byId("watch").onclick = e => {
    if (!modal.showModal || e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault();
    modal.showModal();
    byId("close").focus({preventScroll: true});
    if (film.ended) film.currentTime = 0;
    syncChapter();
    film.play().catch(() => {});
  };
  modal.onclose = () => film.pause();
  byId("close").onclick = () => modal.close();
  document.addEventListener("keydown", e => {
    if (modal.open || e.ctrlKey || e.altKey || e.metaKey) return;
    const key = e.key.toLowerCase();
    if (e.target === wipe && ["arrowleft", "arrowright", "home", "end"].includes(key)) return;
    switch (key) {
      case "arrowdown": move(1); break;
      case "arrowup": move(-1); break;
      case "arrowleft": showPhoto(angle - 1); break;
      case "arrowright": showPhoto(angle + 1); break;
      case "escape":
        if (pan) setPan(null);
        else if (!comparison.hidden) showCompare(false);
        else if (document.body.classList.contains("focus")) focus(false);
        else return;
        break;
      case "f": scope.click(); break;
      default: return;
    }
    e.preventDefault();
  });

  for (const chapter of chapters) button(menu, chapter.name, () => choose(chapter.items[0].id));
  const openLink = () => choose(location.hash.slice(1));
  window.addEventListener("hashchange", openLink);
  openLink();
})();
