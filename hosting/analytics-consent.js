(() => {
  if (window.__shiftLionAnalyticsConsent) return;
  window.__shiftLionAnalyticsConsent = true;

  const measurementId = 'G-340H6NWJ19';
  const storageKey = 'shiftlion:statistics-consent:v1';
  const isEnglish = (document.documentElement.lang || 'de').toLowerCase().startsWith('en');
  const isPrivacyPage = /^\/(?:datenschutz\.html|en\/privacy\.html)\/?$/i.test(location.pathname);
  const copy = isEnglish ? {
    title: 'Statistics cookies',
    text: 'With your permission, we use Google Analytics to understand page visits, calculator usage and Google Play clicks. Calculator inputs, salary values and personal data entered into tools are never included in our analytics events.',
    accept: 'Accept statistics cookies',
    reject: 'Necessary cookies only',
    withdraw: 'Withdraw consent',
    settings: 'Cookie settings',
    details: 'Google Analytics details',
    detailsText: '<strong>Provider:</strong> Google Ireland Limited. <strong>Purpose:</strong> anonymous usage statistics for improving this website. <strong>Data:</strong> pages viewed, device/browser information, approximate location and the tracked actions described above; never calculator entries, salary values or names. Google Analytics sets first-party cookies containing a random identifier. For visitors in the EU, Google says IP addresses are discarded before they are logged. Data may be processed by Google in the USA. The legal basis is your voluntary consent, which you can withdraw at any time using “Cookie settings”.',
    fullPrivacy: 'Full privacy policy'
  } : {
    title: 'Statistik-Cookies',
    text: 'Mit deiner Zustimmung verwenden wir Google Analytics, um Seitenaufrufe, die Nutzung der Rechner und Klicks zu Google Play zu verstehen. Eingaben in Rechner, Lohnwerte und dort eingegebene personenbezogene Daten werden niemals in Analytics-Ereignisse übernommen.',
    accept: 'Statistik-Cookies akzeptieren',
    reject: 'Nur notwendige Cookies',
    withdraw: 'Einwilligung widerrufen',
    settings: 'Cookie-Einstellungen',
    details: 'Details zu Google Analytics',
    detailsText: '<strong>Anbieter:</strong> Google Ireland Limited. <strong>Zweck:</strong> anonyme Nutzungsstatistiken zur Verbesserung dieser Website. <strong>Daten:</strong> besuchte Seiten, Geräte-/Browserinformationen, ungefährer Standort und die oben genannten Aktionen; niemals Rechnereingaben, Lohnwerte oder Namen. Google Analytics setzt Erstanbieter-Cookies mit einer zufälligen Kennung. Laut Google werden IP-Adressen von Besuchern aus der EU verworfen, bevor sie protokolliert werden. Daten können durch Google in den USA verarbeitet werden. Rechtsgrundlage ist deine freiwillige Einwilligung, die du jederzeit über „Cookie-Einstellungen“ widerrufen kannst.',
    fullPrivacy: 'Vollständige Datenschutzerklärung'
  };

  let choice = null;
  let analyticsEnabled = false;
  let googleTagRequested = false;
  const recentEvents = new Map();

  try {
    const stored = localStorage.getItem(storageKey);
    if (stored === 'granted' || stored === 'denied') choice = stored;
  } catch (_error) {}

  window.dataLayer = window.dataLayer || [];
  window.gtag = window.gtag || function gtag(){ window.dataLayer.push(arguments); };

  const consentState = analytics => ({
    analytics_storage: analytics,
    ad_storage: 'denied',
    ad_user_data: 'denied',
    ad_personalization: 'denied'
  });

  const saveChoice = value => {
    choice = value;
    try { localStorage.setItem(storageKey, value); } catch (_error) {}
  };

  const loadGoogleTag = () => {
    if (googleTagRequested) return;
    googleTagRequested = true;
    analyticsEnabled = true;
    window.gtag('consent', 'update', consentState('granted'));
    window.gtag('js', new Date());
    window.gtag('config', measurementId, {
      send_page_view: true,
      allow_google_signals: false,
      allow_ad_personalization_signals: false
    });
    const script = document.createElement('script');
    script.async = true;
    script.src = `https://www.googletagmanager.com/gtag/js?id=${encodeURIComponent(measurementId)}`;
    script.id = 'shiftlion-google-tag';
    document.head.append(script);
  };

  const clearAnalyticsCookies = () => {
    const domains = ['', location.hostname, `.${location.hostname.replace(/^www\./, '')}`];
    document.cookie.split(';').map(part => part.split('=')[0].trim()).filter(name => /^_ga(?:_|$)/.test(name)).forEach(name => {
      domains.forEach(domain => {
        const domainPart = domain ? `; domain=${domain}` : '';
        document.cookie = `${name}=; Max-Age=0; path=/${domainPart}; SameSite=Lax`;
      });
    });
  };

  const sendEvent = (name, parameters, dedupeKey) => {
    if (!analyticsEnabled || choice !== 'granted') return;
    const now = Date.now();
    const key = dedupeKey || `${name}:${location.pathname}`;
    if (now - (recentEvents.get(key) || 0) < 1000) return;
    recentEvents.set(key, now);
    window.gtag('event', name, parameters);
  };

  const toolId = () => {
    const path = location.pathname.replace(/\/$/, '');
    const slug = path.split('/').filter(Boolean).pop() || 'home';
    return slug.replace(/\.html$/i, '').replace(/[^a-z0-9_-]/gi, '_').slice(0, 80);
  };

  const bindTracking = () => {
    document.addEventListener('click', event => {
      const link = event.target.closest('a[href]');
      if (link) {
        const href = link.getAttribute('href') || '';
        if (/play\.google\.com/i.test(href) || /^\/download\/android\/?(?:[?#].*)?$/i.test(href)) {
          sendEvent('play_store_click', {
            page_path: location.pathname,
            link_destination: 'google_play',
            language: isEnglish ? 'en' : 'de',
            transport_type: 'beacon'
          }, `play-store:${location.pathname}`);
        }
      }

      const trigger = event.target.closest('#calculate,#createPlan,#createYearPlan,#compare,#compareShifts,#generate,[data-calculate]');
      if (!trigger) return;
      const workspace = trigger.closest('.calculator,.calculator-layout,#planner,.tool-workspace');
      if (!workspace) return;
      const action = (trigger.id || trigger.dataset.calculate || 'calculate').replace(/[^a-z0-9_-]/gi, '_').slice(0, 50);
      sendEvent('calculator_use', {
        calculator_id: toolId(),
        calculator_action: action,
        page_path: location.pathname,
        language: isEnglish ? 'en' : 'de'
      }, `calculator:${location.pathname}:${action}`);
    });
  };

  const createBanner = () => {
    const banner = document.createElement('section');
    banner.className = 'consent-banner';
    banner.setAttribute('role', 'dialog');
    banner.setAttribute('aria-modal', 'true');
    banner.setAttribute('aria-labelledby', 'consent-title');
    banner.innerHTML = `<div class="consent-card"><h2 id="consent-title">${copy.title}</h2><p>${copy.text}</p><button class="consent-details-toggle" type="button" aria-expanded="false" aria-controls="consent-details">${copy.details}</button><div class="consent-details" id="consent-details" hidden><p>${copy.detailsText}</p><a href="${isEnglish ? '/en/privacy.html#google-analytics' : '/datenschutz.html#google-analytics'}">${copy.fullPrivacy}</a></div><div class="consent-actions"><button type="button" data-consent="denied"></button><button type="button" data-consent="granted">${copy.accept}</button></div></div>`;
    document.body.append(banner);

    const settings = document.createElement('button');
    settings.type = 'button';
    settings.className = 'consent-settings';
    settings.textContent = copy.settings;
    settings.setAttribute('aria-haspopup', 'dialog');
    document.body.append(settings);

    const rejectButton = banner.querySelector('[data-consent="denied"]');
    const detailsToggle = banner.querySelector('.consent-details-toggle');
    const details = banner.querySelector('.consent-details');
    const privacyLink = banner.querySelector('.consent-details a[href]');
    const updateRejectLabel = () => { rejectButton.textContent = choice === 'granted' ? copy.withdraw : copy.reject; };
    const show = () => { updateRejectLabel(); banner.hidden = false; document.body.classList.add('consent-open'); banner.querySelector('button')?.focus(); };
    const hide = () => { banner.hidden = true; document.body.classList.remove('consent-open'); settings.focus({preventScroll:true}); };

    banner.querySelector('[data-consent="granted"]').addEventListener('click', () => {
      saveChoice('granted');
      loadGoogleTag();
      hide();
    });
    rejectButton.addEventListener('click', () => {
      const wasGranted = choice === 'granted';
      saveChoice('denied');
      analyticsEnabled = false;
      window.gtag('consent', 'update', consentState('denied'));
      clearAnalyticsCookies();
      hide();
      if (wasGranted && googleTagRequested) setTimeout(() => location.reload(), 150);
    });
    detailsToggle?.addEventListener('click', () => {
      const expanded = detailsToggle.getAttribute('aria-expanded') === 'true';
      detailsToggle.setAttribute('aria-expanded', String(!expanded));
      details.hidden = expanded;
    });
    privacyLink?.addEventListener('click', () => {
      banner.hidden = true;
      document.body.classList.remove('consent-open');
    });
    settings.addEventListener('click', show);
    document.addEventListener('keydown', event => { if (event.key === 'Escape' && !banner.hidden && choice) hide(); });

    if (choice || isPrivacyPage) banner.hidden = true;
    else show();
  };

  const init = () => {
    bindTracking();
    createBanner();
    if (choice === 'granted') loadGoogleTag();
  };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, {once:true});
  else init();
})();
