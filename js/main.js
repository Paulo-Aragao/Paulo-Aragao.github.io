/* ============================================
   Paulo Aragão — Portfolio JS
   Particles, Typing, Scroll Animations
   ============================================ */

(() => {
  'use strict';

  /* ------------------------------------------
     1. PARTICLES CANVAS
     ------------------------------------------ */
  const canvas = document.getElementById('particles-canvas');
  if (canvas) {
    const ctx = canvas.getContext('2d');
    const PX = 4;                 // one "pixel" of the 16-bit grid
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    let clouds = [];
    let sparks = [];
    let w, h;

    // blocky cloud: rows of blocks, widest in the middle
    const CLOUD_ROWS = [
      [2, 4],
      [1, 7],
      [0, 9],
      [0, 9]
    ];

    function snap(v) {
      return Math.round(v / PX) * PX;
    }

    function resize() {
      const hero = canvas.parentElement;
      w = canvas.width = hero.clientWidth || window.innerWidth;
      h = canvas.height = hero.clientHeight || window.innerHeight;
    }

    function seed() {
      clouds = [];
      const count = Math.max(3, Math.round(w / 320));
      for (let i = 0; i < count; i++) {
        clouds.push({
          x: Math.random() * w,
          y: 40 + Math.random() * (h * 0.5),
          scale: 2 + Math.round(Math.random() * 2),
          speed: 0.12 + Math.random() * 0.22
        });
      }

      sparks = [];
      const sparkCount = Math.min(Math.floor((w * h) / 26000), 40);
      for (let i = 0; i < sparkCount; i++) {
        sparks.push({
          x: Math.random() * w,
          y: Math.random() * h,
          size: PX * (Math.random() < 0.5 ? 1 : 2),
          speed: 0.2 + Math.random() * 0.5,
          phase: Math.random() * 60
        });
      }
    }

    function drawCloud(c) {
      const u = PX * c.scale;
      ctx.fillStyle = '#ffffff';
      CLOUD_ROWS.forEach((row, r) => {
        const [from, to] = row;
        ctx.fillRect(snap(c.x + from * u), snap(c.y + r * u), (to - from) * u, u);
      });
      // shaded underside
      ctx.fillStyle = '#cfe3ff';
      const last = CLOUD_ROWS[CLOUD_ROWS.length - 1];
      ctx.fillRect(snap(c.x + last[0] * u), snap(c.y + CLOUD_ROWS.length * u - u), (last[1] - last[0]) * u, u);
    }

    let frame = 0;

    function draw() {
      ctx.clearRect(0, 0, w, h);

      for (const c of clouds) {
        if (!reduced) {
          c.x -= c.speed;
          if (c.x < -PX * c.scale * 10) c.x = w + PX * c.scale * 4;
        }
        drawCloud(c);
      }

      // gold sparkle blocks rising, blinking on a 2-frame beat
      for (const s of sparks) {
        if (!reduced) {
          s.y -= s.speed;
          if (s.y < -s.size) s.y = h + s.size;
        }
        const on = Math.floor((frame + s.phase) / 20) % 2 === 0;
        ctx.fillStyle = on ? 'rgba(251, 208, 0, .9)' : 'rgba(255, 255, 255, .7)';
        ctx.fillRect(snap(s.x), snap(s.y), s.size, s.size);
      }

      frame++;
      requestAnimationFrame(draw);
    }

    resize();
    seed();
    draw();

    window.addEventListener('resize', () => {
      resize();
      seed();
    });

    // hero can be measured before fonts settle — re-measure when it changes size
    if ('ResizeObserver' in window) {
      new ResizeObserver(() => {
        const hero = canvas.parentElement;
        if (hero.clientWidth !== w || hero.clientHeight !== h) {
          resize();
          seed();
        }
      }).observe(canvas.parentElement);
    }
  }

  /* ------------------------------------------
     2. TYPING ANIMATION
     ------------------------------------------ */
  const typedEl = document.getElementById('typed-text');
  if (typedEl) {
    const phrases = [
      'Game Developer',
      'Unity Specialist',
      'Roblox Developer',
      'Creative Coder',
      'AI Enthusiast'
    ];
    let phraseIdx = 0;
    let charIdx = 0;
    let isDeleting = false;
    let timeout;

    function type() {
      const current = phrases[phraseIdx];
      if (!isDeleting) {
        typedEl.textContent = current.substring(0, charIdx + 1);
        charIdx++;
        if (charIdx === current.length) {
          isDeleting = true;
          timeout = setTimeout(type, 2000);
          return;
        }
        timeout = setTimeout(type, 80);
      } else {
        typedEl.textContent = current.substring(0, charIdx - 1);
        charIdx--;
        if (charIdx === 0) {
          isDeleting = false;
          phraseIdx = (phraseIdx + 1) % phrases.length;
          timeout = setTimeout(type, 400);
          return;
        }
        timeout = setTimeout(type, 40);
      }
    }
    type();
  }

  /* ------------------------------------------
     3. NAVBAR SCROLL EFFECT
     ------------------------------------------ */
  const navbar = document.getElementById('navbar');
  const navLinks = document.querySelectorAll('.nav-links a');
  const sections = document.querySelectorAll('.section, .hero');

  function onScroll() {
    // scrolled class
    if (navbar) {
      navbar.classList.toggle('scrolled', window.scrollY > 50);
    }

    // active link
    let current = '';
    sections.forEach(sec => {
      const top = sec.offsetTop - 100;
      if (window.scrollY >= top) {
        current = sec.getAttribute('id');
      }
    });
    navLinks.forEach(link => {
      link.classList.toggle('active', link.getAttribute('href') === `#${current}`);
    });
  }

  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* ------------------------------------------
     4. MOBILE MENU TOGGLE
     ------------------------------------------ */
  const navToggle = document.getElementById('navToggle');
  const navLinksContainer = document.getElementById('navLinks');

  if (navToggle && navLinksContainer) {
    navToggle.addEventListener('click', () => {
      navToggle.classList.toggle('active');
      navLinksContainer.classList.toggle('open');
    });

    // close on link click
    navLinksContainer.querySelectorAll('a').forEach(link => {
      link.addEventListener('click', () => {
        navToggle.classList.remove('active');
        navLinksContainer.classList.remove('open');
      });
    });
  }

  /* ------------------------------------------
     5. SCROLL REVEAL (Intersection Observer)
     ------------------------------------------ */
  const revealElements = document.querySelectorAll('.reveal, .reveal-stagger');

  if ('IntersectionObserver' in window) {
    const revealObserver = new IntersectionObserver(
      (entries) => {
        entries.forEach(entry => {
          if (entry.isIntersecting) {
            entry.target.classList.add('visible');
            revealObserver.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.1, rootMargin: '0px 0px -40px 0px' }
    );

    revealElements.forEach(el => revealObserver.observe(el));
  } else {
    // fallback: just show everything
    revealElements.forEach(el => el.classList.add('visible'));
  }

  /* ------------------------------------------
     6. SMOOTH SCROLL FOR ANCHOR LINKS
     ------------------------------------------ */
  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', e => {
      const target = document.querySelector(anchor.getAttribute('href'));
      if (target) {
        e.preventDefault();
        target.scrollIntoView({ behavior: 'smooth' });
      }
    });
  });

})();
