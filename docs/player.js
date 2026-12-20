(() => {
  "use strict";

  const byId = id => document.getElementById(id);
  const hero = byId("listen");
  const audio = byId("audio");
  const play = byId("play");
  const position = byId("position");
  const volume = byId("volume");
  const mute = byId("mute");
  const full = byId("full");
  const list = byId("list");
  const rows = [...list.querySelectorAll(".row")];
  const art = hero.querySelector(".art");
  const zh = document.documentElement.lang.startsWith("zh");
  const tr = (cn, en) => zh ? cn : en;
  const label = (el, text) => {
    el.setAttribute("aria-label", text);
    el.title = text;
  };
  const time = sec => "0:" + String(Math.floor(sec)).padStart(2, "0");
  const source = key => "media/" + key;
  const paint = slider => slider.style.setProperty("--pct", 100 * slider.value / slider.max + "%");
  const message = text => { byId("message").textContent = text; };
  let scene = 0;
  let request = 0;
  let visual = 0;
  let pendingSeek = null;
  let loadingTimer;
  let pendingArtwork;
  const buffering = tr("正在载入试听…", "Loading preview…");

  function clearWait() {
    clearTimeout(loadingTimer);
    play.removeAttribute("aria-busy");
    if (byId("message").textContent === buffering) message("");
  }

  function waitForAudio() {
    clearTimeout(loadingTimer);
    loadingTimer = setTimeout(() => {
      if (!audio.paused && !audio.error && audio.readyState < 3) {
        play.setAttribute("aria-busy", "true");
        message(buffering);
      }
    }, 650);
  }

  function timer(value) {
    position.value = value;
    byId("time").textContent = time(value);
    position.setAttribute("aria-valuetext", time(value) + " / " + byId("length").textContent);
    paint(position);
  }

  function updatePlay() {
    const on = !audio.paused && !audio.error;
    play.classList.toggle("playing", on);
    label(play, on ? tr("暂停", "Pause") : tr("播放试听", "Play preview"));
  }

  function fail() {
    clearWait();
    updatePlay();
    label(play, tr("重新加载试听", "Retry preview"));
    message(tr("试听加载失败，检查网络后点播放重试。", "Couldn’t load audio. Check your connection and press play to retry."));
  }

  function start() {
    const id = ++request;
    clearWait();
    message("");
    if (audio.error) audio.load();
    audio.play().catch(err => {
      if (id === request && err.name !== "AbortError") fail();
    });
  }

  function togglePlay() {
    if (audio.paused || audio.error) start();
    else {
      request++;
      audio.pause();
    }
  }

  function showArtwork(key) {
    const id = ++visual;
    if (pendingArtwork) {
      pendingArtwork.onload = pendingArtwork.onerror = null;
      pendingArtwork.removeAttribute("src");
      pendingArtwork.remove();
    }
    const picture = document.createElement("picture");
    const portrait = document.createElement("source");
    const img = new Image();
    pendingArtwork = img;
    portrait.media = "(max-aspect-ratio: 6/5)";
    portrait.srcset = source(key + "-tall.webp");
    picture.append(portrait, img);
    img.alt = "";
    img.fetchPriority = "high";
    img.onload = () => {
      if (id !== visual || picture.isConnected) return;
      pendingArtwork = null;
      const old = art.lastElementChild;
      art.replaceChildren(old, picture);
      const done = () => old.remove();
      picture.addEventListener("animationend", done, { once: true });
      setTimeout(done, 750);
    };
    img.onerror = () => {
      if (id !== visual || audio.error) return;
      pendingArtwork = null;
      if (!img.src.endsWith("-thumb.webp")) {
        portrait.remove();
        img.src = source(key + "-thumb.webp");
      } else {
        message(tr("背景加载失败，仍可继续试听。", "Artwork unavailable. You can still listen."));
      }
    };
    img.src = source(key + ".webp");
  }

  function choose(index, listen = false) {
    const row = rows[index];
    if (!row) return;
    if (index !== scene) {
      const resume = listen || !audio.paused;
      const key = row.dataset.scene;
      request++;
      clearWait();
      pendingSeek = null;
      rows[scene].setAttribute("aria-pressed", "false");
      row.setAttribute("aria-pressed", "true");
      scene = index;
      hero.dataset.scene = key;
      byId("song").textContent = row.querySelector("b").textContent;
      byId("details").textContent = row.querySelector("small").textContent;
      byId("mark").replaceChildren(row.querySelector("svg").cloneNode(true));
      byId("length").textContent = row.querySelector(".duration").textContent;
      position.max = byId("length").textContent.split(":")[1];
      timer(0);
      message("");
      showArtwork(key);
      audio.src = source(key + ".mp3");
      if (resume) start();
      else updatePlay();
    } else if (listen) start();
  }

  byId("open-list").onclick = () => {
    list.showModal();
    rows[scene].focus({ preventScroll: true });
    rows[scene].scrollIntoView({ block: "nearest", behavior: "instant" });
  };
  byId("close").onclick = () => list.close();
  list.onclick = e => {
    if (e.target !== list) return;
    const r = list.getBoundingClientRect();
    if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) list.close();
  };
  rows.forEach((row, index) => {
    row.onclick = () => { list.close(); choose(index, true); };
  });
  document.querySelectorAll("[data-demo]").forEach(el => {
    el.onclick = () => choose(rows.findIndex(row => row.dataset.scene === el.dataset.demo), true);
  });
  byId("prev").onclick = () => choose((scene + rows.length - 1) % rows.length);
  byId("next").onclick = () => choose((scene + 1) % rows.length);
  play.onclick = togglePlay;
  audio.addEventListener("play", updatePlay);
  audio.addEventListener("pause", () => { clearWait(); updatePlay(); });
  audio.addEventListener("waiting", waitForAudio);
  audio.addEventListener("playing", () => { clearWait(); updatePlay(); });
  audio.addEventListener("error", fail);
  audio.addEventListener("timeupdate", () => {
    if (pendingSeek === null) timer(audio.currentTime);
  });
  audio.addEventListener("loadedmetadata", () => {
    if (pendingSeek !== null) {
      audio.currentTime = pendingSeek;
      pendingSeek = null;
    }
  });
  position.oninput = () => {
    const sec = Math.min(+position.max - .02, +position.value);
    if (audio.readyState) {
      pendingSeek = null;
      audio.currentTime = sec;
    } else {
      // A paused, unplayed clip needs metadata. Reloading during play() cancels it.
      if (audio.paused && pendingSeek === null) audio.load();
      pendingSeek = sec;
    }
    timer(sec);
  };

  function updateVolume() {
    const silent = audio.muted || !audio.volume;
    mute.classList.toggle("muted", silent);
    label(mute, silent ? tr("取消静音", "Unmute") : tr("静音", "Mute"));
    volume.value = silent ? 0 : Math.round(audio.volume * 100);
    paint(volume);
  }
  mute.onclick = () => {
    if (!audio.volume) {
      audio.volume = .65;
      audio.muted = false;
    } else audio.muted = !audio.muted;
    updateVolume();
  };
  volume.oninput = () => {
    audio.volume = +volume.value / 100;
    audio.muted = false;
    updateVolume();
  };
  audio.onvolumechange = updateVolume;
  try { audio.volume = +volume.value / 100; } catch { volume.hidden = true; }
  if (audio.volume === 1) volume.hidden = true;
  updateVolume();

  // One idle timer in fullscreen. No animation loop runs behind the artwork.
  let hideTimer;
  function wake() {
    clearTimeout(hideTimer);
    hero.classList.remove("quiet");
    if (full.classList.contains("on") && !audio.paused && !list.open) {
      hideTimer = setTimeout(() => {
        if (!hero.querySelector(":active") && !audio.paused && !list.open) {
          hero.classList.add("quiet");
        }
      }, 4200);
    }
  }
  for (const event of ["pointermove", "pointerup", "focusin", "keydown"]) {
    hero.addEventListener(event, wake, {passive: true});
  }
  audio.addEventListener("playing", wake);
  audio.addEventListener("pause", wake);
  list.addEventListener("close", wake);
  function updateFull() {
    const on = document.fullscreenElement === hero || hero.classList.contains("immersed");
    full.classList.toggle("on", on);
    wake();
    label(full, on ? tr("退出全屏", "Exit fullscreen") : tr("全屏", "Enter fullscreen"));
  }
  document.addEventListener("fullscreenchange", updateFull);
  let covered = [];
  function setImmersed(on) {
    hero.classList.toggle("immersed", on);
    if (on) {
      covered = [...hero.parentElement.children].filter(el => el !== hero && !el.inert);
      full.focus({ preventScroll: true });
    }
    for (const el of covered) el.inert = on;
    if (!on) covered = [];
    updateFull();
  }
  hero.querySelector('a[href="#soundtracks"]').onclick = async event => {
    if (document.fullscreenElement !== hero && !hero.classList.contains("immersed")) return;
    event.preventDefault();
    if (document.fullscreenElement === hero) await document.exitFullscreen();
    setImmersed(false);
    location.hash = "soundtracks";
  };
  full.onclick = async () => {
    if (document.fullscreenElement === hero) return document.exitFullscreen();
    if (!hero.classList.contains("immersed") && document.fullscreenEnabled) {
      try { await hero.requestFullscreen(); return; } catch { /* use the window */ }
    }
    setImmersed(!hero.classList.contains("immersed"));
  };
  document.addEventListener("keydown", e => {
    if (e.metaKey || e.ctrlKey || e.altKey || list.open || e.defaultPrevented) return;
    if (e.key === "Escape" && hero.classList.contains("immersed")) {
      setImmersed(false);
      full.focus({ preventScroll: true });
      return;
    }
    if (e.target.closest("input,button,a,summary") || hero.getBoundingClientRect().bottom < innerHeight / 2) return;
    if (e.code === "Space" && !e.repeat) { e.preventDefault(); togglePlay(); }
    if (e.key === "ArrowRight") byId("next").click();
    if (e.key === "ArrowLeft") byId("prev").click();
  });
  timer(0);
  audio.controls = false;
  // Only accept names from the page's own list. A link never starts playback.
  const initial = new URLSearchParams(location.search).get("scene");
  if (initial) choose(rows.findIndex(row => row.dataset.scene === initial));
  document.documentElement.classList.add("ready");
})();
