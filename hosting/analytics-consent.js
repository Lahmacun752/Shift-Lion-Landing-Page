(() => {
  if (window.__shiftLionAnalyticsConsent) return;
  window.__shiftLionAnalyticsConsent = true;

  const measurementId = 'G-340H6NWJ19';
  const storageKey = 'shiftlion:statistics-consent:v1';
  const isEnglish = (document.documentElement.lang || 'de').toLowerCase().startsWith('en');
  const isPrivacyPage = /^\/(?:datenschutz\.html|en\/privacy\.html)\/?$/i.test(location.pathname);
  const copy = isEnglish ? {
    title: 'Cookies on Shift Lion',
    text: 'With your permission, we use Google Analytics to understand page visits, calculator usage and Google Play clicks. Calculator inputs, salary values and personal data entered into tools are never included in our analytics events.',
    accept: 'Accept Google Analytics',
    reject: 'Reject',
    withdraw: 'Withdraw consent',
    settings: 'Cookie settings',
    details: 'Privacy',
    detailsTitle: 'Privacy information for Google Analytics',
    detailsText: '<p>We use Google Analytics 4 (measurement ID G-340H6NWJ19), provided by Google, only after you accept cookies. Before consent, the Google tag is not loaded and no Analytics request is sent. Advertising storage, advertising user data and ad personalisation remain disabled.</p><p>After consent, Google Analytics can process page views, device and browser information, approximate location derived from the connection, Google Play clicks and calculator-use events. Calculator events contain only the tool identifier and action; entered wages, working hours, names, email addresses and other calculator inputs are never sent.</p><p>You can decline cookies and later change or withdraw your choice using “Cookie settings”. On withdrawal, accessible Analytics cookies are deleted and no further Analytics events are sent.</p>',
    back: 'Back'
  } : {
    title: 'Cookies bei Shift Lion',
    text: 'Mit deiner Zustimmung verwenden wir Google Analytics, um Seitenaufrufe, die Nutzung der Rechner und Klicks zu Google Play zu verstehen. Eingaben in Rechner, Lohnwerte und dort eingegebene personenbezogene Daten werden niemals in Analytics-Ereignisse übernommen.',
    accept: 'Google Analytics akzeptieren',
    reject: 'Ablehnen',
    withdraw: 'Einwilligung widerrufen',
    settings: 'Cookie-Einstellungen',
    details: 'Datenschutz',
    detailsTitle: 'Datenschutz zu Google Analytics',
    detailsText: '<p>Wir verwenden Google Analytics 4 mit der Mess-ID G-340H6NWJ19 ausschließlich, nachdem du Cookies akzeptiert hast. Anbieter ist Google. Vor der Einwilligung wird das Google-Tag nicht geladen und es wird keine Analytics-Anfrage gesendet. Werbespeicher, Werbenutzerdaten und Anzeigenpersonalisierung bleiben deaktiviert.</p><p>Nach der Einwilligung kann Google Analytics Seitenaufrufe, Geräte- und Browserinformationen, einen aus der Verbindung abgeleiteten ungefähren Standort, Klicks zum Google Play Store und die Nutzung der Online-Rechner verarbeiten. Rechner-Ereignisse enthalten ausschließlich die Kennung des Tools und die ausgeführte Aktion. Eingegebene Löhne, Arbeitszeiten, Namen, E-Mail-Adressen oder andere Rechner-Eingaben werden nicht übertragen.</p><p>Du kannst Cookies ablehnen und deine Auswahl jederzeit über „Cookie-Einstellungen“ ändern oder widerrufen. Beim Widerruf werden technisch zugängliche Analytics-Cookies gelöscht und keine weiteren Analytics-Ereignisse gesendet.</p>',
    back: 'Zurück'
  };

  let choice = null;
  let analyticsEnabled = false;
  let googleTagRequested = false;
  const recentEvents = new Map();
  const reportedResults = new Set();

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
    reportVisibleResults();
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
    if (!analyticsEnabled || choice !== 'granted') return false;
    const now = Date.now();
    const key = dedupeKey || `${name}:${location.pathname}`;
    if (now - (recentEvents.get(key) || 0) < 1000) return false;
    recentEvents.set(key, now);
    window.gtag('event', name, parameters);
    return true;
  };

  const toolId = () => {
    const path = location.pathname.replace(/\/$/, '');
    const slug = path.split('/').filter(Boolean).pop() || 'home';
    return slug.replace(/\.html$/i, '').replace(/[^a-z0-9_-]/gi, '_').slice(0, 80);
  };

  const reportResult = element => {
    if (!element || element.dataset.resultVisible !== 'true') return;
    const calculatorId = (element.dataset.resultTool || toolId()).replace(/[^a-z0-9_-]/gi, '_').slice(0, 80);
    const resultKey = `${location.pathname}:${calculatorId}`;
    if (reportedResults.has(resultKey)) return;
    if (sendEvent('calculator_result_view', {
      calculator_id: calculatorId,
      page_path: location.pathname,
      language: isEnglish ? 'en' : 'de'
    }, `calculator-result:${resultKey}`)) reportedResults.add(resultKey);
  };

  function reportVisibleResults() {
    document.querySelectorAll('[data-result-visible="true"]').forEach(reportResult);
  }

  const bindTracking = () => {
    document.addEventListener('click', event => {
      const link = event.target.closest('a[href]');
      if (link) {
        const href = link.getAttribute('href') || '';
        if (/play\.google\.com/i.test(href) || /^\/download\/android\/?(?:[?#].*)?$/i.test(href)) {
          const ctaPosition = link.dataset.ctaPosition || (link.closest('header') ? 'header' : (link.closest('[data-result-tool],.result-app-card') ? 'result' : 'content'));
          sendEvent('play_store_click', {
            page_path: location.pathname,
            link_destination: 'google_play',
            cta_position: ctaPosition,
            language: isEnglish ? 'en' : 'de',
            transport_type: 'beacon'
          }, `play-store:${location.pathname}:${ctaPosition}`);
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
    document.addEventListener('shiftlion:calculator-result', event => reportResult(event.detail?.element));
  };

  const createBanner = () => {
    const banner = document.createElement('section');
    banner.className = 'consent-banner';
    banner.setAttribute('role', 'dialog');
    banner.setAttribute('aria-modal', 'true');
    banner.setAttribute('aria-labelledby', 'consent-title');
    banner.innerHTML = `<div class="consent-card"><div class="consent-overview"><h2 id="consent-title">${copy.title}</h2><p>${copy.text}</p><button class="consent-details-toggle" type="button">${copy.details}</button></div><div class="consent-details" hidden><button class="consent-details-toggle consent-back" type="button">← ${copy.back}</button><h2>${copy.detailsTitle}</h2>${copy.detailsText}</div><div class="consent-actions"><button type="button" data-consent="denied"></button><button type="button" data-consent="granted">${copy.accept}</button></div></div>`;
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
    const overview = banner.querySelector('.consent-overview');
    const backButton = banner.querySelector('.consent-back');
    const updateRejectLabel = () => { rejectButton.textContent = choice === 'granted' ? copy.withdraw : copy.reject; };
    const show = () => { updateRejectLabel(); overview.hidden = false; details.hidden = true; banner.hidden = false; document.body.classList.add('consent-open'); banner.querySelector('button')?.focus(); };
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
      overview.hidden = true;
      details.hidden = false;
      backButton.focus();
    });
    backButton?.addEventListener('click', () => {
      details.hidden = true;
      overview.hidden = false;
      detailsToggle.focus();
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
