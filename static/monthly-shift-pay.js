(function () {
  if (document.body.dataset.calculator !== 'monthly-pay') return;
  const q = id => document.getElementById(id);
  const en = document.documentElement.lang === 'en';
  const settings = document.querySelector('.calculator .settings');
  const states = window.GermanHolidays.STATE_NAMES;
  const now = new Date();
  const currentMonth = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}`;
  const stateOptions = window.GermanHolidays.ALL.map(code => `<option value="${code}"${code === 'NW' ? ' selected' : ''}>${states[code]}</option>`).join('');
  const field = (id, label, type, value) => `<div class="field"><label for="${id}">${label}</label><input id="${id}" type="${type}" value="${value}"></div>`;
  const mode = document.createElement('div');
  mode.className = 'field monthly-mode';
  mode.innerHTML = `<label for="monthlyMode">${en ? 'Calculation mode' : 'Berechnungsart'}</label><select id="monthlyMode"><option value="auto">${en ? 'Calculate rotation automatically' : 'Schichtrhythmus automatisch berechnen'}</option><option value="manual">${en ? 'Enter monthly hours manually' : 'Monatsstunden manuell eingeben'}</option></select>`;
  const panel = document.createElement('section');
  panel.id = 'monthlyAuto';
  panel.className = 'monthly-auto-panel';
  panel.innerHTML = `<h3>${en ? 'Month and rotation' : 'Monat und Schichtrhythmus'}</h3><p>${en ? 'Use E, L, N and O separated by commas.' : 'Verwende F, S, N und – mit Kommas getrennt.'}</p><div class="monthly-auto-grid">${field('monthlyMonth', en ? 'Month' : 'Monat', 'month', currentMonth)}${field('monthlyReference', en ? 'Rotation starts' : 'Rhythmus beginnt am', 'date', `${currentMonth}-01`)}${field('monthlyCycle', en ? 'Rotation (E,L,N,O)' : 'Schichtfolge (F,S,N,-)', 'text', en ? 'E,E,L,L,N,N,O,O' : 'F,F,S,S,N,N,-,-')}<div class="field"><label for="monthlyState">${en ? 'German state' : 'Bundesland'}</label><select id="monthlyState">${stateOptions}</select></div>${field('earlyStart', en ? 'Early starts' : 'Früh beginnt', 'time', '06:00')}${field('earlyEnd', en ? 'Early ends' : 'Früh endet', 'time', '14:00')}${field('lateStart', en ? 'Late starts' : 'Spät beginnt', 'time', '14:00')}${field('lateEnd', en ? 'Late ends' : 'Spät endet', 'time', '22:00')}${field('nightShiftStart', en ? 'Night starts' : 'Nacht beginnt', 'time', '22:00')}${field('nightShiftEnd', en ? 'Night ends' : 'Nacht endet', 'time', '06:00')}${field('monthlyBreak', en ? 'Unpaid break (minutes)' : 'Unbezahlte Pause (Minuten)', 'number', '30')}</div><small>${en ? 'The break is placed in the middle of each shift. State-wide public holidays are detected automatically; local exceptions are not included.' : 'Die Pause wird mittig in die Schicht gelegt. Landesweite Feiertage werden automatisch erkannt; örtliche Ausnahmen sind nicht enthalten.'}</small>`;
  settings.parentNode.insertBefore(mode, settings);
  settings.parentNode.insertBefore(panel, settings);

  const hourIds = ['paid', 'late', 'night', 'sunday', 'holiday'];
  const number = id => Math.max(0, Number(q(id)?.value) || 0);
  const money = value => new Intl.NumberFormat(en ? 'en-GB' : 'de-DE', {style: 'currency', currency: 'EUR'}).format(value);
  const hours = value => `${value.toLocaleString(en ? 'en-GB' : 'de-DE', {maximumFractionDigits: 2})} h`;
  const dateKey = date => `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`;
  const middleTime = (start, end) => {
    const [sh, sm] = start.split(':').map(Number), [eh, em] = end.split(':').map(Number);
    let from = sh * 60 + sm, to = eh * 60 + em;
    if (to <= from) to += 1440;
    const middle = Math.floor((from + to) / 2) % 1440;
    return `${String(Math.floor(middle / 60)).padStart(2, '0')}:${String(middle % 60).padStart(2, '0')}`;
  };
  const tokenFor = (tokens, reference, date) => {
    const diff = Math.round((Date.UTC(date.getFullYear(), date.getMonth(), date.getDate()) - Date.UTC(reference.getFullYear(), reference.getMonth(), reference.getDate())) / 86400000);
    return tokens[((diff % tokens.length) + tokens.length) % tokens.length];
  };

  function calculateAutomatic() {
    if (q('monthlyMode').value !== 'auto') return;
    const error = q('newCalculatorError');
    try {
      const monthValue = q('monthlyMonth').value;
      const match = /^(\d{4})-(\d{2})$/.exec(monthValue);
      const reference = new Date(`${q('monthlyReference').value}T00:00:00`);
      const tokens = q('monthlyCycle').value.split(',').map(value => value.trim().toUpperCase()).filter(Boolean);
      if (!match || !tokens.length || !Number.isFinite(reference.getTime())) throw new Error('invalid');
      const year = Number(match[1]), month = Number(match[2]) - 1, days = new Date(year, month + 1, 0).getDate();
      const totals = {paid: 0, late: 0, night: 0, sunday: 0, holiday: 0, shifts: 0};
      for (let day = 1; day <= days; day += 1) {
        const date = new Date(year, month, day), token = tokenFor(tokens, reference, date);
        if (['-', '–', 'O', 'OFF', 'FREI'].includes(token)) continue;
        const isLate = ['S', 'L'].includes(token), isNight = token === 'N', isEarly = ['F', 'E'].includes(token);
        if (!isLate && !isNight && !isEarly) throw new Error('token');
        const start = isNight ? q('nightShiftStart').value : isLate ? q('lateStart').value : q('earlyStart').value;
        const end = isNight ? q('nightShiftEnd').value : isLate ? q('lateEnd').value : q('earlyEnd').value;
        const next = new Date(year, month, day + 1);
        const holidayDates = [date, next].filter(value => window.GermanHolidays.getHoliday(value, q('monthlyState').value)).map(dateKey);
        const result = window.ShiftTimeCore.calculateShift({date: dateKey(date), start, end, breakStart: middleTime(start, end), breakMinutes: number('monthlyBreak'), nightStart: '22:00', nightEnd: '06:00', holidayDates});
        totals.shifts += 1;
        totals.paid += result.paidMinutes / 60;
        totals.late += isLate ? result.paidMinutes / 60 : 0;
        totals.night += result.nightMinutes / 60;
        totals.sunday += result.sundayMinutes / 60;
        totals.holiday += result.holidayMinutes / 60;
      }
      hourIds.forEach(id => { q(id).value = totals[id].toFixed(4); });
      const wage = number('wage');
      const base = totals.paid * wage;
      const allowances = totals.late * wage * number('lateRate') / 100 + totals.night * wage * number('nightRate') / 100 + totals.sunday * wage * number('sundayRate') / 100 + totals.holiday * wage * number('holidayRate') / 100;
      q('hoursResult').textContent = hours(totals.paid);
      q('baseResult').textContent = money(base);
      q('allowanceResult').textContent = money(allowances);
      q('totalResult').textContent = money(base + allowances);
      q('formula').textContent = en ? `${totals.shifts} shifts · ${hours(totals.night)} night · ${hours(totals.sunday)} Sunday · ${hours(totals.holiday)} public holiday. Base hours are counted once.` : `${totals.shifts} Schichten · ${hours(totals.night)} Nacht · ${hours(totals.sunday)} Sonntag · ${hours(totals.holiday)} Feiertag. Grundstunden werden nur einmal gezählt.`;
      error.textContent = '';
    } catch (problem) {
      error.textContent = en ? 'Check month, start date, shift times and rotation. Allowed codes: E, L, N, O.' : 'Prüfe Monat, Startdatum, Schichtzeiten und Schichtfolge. Erlaubt sind F, S, N und -.';
    }
  }

  function syncMode() {
    const automatic = q('monthlyMode').value === 'auto';
    panel.hidden = !automatic;
    hourIds.forEach(id => { q(id).closest('.field').hidden = automatic; });
    if (automatic) calculateAutomatic();
  }
  q('monthlyMode').addEventListener('change', syncMode);
  document.querySelector('.calculator').addEventListener('input', calculateAutomatic);
  q('calculate').addEventListener('click', calculateAutomatic);
  syncMode();
})();
