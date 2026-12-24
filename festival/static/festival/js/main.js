(() => {
  // Mobile Navigation
  const menuBtn = document.querySelector('[data-mobile-menu]');
  const navLinks = document.querySelector('[data-nav-links]');
  if (menuBtn && navLinks) {
    function setMenuOpen(open) {
      navLinks.classList.toggle('open', open);
      menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
      menuBtn.textContent = open ? '✕' : '☰';
    }

    menuBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      setMenuOpen(!navLinks.classList.contains('open'));
    });

    document.addEventListener('click', (e) => {
      if (navLinks.classList.contains('open') && !navLinks.contains(e.target) && e.target !== menuBtn) {
        setMenuOpen(false);
      }
    });

    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && navLinks.classList.contains('open')) {
        setMenuOpen(false);
      }
    });
  }

  // Scroll Progress Bar & Universal Staggered Scroll Reveals
  const progressEl = document.getElementById('scroll-progress');
  if (progressEl) {
    function updateScrollProgress() {
      const maxScroll = document.documentElement.scrollHeight - window.innerHeight;
      const ratio = maxScroll > 0 ? Math.min(1, Math.max(0, window.scrollY / maxScroll)) : 0;
      progressEl.style.transform = `scaleX(${ratio})`;
    }
    window.addEventListener('scroll', updateScrollProgress, { passive: true });
    updateScrollProgress();
  }

  const autoRevealSelector = [
    'main .page-banner .container',
    'main .info-strip-item',
    'main .store-perk',
    'main .section-header',
    'main .card',
    'main .store-card',
    'main .heritage-card',
    'main .program-day-card',
    'main .visit-card',
    'main .tier-card',
    'main .select-card',
    'main .gallery-card',
    'main .impact-card',
    'main .partner-tile',
    'main .panel-box',
    'main .newsletter-box',
    'main .faq-item',
    'main .digital-pass',
    'main .checkout-item-row',
    '[data-reveal]',
  ].join(', ');

  const revealEls = Array.from(document.querySelectorAll(autoRevealSelector));
  revealEls.forEach((el) => {
    if (!el.hasAttribute('data-reveal')) {
      el.setAttribute('data-reveal', '');
    }
    if (el.parentElement) {
      const siblings = Array.from(el.parentElement.children).filter((c) => c.matches(autoRevealSelector));
      const idx = siblings.indexOf(el);
      if (idx > 0) {
        el.style.transitionDelay = `${(idx % 6) * 65}ms`;
      }
    }
  });

  if ('IntersectionObserver' in window && revealEls.length) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-visible');
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.08, rootMargin: '0px 0px -24px 0px' }
    );
    revealEls.forEach((el) => observer.observe(el));
  } else {
    revealEls.forEach((el) => el.classList.add('is-visible'));
  }

  // Toast Helper
  const toastEl = document.getElementById('toast-message');
  function showToast(message) {
    if (!toastEl) return;
    toastEl.textContent = message;
    toastEl.classList.add('show');
    setTimeout(() => toastEl.classList.remove('show'), 2400);
  }

  // Cart Drawer Controls
  const cartDrawer = document.getElementById('cart-drawer');
  const cartBackdrop = document.getElementById('cart-backdrop');
  const openCartBtns = document.querySelectorAll('[data-open-cart]');
  const closeCartBtns = document.querySelectorAll('[data-close-cart]');

  function openCart() {
    if (!cartDrawer || !cartBackdrop) return;
    cartDrawer.classList.add('open');
    cartBackdrop.classList.add('open');
  }

  function closeCart() {
    if (!cartDrawer || !cartBackdrop) return;
    cartDrawer.classList.remove('open');
    cartBackdrop.classList.remove('open');
  }

  openCartBtns.forEach((btn) => btn.addEventListener('click', openCart));
  closeCartBtns.forEach((btn) => btn.addEventListener('click', closeCart));
  if (cartBackdrop) cartBackdrop.addEventListener('click', closeCart);

  function formatMoney(val) {
    const num = Number(val || 0);
    return Number.isInteger(num) ? `CAD $${num.toLocaleString()}` : `CAD $${num.toFixed(2)}`;
  }

  function getCsrfToken() {
    const input = document.querySelector('input[name="csrfmiddlewaretoken"]');
    if (input) return input.value;
    const match = document.cookie.match(/csrftoken=([^;]+)/);
    return match ? match[1] : '';
  }

  function renderCartDrawer(cart) {
    const badge = document.getElementById('nav-cart-count');
    const drawerBadge = document.getElementById('cart-drawer-count');
    const body = document.getElementById('cart-drawer-items');
    const subtotalEl = document.getElementById('cart-drawer-subtotal');
    const checkoutBtn = document.getElementById('cart-checkout-btn');

    if (badge) badge.textContent = cart.total_count;
    if (drawerBadge) drawerBadge.textContent = cart.total_count;
    if (subtotalEl) subtotalEl.textContent = formatMoney(cart.subtotal);
    if (checkoutBtn) {
      checkoutBtn.style.display = cart.items.length ? 'inline-flex' : 'none';
    }
    if (!body) return;

    if (!cart.items.length) {
      body.innerHTML = `
        <div class="cart-empty-state">
          <p style="color: var(--text-muted); margin: 0 0 1rem;">Your cart is currently empty.</p>
          <a href="/store/" class="btn btn-outline btn-sm">Browse Store →</a>
        </div>`;
      return;
    }

    body.innerHTML = cart.items
      .map(
        (item) => `
        <div class="cart-item">
          <img src="${item.image_url}" alt="${item.name}">
          <div>
            <div style="font-weight: 700; font-size: 0.96rem; line-height: 1.25;">${item.name}</div>
            ${item.size ? `<div style="font-size: 0.78rem; color: var(--text-muted); margin-top: 0.2rem;">Size: ${item.size}</div>` : ''}
            <div class="qty-controls">
              <button type="button" class="qty-btn" data-cart-qty="${item.key}" data-next="${item.quantity - 1}" aria-label="Decrease quantity">-</button>
              <span style="min-width: 18px; text-align:center; font-weight:600; font-size:0.88rem;">${item.quantity}</span>
              <button type="button" class="qty-btn" data-cart-qty="${item.key}" data-next="${item.quantity + 1}" aria-label="Increase quantity">+</button>
            </div>
          </div>
          <div style="text-align: right; display:flex; flex-direction:column; align-items:flex-end; justify-content:space-between; height:100%;">
            <div style="font-weight: 700; color: var(--bg-green); font-size: 0.98rem;">${formatMoney(item.line_total)}</div>
            <button type="button" class="cart-remove-btn" data-cart-qty="${item.key}" data-next="0">Remove</button>
          </div>
        </div>
      `
      )
      .join('');
  }

  // AJAX Add to Cart forms
  document.querySelectorAll('form[data-ajax-cart]').forEach((form) => {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const formData = new FormData(form);
      try {
        const res = await fetch(form.action, {
          method: 'POST',
          headers: {
            'X-Requested-With': 'XMLHttpRequest',
            'X-CSRFToken': getCsrfToken(),
          },
          body: formData,
        });
        if (!res.ok) throw new Error('Cart request failed');
        const data = await res.json();
        if (data.ok) {
          renderCartDrawer(data.cart);
          showToast('Added to festival bag');
          openCart();
        }
      } catch (err) {
        form.submit();
      }
    });
  });

  // Cart Drawer Quantity Updates
  const cartDrawerBody = document.getElementById('cart-drawer-items');
  if (cartDrawerBody) {
    cartDrawerBody.addEventListener('click', async (e) => {
      const btn = e.target.closest('[data-cart-qty]');
      if (!btn) return;
      const updateUrl = cartDrawerBody.dataset.updateUrl;
      const formData = new FormData();
      formData.append('key', btn.dataset.cartQty);
      formData.append('quantity', btn.dataset.next);

      const res = await fetch(updateUrl, {
        method: 'POST',
        headers: {
          'X-Requested-With': 'XMLHttpRequest',
          'X-CSRFToken': getCsrfToken(),
        },
        body: formData,
      });
      if (res.ok) {
        const data = await res.json();
        if (data.ok) renderCartDrawer(data.cart);
      }
    });
  }

  // Gallery Lightbox
  const galleryCards = Array.from(document.querySelectorAll('[data-lightbox-item]'));
  const lightbox = document.getElementById('lightbox-modal');
  if (galleryCards.length && lightbox) {
    const lbImg = document.getElementById('lightbox-img');
    const lbTitle = document.getElementById('lightbox-title');
    const lbMeta = document.getElementById('lightbox-meta');
    const lbPrev = document.getElementById('lightbox-prev');
    const lbNext = document.getElementById('lightbox-next');
    const lbClose = document.getElementById('lightbox-close');
    let currentIdx = 0;

    function showSlide(idx) {
      currentIdx = (idx + galleryCards.length) % galleryCards.length;
      const card = galleryCards[currentIdx];
      lbImg.src = card.dataset.src;
      lbImg.alt = card.dataset.title;
      lbTitle.textContent = card.dataset.title;
      lbMeta.textContent = `${card.dataset.category} • ${card.dataset.photographer} (${card.dataset.year})`;
      lightbox.classList.add('open');
    }

    galleryCards.forEach((card, i) => {
      card.addEventListener('click', () => showSlide(i));
    });

    if (lbPrev) lbPrev.addEventListener('click', () => showSlide(currentIdx - 1));
    if (lbNext) lbNext.addEventListener('click', () => showSlide(currentIdx + 1));
    if (lbClose) lbClose.addEventListener('click', () => lightbox.classList.remove('open'));
    lightbox.addEventListener('click', (e) => {
      if (e.target === lightbox) lightbox.classList.remove('open');
    });
    document.addEventListener('keydown', (e) => {
      if (!lightbox.classList.contains('open')) return;
      if (e.key === 'Escape') lightbox.classList.remove('open');
      if (e.key === 'ArrowLeft') showSlide(currentIdx - 1);
      if (e.key === 'ArrowRight') showSlide(currentIdx + 1);
    });
  }

  // Ticket Tier Interactive Selector
  const tierCards = document.querySelectorAll('[data-tier-card]');
  const tierSelect = document.getElementById('ticket-tier-select');
  const qtyInput = document.getElementById('ticket-qty-input');
  const summaryTierName = document.getElementById('summary-tier-name');
  const summaryQty = document.getElementById('summary-qty');
  const summaryTotal = document.getElementById('summary-total');

  function updateTicketSummary() {
    if (!tierSelect || !qtyInput) return;
    const selectedOption = tierSelect.options[tierSelect.selectedIndex];
    const price = Number(selectedOption.dataset.price || 0);
    const qty = Math.max(1, Math.min(10, Number(qtyInput.value || 1)));
    if (summaryTierName) summaryTierName.textContent = selectedOption.dataset.name || selectedOption.text;
    if (summaryQty) summaryQty.textContent = `${qty}x`;
    if (summaryTotal) summaryTotal.textContent = formatMoney(price * qty);

    tierCards.forEach((card) => {
      card.classList.toggle('selected', card.dataset.tierSlug === tierSelect.value);
    });
  }

  if (tierCards.length && tierSelect) {
    tierCards.forEach((card) => {
      card.addEventListener('click', () => {
        tierSelect.value = card.dataset.tierSlug;
        updateTicketSummary();
      });
    });
    tierSelect.addEventListener('change', updateTicketSummary);
    if (qtyInput) qtyInput.addEventListener('input', updateTicketSummary);
    updateTicketSummary();
  }

  // Storefront Quantity Steppers
  document.querySelectorAll('[data-qty-stepper]').forEach((stepper) => {
    const input = stepper.querySelector('input');
    const dec = stepper.querySelector('[data-qty-dec]');
    const inc = stepper.querySelector('[data-qty-inc]');
    if (!input) return;
    if (dec) {
      dec.addEventListener('click', () => {
        input.value = Math.max(1, Number(input.value || 1) - 1);
      });
    }
    if (inc) {
      inc.addEventListener('click', () => {
        input.value = Math.min(20, Number(input.value || 1) + 1);
      });
    }
  });

  // Storefront Search & Sort
  const storeGrid = document.getElementById('store-grid');
  const storeSearch = document.getElementById('store-search');
  const storeSort = document.getElementById('store-sort');
  if (storeGrid && (storeSearch || storeSort)) {
    const cards = Array.from(storeGrid.querySelectorAll('[data-product-card]'));

    function filterAndSortStore() {
      const q = (storeSearch ? storeSearch.value : '').trim().toLowerCase();
      const sortBy = storeSort ? storeSort.value : 'featured';

      cards.forEach((card) => {
        const hay = `${card.dataset.name} ${card.dataset.sku} ${card.dataset.category}`.toLowerCase();
        card.style.display = !q || hay.includes(q) ? 'flex' : 'none';
      });

      const sorted = [...cards].sort((a, b) => {
        if (sortBy === 'price-asc') return Number(a.dataset.price) - Number(b.dataset.price);
        if (sortBy === 'price-desc') return Number(b.dataset.price) - Number(a.dataset.price);
        return Number(a.dataset.order) - Number(b.dataset.order);
      });
      sorted.forEach((card) => storeGrid.appendChild(card));
    }

    if (storeSearch) storeSearch.addEventListener('input', filterAndSortStore);
    if (storeSort) storeSort.addEventListener('change', filterAndSortStore);
  }

  // Storefront Quick-View Modal
  const qvModal = document.getElementById('quickview-modal');
  if (qvModal) {
    const qvImg = document.getElementById('qv-img');
    const qvCategory = document.getElementById('qv-category');
    const qvSku = document.getElementById('qv-sku');
    const qvTitle = document.getElementById('qv-title');
    const qvPrice = document.getElementById('qv-price');
    const qvDesc = document.getElementById('qv-desc');
    const qvFulfillment = document.getElementById('qv-fulfillment');
    const qvProductId = document.getElementById('qv-product-id');
    const qvSizes = document.getElementById('qv-sizes');
    const qvClose = document.getElementById('qv-close');

    document.querySelectorAll('[data-quickview-btn]').forEach((btn) => {
      btn.addEventListener('click', () => {
        qvImg.src = btn.dataset.image;
        qvImg.alt = btn.dataset.name;
        qvCategory.textContent = btn.dataset.category;
        qvSku.textContent = btn.dataset.sku ? `SKU: ${btn.dataset.sku}` : '';
        qvTitle.textContent = btn.dataset.name;
        qvPrice.textContent = formatMoney(btn.dataset.price);
        qvDesc.textContent = btn.dataset.description;
        qvFulfillment.textContent = btn.dataset.fulfillment;
        qvProductId.value = btn.dataset.id;

        const sizes = (btn.dataset.sizes || '').split(',').map((s) => s.trim()).filter(Boolean);
        if (sizes.length) {
          qvSizes.innerHTML = sizes
            .map(
              (s, idx) => `
              <label class="size-option">
                <input type="radio" name="size" value="${s}" ${idx === 0 ? 'checked' : ''}>
                <span>${s}</span>
              </label>`
            )
            .join('');
          qvSizes.style.display = 'flex';
        } else {
          qvSizes.innerHTML = '';
          qvSizes.style.display = 'none';
        }

        qvModal.classList.add('open');
      });
    });

    if (qvClose) qvClose.addEventListener('click', () => qvModal.classList.remove('open'));
    qvModal.addEventListener('click', (e) => {
      if (e.target === qvModal) qvModal.classList.remove('open');
    });
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && qvModal.classList.contains('open')) {
        qvModal.classList.remove('open');
      }
    });
  }

  // Interactive Select Cards (/get-involved/ & /contact/)
  const syncCards = document.querySelectorAll('[data-sync-select]');
  if (syncCards.length) {
    syncCards.forEach((card) => {
      const targetSelect = document.getElementById(card.dataset.syncSelect);
      if (!targetSelect) return;

      card.addEventListener('click', () => {
        targetSelect.value = card.dataset.syncValue;
        syncCards.forEach((c) => {
          if (c.dataset.syncSelect === card.dataset.syncSelect) {
            c.classList.toggle('active', c === card);
          }
        });
      });

      targetSelect.addEventListener('change', () => {
        syncCards.forEach((c) => {
          if (c.dataset.syncSelect === card.dataset.syncSelect) {
            c.classList.toggle('active', c.dataset.syncValue === targetSelect.value);
          }
        });
      });
    });
  }

  // Ticket Quantity Stepper Buttons
  const ticketQtyDec = document.getElementById('ticket-qty-dec');
  const ticketQtyInc = document.getElementById('ticket-qty-inc');
  if (qtyInput && ticketQtyDec && ticketQtyInc) {
    ticketQtyDec.addEventListener('click', () => {
      qtyInput.value = Math.max(1, Number(qtyInput.value || 1) - 1);
      qtyInput.dispatchEvent(new Event('input'));
    });
    ticketQtyInc.addEventListener('click', () => {
      qtyInput.value = Math.min(10, Number(qtyInput.value || 1) + 1);
      qtyInput.dispatchEvent(new Event('input'));
    });
  }

  // Checkout Fulfillment Toggle (Shipping vs Regina Pickup + Live Tax/Shipping)
  const fulfillmentOptions = document.querySelectorAll('[data-fulfillment-option]');
  const fulfillmentInput = document.getElementById('fulfillment_method');
  const shippingWrap = document.getElementById('shipping-fields-wrap');
  const fulfillmentLabel = document.getElementById('summary-fulfillment');
  const totalsBox = document.getElementById('checkout-totals-box');
  const summaryShipping = document.getElementById('summary-shipping');
  const summaryTax = document.getElementById('summary-tax');
  const summaryGrandTotal = document.getElementById('summary-grand-total');

  if (fulfillmentOptions.length && fulfillmentInput) {
    fulfillmentOptions.forEach((opt) => {
      opt.addEventListener('click', () => {
        const val = opt.dataset.fulfillmentOption;
        fulfillmentInput.value = val;
        fulfillmentOptions.forEach((o) => o.classList.toggle('active', o === opt));
        if (shippingWrap) {
          shippingWrap.style.display = val === 'shipping' ? 'grid' : 'none';
        }
        if (fulfillmentLabel) {
          fulfillmentLabel.textContent = val === 'shipping' ? 'Canadian Shipping' : 'Regina Pickup (Free)';
        }
        if (totalsBox) {
          const subtotal = Number(totalsBox.dataset.subtotal || 0);
          const taxRate = Number(totalsBox.dataset.taxRate || 0);
          const flatShipping = Number(totalsBox.dataset.flatShipping || 0);
          const freeThreshold = Number(totalsBox.dataset.freeThreshold || 0);
          const shipping = val === 'pickup' || subtotal === 0 || subtotal >= freeThreshold ? 0 : flatShipping;
          const tax = Number(((subtotal + shipping) * (taxRate / 100)).toFixed(2));
          const grandTotal = Number((subtotal + shipping + tax).toFixed(2));
          if (summaryShipping) summaryShipping.textContent = formatMoney(shipping);
          if (summaryTax) summaryTax.textContent = formatMoney(tax);
          if (summaryGrandTotal) summaryGrandTotal.textContent = formatMoney(grandTotal);
        }
      });
    });
  }

  // Hero 5-Slide Dynamic Carousel
  const heroCarousel = document.getElementById('hero-carousel');
  if (heroCarousel) {
    const slides = Array.from(heroCarousel.querySelectorAll('[data-hero-slide]'));
    const dots = Array.from(heroCarousel.querySelectorAll('[data-hero-dot]'));
    const prevBtn = document.getElementById('hero-prev');
    const nextBtn = document.getElementById('hero-next');

    if (slides.length > 1) {
      let current = 0;
      let timer = null;

      function goToSlide(idx) {
        current = (idx + slides.length) % slides.length;
        slides.forEach((s, i) => s.classList.toggle('active', i === current));
        dots.forEach((d, i) => d.classList.toggle('active', i === current));
      }

      function startAuto() {
        stopAuto();
        timer = setInterval(() => goToSlide(current + 1), 6000);
      }

      function stopAuto() {
        if (timer) {
          clearInterval(timer);
          timer = null;
        }
      }

      if (prevBtn) {
        prevBtn.addEventListener('click', () => {
          goToSlide(current - 1);
          startAuto();
        });
      }
      if (nextBtn) {
        nextBtn.addEventListener('click', () => {
          goToSlide(current + 1);
          startAuto();
        });
      }

      dots.forEach((dot) => {
        dot.addEventListener('click', () => {
          goToSlide(Number(dot.dataset.heroDot || 0));
          startAuto();
        });
      });

      heroCarousel.addEventListener('mouseenter', stopAuto);
      heroCarousel.addEventListener('mouseleave', startAuto);

      let touchStartX = 0;
      heroCarousel.addEventListener('touchstart', (e) => {
        touchStartX = e.changedTouches[0].clientX;
      }, { passive: true });
      heroCarousel.addEventListener('touchend', (e) => {
        const diff = e.changedTouches[0].clientX - touchStartX;
        if (Math.abs(diff) > 45) {
          goToSlide(diff < 0 ? current + 1 : current - 1);
          startAuto();
        }
      }, { passive: true });

      startAuto();
    }
  }

  // Light / Dark Mode Toggle
  const themeBtn = document.getElementById('theme-toggle');
  const themeIcon = document.getElementById('theme-toggle-icon');
  if (themeBtn) {
    function syncThemeIcon() {
      const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
      if (themeIcon) themeIcon.textContent = isDark ? '☀️' : '🌙';
      themeBtn.setAttribute('aria-label', isDark ? 'Switch to light mode' : 'Switch to dark mode');
    }

    syncThemeIcon();
    themeBtn.addEventListener('click', () => {
      const currentTheme = document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
      const nextTheme = currentTheme === 'dark' ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', nextTheme);
      localStorage.setItem('ghanafest-theme', nextTheme);
      syncThemeIcon();
    });
  }

  // Gate Check-In Camera QR Scanner (BarcodeDetector)
  const startCamBtn = document.getElementById('start-camera-btn');
  const camWrap = document.getElementById('camera-scanner-wrap');
  const qrVideo = document.getElementById('qr-video');
  const qrStatus = document.getElementById('qr-status');
  const passCodeInput = document.getElementById('pass_code');
  const gateForm = document.getElementById('gate-scan-form');

  if (startCamBtn && camWrap && qrVideo && passCodeInput && gateForm) {
    startCamBtn.addEventListener('click', async () => {
      if (!('BarcodeDetector' in window) || !navigator.mediaDevices?.getUserMedia) {
        camWrap.style.display = 'block';
        if (qrStatus) qrStatus.textContent = 'Camera QR detection is not supported in this browser. Use a hardware scanner or type the pass code above.';
        return;
      }
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } });
        qrVideo.srcObject = stream;
        camWrap.style.display = 'block';
        const detector = new window.BarcodeDetector({ formats: ['qr_code'] });

        async function scanFrame() {
          if (qrVideo.readyState >= 2) {
            const codes = await detector.detect(qrVideo);
            if (codes.length && codes[0].rawValue) {
              passCodeInput.value = codes[0].rawValue.trim();
              stream.getTracks().forEach((t) => t.stop());
              gateForm.submit();
              return;
            }
          }
          requestAnimationFrame(scanFrame);
        }
        requestAnimationFrame(scanFrame);
      } catch (err) {
        camWrap.style.display = 'block';
        if (qrStatus) qrStatus.textContent = 'Could not access camera. Please allow camera permission or enter the code manually.';
      }
    });
  }

  // Visa Invitation Package Selector
  const visaCards = document.querySelectorAll('[data-visa-card]');
  const visaSelect = document.getElementById('visa-package-select');
  const visaTotal = document.getElementById('visa-summary-total');
  if (visaCards.length && visaSelect) {
    function syncVisaPackage() {
      const val = visaSelect.value;
      const opt = visaSelect.options[visaSelect.selectedIndex];
      if (visaTotal && opt) {
        visaTotal.textContent = formatMoney(opt.dataset.price || 0);
      }
      visaCards.forEach((c) => c.classList.toggle('active', c.dataset.visaCard === val));
    }
    visaCards.forEach((card) => {
      card.addEventListener('click', () => {
        visaSelect.value = card.dataset.visaCard;
        syncVisaPackage();
      });
    });
    visaSelect.addEventListener('change', syncVisaPackage);
    syncVisaPackage();
  }
})();
