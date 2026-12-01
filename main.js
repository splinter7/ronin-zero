(() => {
  "use strict";

  const root = document.documentElement;
  root.classList.add("js");
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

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

  const syncToggle = () => {
    const paused = heroVideo.paused;
    heroToggle.dataset.state = paused ? "paused" : "playing";
    heroToggleLabel.textContent = paused ? "Play background video" : "Pause background video";
  };

  const playHero = () => {
    if (userPaused || !heroVisible) return;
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

  /* ---------- Dialog helpers ---------- */
  let lastTrigger = null;

  const openDialog = (dialog, trigger) => {
    lastTrigger = trigger || document.activeElement;
    dialog.showModal();
    document.body.classList.add("is-locked");
  };

  const onDialogClose = (dialog, after) => {
    dialog.addEventListener("close", () => {
      document.body.classList.remove("is-locked");
      after?.();
      // A trigger inside the closed mobile menu is hidden; return focus to the toggle
      const target = lastTrigger && lastTrigger.checkVisibility?.({ visibilityProperty: true }) === false ? toggle : lastTrigger;
      target?.focus?.();
    });
    // Click on the backdrop (the dialog element itself) closes it
    dialog.addEventListener("click", (event) => {
      if (event.target === dialog) dialog.close();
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

  trailer.querySelector("[data-trailer-close]").addEventListener("click", () => trailer.close());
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

  const show = (next) => {
    index = (next + scenes.length) % scenes.length;
    const scene = scenes[index];
    lbImg.src = scene.src;
    lbImg.alt = scene.alt;
    lbCaption.textContent = scene.caption;
    lbCount.textContent = `${index + 1} of ${scenes.length}`;
  };

  tiles.forEach((tile) => {
    tile.addEventListener("click", () => {
      show(Number(tile.dataset.index));
      openDialog(lightbox, tile);
      lightbox.querySelector("[data-lightbox-close]").focus();
    });
  });

  lightbox.querySelector("[data-lightbox-prev]").addEventListener("click", () => show(index - 1));
  lightbox.querySelector("[data-lightbox-next]").addEventListener("click", () => show(index + 1));
  lightbox.querySelector("[data-lightbox-close]").addEventListener("click", () => lightbox.close());
  lightbox.addEventListener("keydown", (event) => {
    if (event.key === "ArrowLeft") { event.preventDefault(); show(index - 1); }
    if (event.key === "ArrowRight") { event.preventDefault(); show(index + 1); }
  });
  lightbox.querySelector(".lightbox__figure").addEventListener("click", (event) => event.stopPropagation());
  onDialogClose(lightbox);

  // Swipe between scenes on touch screens
  let touchX = null;
  lightbox.addEventListener("touchstart", (event) => { touchX = event.touches[0].clientX; }, { passive: true });
  lightbox.addEventListener("touchend", (event) => {
    if (touchX === null) return;
    const dx = event.changedTouches[0].clientX - touchX;
    if (Math.abs(dx) > 50) show(index + (dx < 0 ? 1 : -1));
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
