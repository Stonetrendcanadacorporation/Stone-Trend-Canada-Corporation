// Main JS for Stone Trend site

document.addEventListener("DOMContentLoaded", () => {
  const loader = document.querySelector(".loader-overlay");
  const yearEl = document.getElementById("year");
  const navToggle = document.querySelector(".nav-toggle");
  const mainNav = document.querySelector(".main-nav");
  const filterButtons = document.querySelectorAll(".filter-btn");
  const galleryItems = document.querySelectorAll(".gallery-item");
  const heroMedia = document.querySelector(".hero-media");

  // Year in footer
  if (yearEl) {
    yearEl.textContent = new Date().getFullYear();
  }

  // Logo reveal: graphic appears, then overlay fades
  const hideLoader = () => {
    if (loader) {
      loader.classList.add("is-hidden");
    }
  };

  if (loader) {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      hideLoader();
    } else if (sessionStorage.getItem("st-loader-seen")) {
      hideLoader();
    } else {
      sessionStorage.setItem("st-loader-seen", "1");
      const loaderDelay = window.matchMedia("(max-width: 960px)").matches ? 1200 : 2000;
      setTimeout(hideLoader, loaderDelay);
      loader.addEventListener("click", hideLoader, { once: true });
    }
  }

  // Mobile navigation toggle
  if (navToggle && mainNav) {
    let navOverlay = document.querySelector(".nav-overlay");
    if (!navOverlay) {
      navOverlay = document.createElement("div");
      navOverlay.className = "nav-overlay";
      navOverlay.setAttribute("aria-hidden", "true");
      document.body.appendChild(navOverlay);
    }

    const setNavOpen = (open) => {
      mainNav.classList.toggle("is-open", open);
      document.body.classList.toggle("nav-open", open);
      navOverlay.classList.toggle("is-visible", open);
      navToggle.setAttribute("aria-expanded", open ? "true" : "false");
      navOverlay.setAttribute("aria-hidden", open ? "false" : "true");
    };

    navToggle.setAttribute("aria-expanded", "false");
    navToggle.setAttribute("aria-controls", "site-main-nav");
    if (!mainNav.id) {
      mainNav.id = "site-main-nav";
    }

    navToggle.addEventListener("click", (e) => {
      e.stopPropagation();
      setNavOpen(!mainNav.classList.contains("is-open"));
    });

    navOverlay.addEventListener("click", () => {
      setNavOpen(false);
    });

    document.addEventListener("click", (e) => {
      if (!mainNav.classList.contains("is-open")) return;
      if (e.target.closest(".main-nav") || e.target.closest(".nav-toggle")) return;
      setNavOpen(false);
    });

    mainNav.addEventListener("click", (e) => {
      if (e.target.closest("a")) {
        setNavOpen(false);
      }
    });

    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && mainNav.classList.contains("is-open")) {
        setNavOpen(false);
      }
    });

    window.addEventListener("resize", () => {
      if (window.innerWidth > 1080 && mainNav.classList.contains("is-open")) {
        setNavOpen(false);
      }
    });

    // In the phone/tablet menu each group opens and closes (accordion); desktop keeps hover dropdowns.
    mainNav.classList.add("nav-acc");
    const phoneNav = window.matchMedia("(max-width: 1080px)");
    mainNav.querySelectorAll(".has-dropdown > button").forEach((btn) => {
      btn.setAttribute("aria-expanded", "false");
      btn.addEventListener("click", (e) => {
        if (!phoneNav.matches) return;
        e.preventDefault();
        const li = btn.parentElement;
        const open = !li.classList.contains("is-expanded");
        li.classList.toggle("is-expanded", open);
        btn.setAttribute("aria-expanded", open ? "true" : "false");
      });

      // Desktop: the menu opens on hover or keyboard focus, so say so to screen readers and let Escape close it.
      const li = btn.parentElement;
      const announce = (open) => {
        if (!phoneNav.matches) btn.setAttribute("aria-expanded", open ? "true" : "false");
      };
      li.addEventListener("focusin", () => announce(!li.classList.contains("is-dismissed")));
      li.addEventListener("focusout", (e) => {
        if (li.contains(e.relatedTarget)) return;
        li.classList.remove("is-dismissed");
        announce(false);
      });
      li.addEventListener("mouseenter", () => announce(true));
      li.addEventListener("mouseleave", () => {
        li.classList.remove("is-dismissed");
        if (!li.contains(document.activeElement)) announce(false);
      });
      li.addEventListener("keydown", (e) => {
        if (e.key !== "Escape" || phoneNav.matches) return;
        li.classList.add("is-dismissed");
        announce(false);
        btn.focus();
      });
      btn.addEventListener("click", () => {
        if (phoneNav.matches) return;
        li.classList.remove("is-dismissed");
        announce(true);
      });
    });
  }

  // Smooth scroll for internal links (enhanced)
  document.body.addEventListener("click", (e) => {
    const target = e.target.closest('a[href^="#"]');
    if (!target || target.classList.contains("skip-link")) return; // the skip link needs the browser's own jump, which also moves focus
    const hash = target.getAttribute("href");
    if (!hash || hash === "#") return;
    const section = document.querySelector(hash);
    if (!section) return;
    e.preventDefault();
    const headerOffset = document.querySelector(".site-header")?.offsetHeight || 0;
    const elementPos = section.getBoundingClientRect().top + window.scrollY;
    const offsetPos = elementPos - headerOffset + 4;
    const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    window.scrollTo({ top: offsetPos, behavior: calm ? "auto" : "smooth" });
  });

  // IntersectionObserver for fade-up animations
  const animatedElements = document.querySelectorAll("[data-animate]");
  if ("IntersectionObserver" in window && animatedElements.length) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            const el = entry.target;
            const delay = el.getAttribute("data-animate-delay");
            if (delay) {
              el.style.setProperty("--delay", delay);
            }
            el.classList.add("is-visible");
            observer.unobserve(el);
          }
        });
      },
      {
        threshold: 0.18,
        rootMargin: "0px 0px -10% 0px",
      }
    );

    animatedElements.forEach((el) => observer.observe(el));
  } else {
    // Fallback: show all
    animatedElements.forEach((el) => el.classList.add("is-visible"));
  }

  // Subtle parallax for hero background
  if (heroMedia) {
    window.addEventListener("scroll", () => {
      const scrollY = window.scrollY || window.pageYOffset;
      const offset = Math.min(scrollY * 0.15, 80);
      heroMedia.style.transform = `translateY(${offset}px)`;
    });
  }

  // Gallery filter (a photo can belong to several categories, e.g. data-category="kitchen cabinets")
  if (filterButtons.length && galleryItems.length) {
    const emptyEl = document.getElementById("gallery-empty");
    const applyFilter = (filter) => {
      let shown = 0;
      filterButtons.forEach((b) => {
        const on = b.getAttribute("data-filter") === filter;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-pressed", on ? "true" : "false");
      });
      galleryItems.forEach((item) => {
        const cats = (item.getAttribute("data-category") || "").split(/\s+/);
        const show = filter === "all" || cats.indexOf(filter) !== -1;
        item.style.display = show ? "" : "none";
        if (show) shown += 1;
      });
      if (emptyEl) {
        const btn = Array.prototype.find.call(filterButtons, (b) => b.getAttribute("data-filter") === filter);
        if (shown === 0 && btn) {
          const label = btn.getAttribute("data-label") || btn.textContent.trim().toLowerCase();
          const service = btn.getAttribute("data-service");
          emptyEl.innerHTML = "We are adding " + label + " photos soon." +
            (service ? ' See what we can do on our <a href="' + service + '">' + (btn.getAttribute("data-service-label") || label) + " page</a>, or " : " ") +
            '<a href="index.html#quote">ask us for a quote</a>.';
          emptyEl.hidden = false;
        } else {
          emptyEl.hidden = true;
        }
      }
    };
    filterButtons.forEach((btn) => {
      btn.addEventListener("click", () => {
        const filter = btn.getAttribute("data-filter");
        applyFilter(filter);
        try {
          const url = new URL(window.location.href);
          if (filter === "all") url.searchParams.delete("cat"); else url.searchParams.set("cat", filter);
          window.history.replaceState(null, "", url.pathname + url.search + url.hash);
        } catch (e) { /* ignore */ }
      });
    });
    try {
      const want = new URLSearchParams(window.location.search).get("cat");
      if (want && Array.prototype.some.call(filterButtons, (b) => b.getAttribute("data-filter") === want)) applyFilter(want);
    } catch (e) { /* ignore */ }
  }

  // Service flip cards: tap to flip on touch devices
  document.querySelectorAll(".service-card--flip").forEach((card) => {
    card.addEventListener("click", () => {
      if (window.matchMedia("(hover: none)").matches) {
        card.classList.toggle("is-flipped");
      }
    });
  });

  const FORM_ENDPOINT = "/api/send-form";
  const FORM_EMAIL = "info@stonetrendcanada.com";

  function partnerFormMailtoLink(form) {
    const company = (form.querySelector("#partner-company")?.value || "").trim();
    const contactName = (form.querySelector("#partner-contact-name")?.value || "").trim();
    const email = (form.querySelector("#partner-email")?.value || "").trim();
    const phone = (form.querySelector("#partner-phone")?.value || "").trim();
    const tradeType = (form.querySelector("#partner-trade-type")?.value || "").trim();
    const serviceArea = (form.querySelector("#partner-service-area")?.value || "").trim();
    const website = (form.querySelector("#partner-website")?.value || "").trim();
    const notes = (form.querySelector("#partner-notes")?.value || "").trim();
    const subject = "Stone Trend – Partner inquiry" + (company ? " from " + company : contactName ? " from " + contactName : "");
    const body = [
      "Partner inquiry from Stone Trend website",
      "",
      "Company: " + (company || "—"),
      "Primary contact: " + (contactName || "—"),
      "Email: " + (email || "—"),
      "Phone: " + (phone || "—"),
      "Trade / service category: " + (tradeType || "—"),
      "Service area: " + (serviceArea || "—"),
      "",
      "Website / social links:",
      website || "—",
      "",
      "Notes about company:",
      notes || "—",
    ].join("\r\n");
    return "mailto:" + FORM_EMAIL + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
  }

  function showFormMessage(form, type, message, htmlContent) {
    const wrap = form.closest(".quote-layout") || form.closest(".contact-form") || form.closest("section") || form.parentElement;
    let box = wrap.querySelector(".form-message");
    if (!box) {
      box = document.createElement("div");
      box.className = "form-message";
      form.insertAdjacentElement("beforebegin", box);
    }
    box.className = "form-message form-message--" + type;
    if (htmlContent) {
      box.innerHTML = htmlContent;
    } else {
      box.textContent = message;
    }
    box.setAttribute("role", "status");
    if (type === "success") {
      form.reset();
    }
  }

  function setSubmitButton(form, loading) {
    const btn = form.querySelector('button[type="submit"]');
    if (!btn) return;
    if (loading) {
      btn.disabled = true;
      btn.dataset.originalText = btn.textContent;
      btn.textContent = "Sending…";
    } else {
      btn.disabled = false;
      btn.textContent = btn.dataset.originalText || btn.textContent;
    }
  }

  // Partner form: send to server
  const partnerForm = document.getElementById("partner-form");
  if (partnerForm) {
    partnerForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const formData = new FormData(partnerForm);
      formData.set("form_type", "partner");
      setSubmitButton(partnerForm, true);
      fetch(FORM_ENDPOINT, { method: "POST", body: formData })
        .then((r) => r.status === 429 ? { ok: false, error: "You have sent a few requests already. Please wait ten minutes and try again, or call us at +1 (905) 512-5163." } : r.json().then((d) => {
          if (r.status >= 500) throw new Error("Server error");
          return d;
        }))
        .then((data) => {
          setSubmitButton(partnerForm, false);
          if (data && data.ok) {
            showFormMessage(partnerForm, "success", "Thank you. Your partner application has been sent. We’ll be in touch.");
          } else {
            const mailto = partnerFormMailtoLink(partnerForm);
            showFormMessage(partnerForm, "error", null, (data?.error || "Something went wrong.") + ' <a href="' + mailto + '" class="form-message-link">Send via your email app instead</a>');
          }
        })
        .catch(() => {
          setSubmitButton(partnerForm, false);
          const mailto = partnerFormMailtoLink(partnerForm);
          showFormMessage(partnerForm, "error", null, 'Form could not be sent from this page. <a href="' + mailto + '" class="form-message-link">Send via your email app instead</a>, or email us at <a href="mailto:' + FORM_EMAIL + '">' + FORM_EMAIL + '</a>.');
        });
    });
  }

});

