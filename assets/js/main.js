/* Xiaoyun Huang — portfolio interactions
   Vanilla JS, no dependencies. Everything is progressive: the page is
   full readable without JavaScript. */
(function () {
  'use strict';

  var doc = document.documentElement;
  doc.classList.add('js');

  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---- Theme toggle ---------------------------------------------------- */
  var THEME_KEY = 'xh-theme';
  var themeBtn = document.getElementById('theme-toggle');

  function currentTheme() {
    return doc.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
  }
  function labelThemeButton() {
    if (!themeBtn) return;
    var dark = currentTheme() === 'dark';
    themeBtn.setAttribute('aria-label', dark ? 'Switch to light theme' : 'Switch to dark theme');
    themeBtn.setAttribute('title', dark ? 'Switch to light theme' : 'Switch to dark theme');
  }
  if (themeBtn) {
    labelThemeButton();
    themeBtn.addEventListener('click', function () {
      var next = currentTheme() === 'dark' ? 'light' : 'dark';
      doc.setAttribute('data-theme', next);
      try { localStorage.setItem(THEME_KEY, next); } catch (e) { /* private mode */ }
      labelThemeButton();
    });
  }

  /* ---- Mobile navigation ----------------------------------------------- */
  var header = document.getElementById('site-header');
  var menuBtn = document.getElementById('menu-toggle');
  var nav = document.getElementById('site-nav');

  function setMenu(open) {
    if (!header || !menuBtn || !nav) return;
    header.classList.toggle('menu-open', open);
    menuBtn.setAttribute('aria-expanded', String(open));
    menuBtn.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  }
  if (menuBtn && nav && header) {
    menuBtn.addEventListener('click', function () {
      setMenu(!header.classList.contains('menu-open'));
    });
    nav.addEventListener('click', function (event) {
      if (event.target.closest && event.target.closest('a')) setMenu(false);
    });
    document.addEventListener('click', function (event) {
      if (header.classList.contains('menu-open') && !header.contains(event.target)) setMenu(false);
    });
    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && header.classList.contains('menu-open')) {
        setMenu(false);
        menuBtn.focus();
      }
    });
    window.addEventListener('resize', function () {
      if (window.innerWidth > 1040) setMenu(false);
    });
  }

  /* ---- Header state on scroll ------------------------------------------ */
  var ticking = false;
  function onScroll() {
    if (!ticking) {
      window.requestAnimationFrame(function () {
        if (header) header.classList.toggle('is-scrolled', window.scrollY > 8);
        ticking = false;
      });
      ticking = true;
    }
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* ---- Scroll spy ------------------------------------------------------ */
  var navLinks = Array.prototype.slice.call(document.querySelectorAll('.nav-list a[href^="#"]'));
  var spySections = navLinks
    .map(function (link) { return document.getElementById(link.getAttribute('href').slice(1)); })
    .filter(Boolean);

  function setActive(id) {
    navLinks.forEach(function (link) {
      if (link.getAttribute('href') === '#' + id) {
        link.setAttribute('aria-current', 'location');
      } else {
        link.removeAttribute('aria-current');
      }
    });
  }
  if (spySections.length && 'IntersectionObserver' in window) {
    var ratios = {};
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        ratios[entry.target.id] = entry.isIntersecting ? entry.intersectionRatio : 0;
      });
      var bestId = null;
      var bestRatio = 0;
      spySections.forEach(function (section) {
        var value = ratios[section.id] || 0;
        if (value > bestRatio) { bestRatio = value; bestId = section.id; }
      });
      if (bestId) setActive(bestId);
    }, { rootMargin: '-30% 0px -55% 0px', threshold: [0, 0.1, 0.25, 0.5, 0.75, 1] });
    spySections.forEach(function (section) { spy.observe(section); });
  }

  /* ---- Reveal on scroll ------------------------------------------------ */
  var revealEls = Array.prototype.slice.call(document.querySelectorAll('.reveal'));
  if (reduceMotion || !('IntersectionObserver' in window)) {
    revealEls.forEach(function (el) { el.classList.add('is-visible'); });
  } else {
    var revealer = new IntersectionObserver(function (entries, observer) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          observer.unobserve(entry.target);
        }
      });
    }, { rootMargin: '0px 0px -7% 0px', threshold: 0.06 });
    revealEls.forEach(function (el) { revealer.observe(el); });
  }

  /* ---- Copy e-mail address -------------------------------------------- */
  var copyButtons = Array.prototype.slice.call(document.querySelectorAll('[data-copy]'));
  var copyStatus = document.getElementById('copy-status');
  function announceCopy(ok) {
    if (!copyStatus) return;
    copyStatus.textContent = ok
      ? 'Email address copied to the clipboard.'
      : 'Copying is not available — please select the address and copy it manually.';
    window.setTimeout(function () { copyStatus.textContent = ''; }, 4000);
  }
  function legacyCopy(value) {
    try {
      var area = document.createElement('textarea');
      area.value = value;
      area.setAttribute('readonly', '');
      area.style.position = 'fixed';
      area.style.opacity = '0';
      document.body.appendChild(area);
      area.select();
      var ok = document.execCommand('copy');
      document.body.removeChild(area);
      announceCopy(ok);
    } catch (e) {
      announceCopy(false);
    }
  }
  copyButtons.forEach(function (button) {
    button.addEventListener('click', function () {
      var value = button.getAttribute('data-copy') || '';
      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(value).then(
          function () { announceCopy(true); },
          function () { legacyCopy(value); }
        );
      } else {
        legacyCopy(value);
      }
    });
  });

  /* ---- Talk status filter --------------------------------------------- */
  var filterButtons = Array.prototype.slice.call(document.querySelectorAll('[data-filter]'));
  var talks = Array.prototype.slice.call(document.querySelectorAll('#talk-list .talk'));
  var talkStatus = document.getElementById('talk-filter-status');

  filterButtons.forEach(function (button) {
    button.addEventListener('click', function () {
      var filter = button.getAttribute('data-filter');
      filterButtons.forEach(function (b) {
        b.setAttribute('aria-pressed', String(b === button));
      });
      var shown = 0;
      talks.forEach(function (talk) {
        var show = filter === 'all' || talk.getAttribute('data-status') === filter;
        talk.hidden = !show;
        if (show) shown += 1;
      });
      if (talkStatus) {
        var noun = filter === 'all' ? 'talks and posters' : (filter === 'accepted' ? 'accepted talks' : 'presented talks and posters');
        talkStatus.textContent = 'Showing ' + shown + ' ' + noun + '.';
      }
    });
  });
})();
