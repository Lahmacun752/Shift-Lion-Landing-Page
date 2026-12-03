(() => {
  const en = document.documentElement.lang === 'en';
  const calculator = document.querySelector('#rechner .calculator-layout .panel, #calculator .calculator-layout .panel');
  const wageField = document.getElementById('hourlyWage')?.closest('.field');
  if (!calculator || !wageField || !window.ShiftTimeCore) return;

  const labels = en ? {
    heading: 'Choose calculation mode', manual: 'Enter monthly hours manually', automatic: 'Calculate one shift automatically',
    intro: 'Enter one shift. Paid, night and Sunday hours are transferred into the existing calculator. Rates and additional allowances remain editable.',
    date: 'Shift date', start: 'Shift starts', end: 'Shift ends', breakStart: 'Unpaid break starts', breakMinutes: 'Unpaid break (minutes)',
    nightStart: 'Night period starts', nightEnd: 'Night period ends', holiday: 'Treat this shift as a public-holiday shift', apply: 'Use automatically calculated hours',
    success: (paid, night, sunday) => `${paid} paid hours, ${night} night hours and ${sunday} Sunday hours transferred.`,
    errors: { 'missing-break-start': 'Enter when the unpaid break starts.', 'break-outside-shift': 'The unpaid break must be inside the shift.', 'invalid-date-time': 'Enter a valid shift date, start and end.', 'invalid-duration': 'The shift duration must be more than 0 and no more than 24 hours.' }
  } : {
    heading: 'Berechnungsmodus wählen', manual: 'Monatsstunden manuell eingeben', automatic: 'Eine Schicht automatisch berechnen',
    intro: 'Gib eine Schicht ein. Bezahlte Stunden, Nacht- und Sonntagsstunden werden in den bestehenden Rechner übertragen. Sätze und weitere Zulagen bleiben frei anpassbar.',
    date: 'Schichtdatum', start: 'Schichtbeginn', end: 'Schichtende', breakStart: 'Unbezahlte Pause beginnt', breakMinutes: 'Unbezahlte Pause (Minuten)',
    nightStart: 'Nachtzeit beginnt', nightEnd: 'Nachtzeit endet', holiday: 'Diese Schicht als Feiertagsschicht behandeln', apply: 'Automatisch berechnete Stunden übernehmen',
    success: (paid, night, sunday) => `${paid} bezahlte Stunden, ${night} Nachtstunden und ${sunday} Sonntagsstunden übernommen.`,
    errors: { 'missing-break-start': 'Gib an, wann die unbezahlte Pause beginnt.', 'break-outside-shift': 'Die unbezahlte Pause muss innerhalb der Schicht liegen.', 'invalid-date-time': 'Gib ein gültiges Schichtdatum sowie Beginn und Ende ein.', 'invalid-duration': 'Die Schichtdauer muss größer als 0 und höchstens 24 Stunden sein.' }
  };

  const wrapper = document.createElement('section');
  wrapper.className = 'allowance-mode';
  wrapper.innerHTML = `
    <h3>${labels.heading}</h3>
    <div class="allowance-mode-buttons" role="group" aria-label="${labels.heading}">
      <button type="button" class="secondary-btn is-active" data-mode="manual" aria-pressed="true">${labels.manual}</button>
      <button type="button" class="secondary-btn" data-mode="automatic" aria-pressed="false">${labels.automatic}</button>
    </div>
    <div class="allowance-auto" hidden>
      <p>${labels.intro}</p>
      <div class="allowance-auto-grid">
        <label>${labels.date}<input id="autoShiftDate" type="date" value="2026-12-06"></label>
        <label>${labels.start}<input id="autoShiftStart" type="time" value="22:00"></label>
        <label>${labels.end}<input id="autoShiftEnd" type="time" value="06:00"></label>
        <label>${labels.breakStart}<input id="autoBreakStart" type="time" value="02:00"></label>
        <label>${labels.breakMinutes}<input id="autoBreakMinutes" type="number" min="0" step="1" value="30"></label>
        <label>${labels.nightStart}<input id="autoNightStart" type="time" value="22:00"></label>
        <label>${labels.nightEnd}<input id="autoNightEnd" type="time" value="06:00"></label>
      </div>
      <label class="allowance-auto-check"><input id="autoHoliday" type="checkbox"> ${labels.holiday}</label>
      <button type="button" class="primary-btn" id="autoApply">${labels.apply}</button>
      <p class="allowance-auto-status" id="autoStatus" role="status" aria-live="polite"></p>
    </div>`;
  wageField.before(wrapper);

  const style = document.createElement('style');
  style.textContent = `.allowance-mode{margin:18px 0 22px;padding:16px;border:1px solid #cbd5e1;border-radius:20px;background:#f8fafc}.allowance-mode h3{margin:0 0 10px}.allowance-mode-buttons{display:grid;grid-template-columns:1fr 1fr;gap:8px}.allowance-mode-buttons .secondary-btn{margin:0}.allowance-mode-buttons .is-active{border-color:#020617;background:#020617;color:#fff}.allowance-auto{margin-top:16px}.allowance-auto>p{margin:0 0 12px}.allowance-auto-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.allowance-auto-grid label{font-size:.82rem;font-weight:850;color:#334155}.allowance-auto-grid input{display:block;width:100%;margin-top:5px;padding:10px;border:1px solid #cbd5e1;border-radius:12px;background:#fff}.allowance-auto-check{display:block;margin-top:12px;font-weight:800}.allowance-auto-status{min-height:1.5em;margin:10px 0 0!important;font-weight:800}.allowance-auto-status.is-error{color:#b91c1c}@media(max-width:560px){.allowance-mode-buttons,.allowance-auto-grid{grid-template-columns:1fr}}`;
  document.head.append(style);

  const generatedIds = ['totalHours', 'nightHours', 'sundayHours', 'holidayHours'];
  const setMode = (mode) => {
    wrapper.querySelector('.allowance-auto').hidden = mode !== 'automatic';
    wrapper.querySelectorAll('[data-mode]').forEach(button => {
      const active = button.dataset.mode === mode;
      button.classList.toggle('is-active', active);
      button.setAttribute('aria-pressed', String(active));
    });
    generatedIds.forEach(id => { const input = document.getElementById(id); if (input) input.readOnly = mode === 'automatic'; });
  };
  wrapper.querySelectorAll('[data-mode]').forEach(button => button.addEventListener('click', () => setMode(button.dataset.mode)));

  document.getElementById('autoApply').addEventListener('click', () => {
    const status = document.getElementById('autoStatus');
    try {
      const shift = window.ShiftTimeCore.calculateShift({
        date: document.getElementById('autoShiftDate').value,
        start: document.getElementById('autoShiftStart').value,
        end: document.getElementById('autoShiftEnd').value,
        breakStart: document.getElementById('autoBreakStart').value,
        breakMinutes: Number(document.getElementById('autoBreakMinutes').value || 0),
        nightStart: document.getElementById('autoNightStart').value,
        nightEnd: document.getElementById('autoNightEnd').value,
      });
      const values = {
        totalHours: shift.paidMinutes / 60,
        nightHours: shift.nightMinutes / 60,
        sundayHours: shift.sundayMinutes / 60,
        holidayHours: document.getElementById('autoHoliday').checked ? shift.paidMinutes / 60 : 0,
      };
      Object.entries(values).forEach(([id, value]) => { document.getElementById(id).value = String(Math.round(value * 10000) / 10000); });
      const format = value => value.toLocaleString(en ? 'en-IE' : 'de-DE', { maximumFractionDigits: 2 });
      status.classList.remove('is-error');
      status.textContent = labels.success(format(values.totalHours), format(values.nightHours), format(values.sundayHours));
      if (typeof window.calculate === 'function') window.calculate();
    } catch (error) {
      status.classList.add('is-error');
      status.textContent = labels.errors[error.message] || (en ? 'Check your entries.' : 'Prüfe deine Eingaben.');
    }
  });
})();
