var ST_ANALYTICS_ID = "G-1C473ZQ1Z3"; /* st-analytics-id: set in scripts/site-config.json (analytics.ga4_measurement_id), applied by the build */
/* Stone Trend lead tracking.

   What it does
   - Works out where a visitor came from (Google search, Google Business Profile / Maps, Facebook Marketplace, directories, direct ...)
     from the campaign tags on the link (utm_source / utm_medium / utm_campaign) or, failing that, the referrer's hostname.
   - Remembers the first visit (30 days) and the current visit, and hands both to the quote form so every lead email says where it came from.
   - Records four conversions: a quote submission that the server accepted, a tap on a phone number, a "calculator to quote" click and an
     appointment request (in-home consultation or showroom viewing).
   - Sends them to Google Analytics 4 only when a measurement ID is set in scripts/site-config.json. With no ID nothing leaves the browser;
     events are only pushed onto window.dataLayer.

   What it never does
   - It never reads or sends a name, phone number, email address, postal code or anything typed into the quote form.
   - The page address sent to analytics has no query string except the utm_* campaign tags, because prefilled links carry project text.
   - No cookies. Attribution lives in localStorage / sessionStorage and can be cleared by the visitor. */
(function () {
  'use strict';
  var FIRST = 'st_attr_first_v1', LAST = 'st_attr_last_v1', DAY = 86400000, TTL = 30 * DAY;
  var UTM = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'];
  var dl = window.dataLayer = window.dataLayer || [];

  // some browsers throw just for touching window.localStorage / sessionStorage when site data is blocked
  function pick(name) { try { return window[name]; } catch (e) { return null; } }
  var LS = pick('localStorage'), SS = pick('sessionStorage');
  function get(store, key) { try { return store.getItem(key); } catch (e) { return null; } }
  function set(store, key, val) { try { store.setItem(key, val); } catch (e) { /* storage blocked: attribution just won't persist */ } }
  function clean(v, n) {                       // lowercase, trimmed, no emails, no odd characters
    v = String(v == null ? '' : v).toLowerCase().trim().slice(0, n || 60);
    if (v.indexOf('@') > -1) return '';
    return v.replace(/[^a-z0-9 _.\-+/]/g, '');
  }
  function host(url) { try { return new URL(url).hostname.replace(/^www\./, '').toLowerCase(); } catch (e) { return ''; } }
  function params() { try { return new URLSearchParams(location.search); } catch (e) { return { get: function () { return null; } }; } }

  /* ---------- where did this visit come from ---------- */
  var DIRECTORIES = /(homestars|houzz|yelp|yellowpages|bing\.com\/maps|apple|bbb\.org|trustedpros|trustedpro|homeadvisor|angi|thumbtack|kijiji|nextdoor|ratehub|canpages)/;
  function classify(src, med, camp, ref) {
    var s = src, m = med, c = camp, joined = s + ' ' + m + ' ' + c;
    if (s || m || c) {
      if (/(facebook|fb|meta|instagram|ig)/.test(s) && /(market)/.test(joined)) return 'facebook_marketplace';
      if (/(facebook|fb|meta|instagram|ig)/.test(s)) return /(cpc|ppc|paid|ad)/.test(m) ? 'facebook_ads' : 'facebook_social';
      if (/google/.test(s) && /(gbp|gmb|business|profile|maps|local)/.test(joined)) return 'google_business_profile';
      if (/google/.test(s) && /(cpc|ppc|paid|ads)/.test(m)) return 'google_ads';
      if (/google/.test(s)) return 'google_search';
      if (/bing/.test(s) && /(maps|places|local)/.test(joined)) return 'bing_places';
      if (/bing/.test(s)) return /(cpc|ppc|paid)/.test(m) ? 'bing_ads' : 'bing_search';
      if (/apple/.test(s)) return 'apple_business_connect';
      if (DIRECTORIES.test(s) || /directory|listing/.test(m)) return 'directory_' + (s.replace(/[^a-z0-9]+/g, '_').slice(0, 24) || 'other');
      if (/email|newsletter/.test(m)) return 'email';
      return (s || 'campaign').replace(/[^a-z0-9]+/g, '_').slice(0, 30);
    }
    if (!ref) return 'direct';
    if (/(^|\.)google\./.test(ref)) return /(^|\.)maps\.google\./.test(ref) ? 'google_maps' : 'google_search';
    if (/(^|\.)bing\.com$/.test(ref)) return 'bing_search';
    if (/duckduckgo|yahoo|ecosia|brave|startpage/.test(ref)) return 'other_search';
    if (/(facebook|fb\.com|instagram|l\.messenger)/.test(ref)) return /facebook\.com$/.test(ref) ? 'facebook_social' : 'facebook_social';
    if (DIRECTORIES.test(ref)) return 'directory_' + ref.replace(/[^a-z0-9]+/g, '_').slice(0, 24);
    return 'referral_' + ref.replace(/[^a-z0-9]+/g, '_').slice(0, 30);
  }
  function visit() {
    var q = params();
    var src = clean(q.get('utm_source')), med = clean(q.get('utm_medium')), camp = clean(q.get('utm_campaign'), 80);
    var r = host(document.referrer);
    if (r && r === location.hostname.replace(/^www\./, '')) r = '';           // our own pages are not a source
    var tagged = !!(src || med || camp);
    return {
      channel: classify(src, med, camp, r), source: src || r || '(direct)', medium: med || (r ? 'referral' : '(none)'),
      campaign: camp, term: clean(q.get('utm_term')), content: clean(q.get('utm_content')),
      landing_page: location.pathname.replace(/^\/+/, '') || 'home', referrer_host: r, tagged: tagged, at: Date.now()
    };
  }
  var current = visit();
  var first = null, last = null;
  try { first = JSON.parse(get(LS, FIRST) || 'null'); } catch (e) { first = null; }
  if (!first || !first.at || Date.now() - first.at > TTL) { first = current; set(LS, FIRST, JSON.stringify(first)); }
  try { last = JSON.parse(get(SS, LAST) || 'null'); } catch (e) { last = null; }
  // a new tab/session, or a visit that carries campaign tags / an outside referrer, becomes the current source
  if (!last || current.tagged || (current.referrer_host && current.channel !== (last && last.channel))) { last = current; set(SS, LAST, JSON.stringify(last)); }

  function attribution() {
    return {
      channel: last.channel, source: last.source, medium: last.medium, campaign: last.campaign, landing_page: last.landing_page,
      first_channel: first.channel, first_source: first.source, first_medium: first.medium, first_campaign: first.campaign,
      first_landing_page: first.landing_page, first_visit: new Date(first.at).toISOString().slice(0, 10), page: current.landing_page
    };
  }

  /* ---------- Google Analytics 4 (only when an ID is configured) ---------- */
  function safeUrl() {
    var q = params(), keep = [];
    UTM.forEach(function (k) { var v = clean(q.get(k), 80); if (v) keep.push(k + '=' + encodeURIComponent(v)); });
    return location.origin + location.pathname + (keep.length ? '?' + keep.join('&') : '');
  }
  var gaOn = /^G-[A-Z0-9]{6,12}$/.test(ST_ANALYTICS_ID);
  function gtag() { dl.push(arguments); }
  if (gaOn) {
    window.gtag = window.gtag || gtag;
    window.gtag('js', new Date());
    window.gtag('config', ST_ANALYTICS_ID, {
      page_location: safeUrl(), page_referrer: document.referrer ? document.referrer.split('?')[0] : undefined,
      allow_google_signals: false, allow_ad_personalization_signals: false
    });
    var s = document.createElement('script');
    s.async = true; s.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(ST_ANALYTICS_ID);
    document.head.appendChild(s);
  }

  var SAFE = /^[a-z0-9_ .,\-+/&:()]*$/i;
  function track(name, data) {
    var p = { page_path: location.pathname }, k, v;
    data = data || {};
    for (k in data) {
      if (!Object.prototype.hasOwnProperty.call(data, k)) continue;
      v = data[k];
      if (typeof v === 'boolean' || typeof v === 'number') p[k] = v;
      else if (typeof v === 'string' && v && v.indexOf('@') < 0 && SAFE.test(v)) p[k] = v.slice(0, 100);
    }
    var a = attribution();
    p.lead_channel = a.channel; p.lead_source = a.source; p.lead_medium = a.medium;
    if (a.campaign) p.lead_campaign = a.campaign;
    var ev = { event: name }; for (k in p) ev[k] = p[k];
    dl.push(ev);                                         // always available to a tag manager / the browser console
    if (gaOn) window.gtag('event', name, p);
    try { document.dispatchEvent(new CustomEvent('st:track', { detail: ev })); } catch (e) { /* old browser */ }
  }

  /* ---------- conversions ---------- */
  function where(el) {
    if (el.closest('.mbar')) return 'mobile_bar';
    if (el.closest('header')) return 'header';
    if (el.closest('footer')) return 'footer';
    return 'content';
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a) return;
    var h = a.getAttribute('href') || '';
    if (/^tel:/i.test(h)) { track('click_to_call', { link_location: where(a) }); return; }
    if (/^mailto:/i.test(h)) { track('click_email', { link_location: where(a) }); return; }
    if (a.id === 'est-go') { track('calculator_to_quote', { link_location: 'estimator' }); return; }
    if (/#quote$/.test(h)) track('quote_cta_click', { link_location: where(a) });
  }, true);

  /* Called by the quote form once the server has accepted the submission (never before). Only coarse, non-personal facts are passed. */
  function requestKind(details) {
    var m = /^Request type:\s*(.+)$/m.exec(details || '');
    var t = m ? m[1].toLowerCase() : '';
    if (/consultation/.test(t)) return 'in_home_consultation';
    if (/showroom/.test(t)) return 'showroom_viewing';
    if (/estimate/.test(t)) return 'estimate';
    return t ? 'other' : '';
  }
  function quoteSubmitted(info) {
    info = info || {};
    var kind = requestKind(info.details);
    track('quote_submit', {
      request_type: kind || 'quote', project_type: info.projectType || '', material: info.material || '',
      contact_method: info.contactMethod || '', has_attachment: !!info.hasAttachment,
      from_calculator: /^Estimate from the website cost estimator/m.test(info.details || '')
    });
    if (kind === 'in_home_consultation' || kind === 'showroom_viewing') track('appointment_request', { appointment_type: kind });
  }
  function quoteFailed(reason) { track('quote_submit_error', { reason: reason || 'unknown' }); }

  window.stTrack = { track: track, attribution: attribution, quoteSubmitted: quoteSubmitted, quoteFailed: quoteFailed, classify: classify };
})();
