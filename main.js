(() => {
  "use strict";

  const root = document.documentElement;
  root.classList.add("js");
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

  /* ---------- Preloader ---------- */
  // Real progress, not a timer: each milestone the hero needs moves the bar.
  // The counter eases toward the true value and never runs ahead of it.
  // Capped at 5s so a slow video never holds the page hostage.
  (() => {
    const preloader = document.querySelector("[data-preloader]");
    const reveal = () => {
      root.classList.remove("is-loading");
      root.classList.add("is-ready"); // starts the hero intro (styles.css)
    };
    if (!preloader) { reveal(); return; }

    // Reduced motion: no loader, no intro; show the page at once.
    if (reduceMotion.matches) { preloader.remove(); reveal(); return; }

    const fill = preloader.querySelector("[data-preloader-fill]");
    const count = preloader.querySelector("[data-preloader-count]");
    // Everything behind the loader, including the skip link, is out of reach until it lifts
    const regions = document.querySelectorAll(".skip-link, header, main, footer");
    regions.forEach((el) => { el.inert = true; });
    document.body.classList.add("is-preloading");

    const video = document.querySelector("[data-hero-video]");
    const saveData = navigator.connection && navigator.connection.saveData;
    const settle = (target, events) => new Promise((resolve) => {
      events.forEach((name) => target.addEventListener(name, resolve, { once: true }));
    });

    const milestones = [
      document.fonts ? document.fonts.ready : Promise.resolve(),
      new Promise((resolve) => {
        const poster = new Image();
        poster.onload = poster.onerror = resolve;
        poster.src = video.getAttribute("poster");
      }),
      // The loop only loads when it will autoplay (see the hero video block)
      saveData || video.readyState >= 3
        ? Promise.resolve()
        : Promise.race([settle(video, ["canplay", "error"]), settle(video.querySelector("source:last-of-type"), ["error"])]),
      document.readyState === "complete" ? Promise.resolve() : settle(window, ["load"]),
    ];

    let done = 0;
    let target = 0;
    let shown = 0;
    let finished = false;
    const started = performance.now();
    milestones.forEach((p) => p.then(() => { done += 1; target = done / milestones.length; }));
    const cap = setTimeout(() => { target = 1; }, 5000);

    const finish = (instant) => {
      finished = true;
      clearTimeout(cap);
      regions.forEach((el) => { el.inert = false; });
      document.body.classList.remove("is-preloading");
      preloader.setAttribute("aria-valuenow", "100");
      preloader.classList.add("is-done");
      reveal();
      setTimeout(() => preloader.remove(), instant ? 0 : 700);
    };

    const tick = () => {
      if (finished) return;
      // Everything was cached: skip the count-up entirely.
      if (target === 1 && performance.now() - started < 200) { finish(true); return; }
      shown += Math.max((target - shown) * 0.16, target > shown ? 0.004 : 0);
      shown = Math.min(shown, target);
      const pct = Math.round(shown * 100);
      fill.style.transform = `scaleX(${shown})`;
      count.textContent = String(pct).padStart(3, "0");
      // Screen readers get 10% steps, not a value change every frame
      const step = Math.floor(pct / 10) * 10;
      if (String(step) !== preloader.getAttribute("aria-valuenow")) preloader.setAttribute("aria-valuenow", String(step));
      if (shown >= 1) { setTimeout(() => finish(false), 180); return; }
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  })();

  /* ---------- Nav: solid on scroll ---------- */
  const nav = document.querySelector("[data-nav]");
  const setNavState = () => nav.classList.toggle("is-solid", window.scrollY > 40);
  setNavState();

  /* ---------- Nav: mobile menu ---------- */
  const toggle = document.querySelector("[data-nav-toggle]");
  const toggleLabel = document.querySelector("[data-nav-toggle-label]");
  const menu = document.getElementById("site-menu");
  const mobileQuery = window.matchMedia("(max-width: 860px)");

  const setMenu = (open, { focusToggle = false } = {}) => {
    nav.classList.toggle("is-open", open);
    toggle.setAttribute("aria-expanded", String(open));
    toggleLabel.textContent = open ? "Close menu" : "Open menu";
    document.body.classList.toggle("is-locked", open);
    if (open) {
      menu.querySelector("a, button")?.focus();
    } else if (focusToggle) {
      toggle.focus();
    }
  };

  toggle.addEventListener("click", () => setMenu(toggle.getAttribute("aria-expanded") !== "true"));

  // Close the menu on link clicks. Capture phase, so it runs before a trailer
  // button opens its dialog and the dialog's scroll lock is not undone.
  menu.addEventListener("click", (event) => {
    if (event.target.closest("a, button") && nav.classList.contains("is-open")) setMenu(false);
  }, true);

  // The logo links back to the top, so it closes the menu too
  nav.querySelector(".nav__brand").addEventListener("click", () => {
    if (nav.classList.contains("is-open")) setMenu(false);
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && nav.classList.contains("is-open")) setMenu(false, { focusToggle: true });
  });

  // Keep focus inside the open mobile menu
  nav.addEventListener("keydown", (event) => {
    if (event.key !== "Tab" || !nav.classList.contains("is-open")) return;
    const items = [toggle, ...menu.querySelectorAll("a, button")];
    const first = items[0];
    const last = items[items.length - 1];
    if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
    else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
  });

  mobileQuery.addEventListener("change", (event) => {
    if (!event.matches && nav.classList.contains("is-open")) setMenu(false);
  });

  /* ---------- Nav: current section ---------- */
  const navLinks = [...document.querySelectorAll("[data-navlink]")];
  const sections = navLinks
    .map((link) => document.querySelector(link.getAttribute("href")))
    .filter(Boolean);

  const setCurrent = (id) => {
    navLinks.forEach((link) => {
      if (link.getAttribute("href") === `#${id}`) link.setAttribute("aria-current", "true");
      else link.removeAttribute("aria-current");
    });
  };

  // On desktop, links to #story (the nav link and the hero button) center the
  // story content in the space under the nav instead of pinning its heading
  // to the top. The gap under the nav never drops below --s6, so a tall
  // story still lands as before.
  const storyGrid = document.querySelector(".story__grid");
  if (storyGrid) document.querySelectorAll('a[href="#story"]').forEach((storyLink) => {
    storyLink.addEventListener("click", (event) => {
      if (mobileQuery.matches) return;
      event.preventDefault();
      const navH = nav.getBoundingClientRect().height;
      const minGap = 64; // --s6
      const box = storyGrid.getBoundingClientRect();
      const room = window.innerHeight - navH;
      const gap = Math.max(minGap, (room - box.height) / 2);
      const top = window.scrollY + box.top - navH - gap;
      if (location.hash !== "#story") history.pushState(null, "", "#story");
      window.scrollTo({ top, behavior: reduceMotion.matches ? "auto" : "smooth" });
    });
  });

  const updateCurrent = () => {
    const probe = window.innerHeight * 0.35;
    const tops = sections.map((section) => section.getBoundingClientRect().top);
    const atBottom = window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2;
    let current = "";
    tops.forEach((top, i) => { if (top <= probe) current = sections[i].id; });
    // At the very bottom, the footer is current even if it is short
    if (atBottom) current = sections[sections.length - 1].id;
    setCurrent(current);
  };

  /* ---------- Hero background video ---------- */
  // Starts only when motion is welcome and the visitor is not saving data.
  // The poster frame stands in otherwise. Pauses off-screen; the button gives
  // visitors control over a loop that would otherwise run forever.
  const heroVideo = document.querySelector("[data-hero-video]");
  const heroToggle = document.querySelector("[data-hero-toggle]");
  const heroToggleLabel = heroToggle.querySelector(".visually-hidden");
  const saveData = navigator.connection && navigator.connection.saveData;
  let userPaused = false;
  let heroVisible = true;
  let heroCovered = false; // a dialog is open over the hero

  const syncToggle = () => {
    const paused = heroVideo.paused;
    heroToggle.dataset.state = paused ? "paused" : "playing";
    heroToggleLabel.textContent = paused ? "Play background video" : "Pause background video";
  };

  const playHero = () => {
    if (userPaused || !heroVisible || heroCovered) return;
    heroVideo.play().then(syncToggle).catch(() => { /* Autoplay blocked: the poster frame stays. */ });
  };

  if (!saveData) {
    heroToggle.hidden = false;
    // Reduced motion: start paused on the poster and fetch nothing until the visitor presses play
    if (reduceMotion.matches) userPaused = true;
    else heroVideo.preload = "auto";
    syncToggle();
    playHero();

    heroToggle.addEventListener("click", () => {
      userPaused = !heroVideo.paused;
      if (userPaused) heroVideo.pause();
      else heroVideo.play().catch(() => {});
    });
    heroVideo.addEventListener("play", syncToggle);
    heroVideo.addEventListener("pause", syncToggle);

    if ("IntersectionObserver" in window) {
      new IntersectionObserver(([entry]) => {
        heroVisible = entry.isIntersecting;
        if (heroVisible) playHero();
        else heroVideo.pause();
      }).observe(heroVideo);
    }
  }

  /* ---------- Hero parallax ---------- */
  const parallax = document.querySelector("[data-parallax]");
  const hero = document.querySelector(".hero");
  let heroHeight = hero.offsetHeight;
  window.addEventListener("resize", () => { heroHeight = hero.offsetHeight; }, { passive: true });
  const updateParallax = () => {
    if (reduceMotion.matches) return;
    const y = window.scrollY;
    if (y > heroHeight) return;
    parallax.style.transform = `translate3d(0, ${y * 0.25}px, 0)`;
  };

  let ticking = false;
  const onScroll = () => {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(() => {
      updateCurrent();   // reads layout, then sets attributes
      setNavState();
      updateParallax();
      ticking = false;
    });
  };
  window.addEventListener("scroll", onScroll, { passive: true });
  updateCurrent();

  // Nobody can see the loop behind an open dialog, so stop decoding it. On
  // slower devices it would otherwise compete with the trailer and the
  // dialog transitions.
  const coverHero = (covered) => {
    heroCovered = covered;
    if (saveData) return;
    if (covered) heroVideo.pause();
    else playHero();
  };

  /* ---------- Dialog helpers ---------- */
  let lastTrigger = null;

  const openDialog = (dialog, trigger) => {
    lastTrigger = trigger || document.activeElement;
    dialog.showModal();
    coverHero(true);
    document.body.classList.add("is-locked");
  };

  // Play the exit animation, then close. Escape, the close buttons and backdrop
  // clicks all come through here. Reduced motion closes at once.
  const closeDialog = (dialog) => {
    if (!dialog.open || dialog.classList.contains("is-closing")) return;
    if (reduceMotion.matches) { dialog.close(); return; }
    dialog.classList.add("is-closing");
    let done = false;
    const finish = () => {
      if (done) return;
      done = true;
      dialog.removeEventListener("animationend", onEnd);
      dialog.classList.remove("is-closing");
      dialog.close();
    };
    // The backdrop's animation also reports here; wait for the dialog's own
    const onEnd = (event) => { if (event.target === dialog && !event.pseudoElement) finish(); };
    dialog.addEventListener("animationend", onEnd);
    setTimeout(finish, 400); // fallback if animationend never fires
  };

  const onDialogClose = (dialog, after) => {
    // Escape: run the exit animation instead of the instant native close
    dialog.addEventListener("cancel", (event) => {
      event.preventDefault();
      closeDialog(dialog);
    });
    dialog.addEventListener("close", () => {
      document.body.classList.remove("is-locked");
      coverHero(false);
      after?.();
      // A trigger inside the closed mobile menu is hidden; return focus to the toggle
      const target = lastTrigger && lastTrigger.checkVisibility?.({ visibilityProperty: true }) === false ? toggle : lastTrigger;
      target?.focus?.();
    });
    // Click on the backdrop (the dialog element itself) closes it
    dialog.addEventListener("click", (event) => {
      if (event.target === dialog) closeDialog(dialog);
    });
  };

  /* ---------- Trailer ---------- */
  const trailer = document.querySelector("[data-trailer]");
  const video = trailer.querySelector("[data-trailer-video]");
  const sources = [...video.querySelectorAll("source")];

  document.querySelectorAll("[data-trailer-open]").forEach((button) => {
    button.addEventListener("click", () => {
      if (!video.dataset.loaded) {
        video.dataset.loaded = "true";
        video.poster = video.dataset.poster;
        sources.forEach((source) => { source.src = source.dataset.src; });
        video.load();
      }
      openDialog(trailer, button);
      if (!reduceMotion.matches) {
        video.play().catch(() => { /* Autoplay can be blocked; controls stay available. */ });
      }
    });
  });

  trailer.querySelector("[data-trailer-close]").addEventListener("click", () => closeDialog(trailer));
  onDialogClose(trailer, () => {
    video.pause();
    video.currentTime = 0;
  });

  /* ---------- Gallery + lightbox ---------- */
  const tiles = [...document.querySelectorAll("[data-gallery] .tile__btn")];
  const scenes = tiles.map((tile) => {
    const img = tile.querySelector("img");
    return { src: img.getAttribute("src"), alt: img.alt, caption: tile.querySelector(".tile__caption").textContent };
  });

  const lightbox = document.querySelector("[data-lightbox]");
  // The image is created on first open so the closed viewer requests nothing
  const lbImg = document.createElement("img");
  lightbox.querySelector("[data-lightbox-figure]").prepend(lbImg);
  const lbCaption = lightbox.querySelector("[data-lightbox-caption]");
  const lbCount = lightbox.querySelector("[data-lightbox-count]");
  let index = 0;

  // Moving between scenes: the old frame slides out a little, the new one is
  // decoded off-screen first, then slides in from the other side. The caption
  // and count update at once so the state is never behind the input.
  let swapToken = 0;
  const preloaded = new Set();
  const preload = (i) => {
    const { src } = scenes[(i + scenes.length) % scenes.length];
    if (preloaded.has(src)) return;
    preloaded.add(src);
    new Image().src = src;
  };

  const swapImage = async (scene, dir) => {
    const token = ++swapToken;
    const incoming = new Image();
    incoming.src = scene.src;
    const decoded = incoming.decode().catch(() => {});
    lbImg.getAnimations().forEach((a) => a.cancel());
    const out = lbImg.animate(
      [{ opacity: getComputedStyle(lbImg).opacity, transform: "none" },
       { opacity: 0, transform: `translateX(${-dir * 20}px)` }],
      { duration: 160, easing: "cubic-bezier(0.4, 0, 1, 1)", fill: "forwards" }
    );
    await Promise.all([out.finished.catch(() => {}), decoded]);
    if (token !== swapToken) return;
    lbImg.src = scene.src;
    lbImg.alt = scene.alt;
    lbImg.animate(
      [{ opacity: 0, transform: `translateX(${dir * 20}px)` }, { opacity: 1, transform: "none" }],
      { duration: 380, easing: "cubic-bezier(0.16, 1, 0.3, 1)" }
    );
    out.cancel();
  };

  const show = (next, dir = 0) => {
    index = (next + scenes.length) % scenes.length;
    const scene = scenes[index];
    lbCaption.textContent = scene.caption;
    lbCount.textContent = `${index + 1} of ${scenes.length}`;
    if (dir === 0 || reduceMotion.matches || !lightbox.open) {
      swapToken++;
      lbImg.getAnimations().forEach((a) => a.cancel());
      lbImg.src = scene.src;
      lbImg.alt = scene.alt;
    } else {
      swapImage(scene, dir);
    }
    preload(index + 1);
    preload(index - 1);
  };

  tiles.forEach((tile) => {
    tile.addEventListener("click", () => {
      show(Number(tile.dataset.index));
      openDialog(lightbox, tile);
      lightbox.querySelector("[data-lightbox-close]").focus();
    });
  });

  lightbox.querySelector("[data-lightbox-prev]").addEventListener("click", () => show(index - 1, -1));
  lightbox.querySelector("[data-lightbox-next]").addEventListener("click", () => show(index + 1, 1));
  lightbox.querySelector("[data-lightbox-close]").addEventListener("click", () => closeDialog(lightbox));
  lightbox.addEventListener("keydown", (event) => {
    if (event.key === "ArrowLeft") { event.preventDefault(); show(index - 1, -1); }
    if (event.key === "ArrowRight") { event.preventDefault(); show(index + 1, 1); }
  });
  lightbox.querySelector(".lightbox__figure").addEventListener("click", (event) => event.stopPropagation());
  onDialogClose(lightbox);

  // Swipe between scenes on touch screens
  let touchX = null;
  lightbox.addEventListener("touchstart", (event) => { touchX = event.touches[0].clientX; }, { passive: true });
  lightbox.addEventListener("touchend", (event) => {
    if (touchX === null) return;
    const dx = event.changedTouches[0].clientX - touchX;
    if (Math.abs(dx) > 50) show(index + (dx < 0 ? 1 : -1), dx < 0 ? 1 : -1);
    touchX = null;
  });

  /* ---------- Gallery reveal ---------- */
  const tileItems = document.querySelectorAll(".tile");
  if ("IntersectionObserver" in window && !reduceMotion.matches) {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        const delay = [...tileItems].indexOf(entry.target) * 70;
        entry.target.style.transitionDelay = `${delay}ms`;
        entry.target.classList.add("is-in");
        observer.unobserve(entry.target);
      });
    }, { threshold: 0.15 });
    tileItems.forEach((tile) => observer.observe(tile));
  } else {
    tileItems.forEach((tile) => tile.classList.add("is-in"));
  }
})();
