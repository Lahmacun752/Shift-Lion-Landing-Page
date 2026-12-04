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
  const qBreak=panel.querySelector('#monthlyBreak').closest('.field');qBreak.remove();
  panel.querySelector('.monthly-auto-grid').insertAdjacentHTML('beforeend', `${field('earlyBreakStart',en?'Early-shift break starts':'Frühpause beginnt','time','10:00')}${field('earlyBreakMinutes',en?'Early-shift break (minutes)':'Frühpause (Minuten)','number','30')}${field('lateBreakStart',en?'Late-shift break starts':'Spätpause beginnt','time','18:00')}${field('lateBreakMinutes',en?'Late-shift break (minutes)':'Spätpause (Minuten)','number','30')}${field('nightBreakStart',en?'Night-shift break starts':'Nachtpause beginnt','time','02:00')}${field('nightBreakMinutes',en?'Night-shift break (minutes)':'Nachtpause (Minuten)','number','30')}<div class="field"><label for="overlapRule">${en?'Sunday/public-holiday overlap':'Sonntag-/Feiertag-Überschneidung'}</label><select id="overlapRule"><option value="higher">${en?'Use the higher premium only':'Nur höheren Zuschlag verwenden'}</option><option value="add">${en?'Add both premiums':'Beide Zuschläge addieren'}</option></select></div><div id="localHolidayOptions" class="field local-holiday-options"></div>${field('christmasEveRate',en?'Agreed Dec 24 premium from 2 p.m. (%)':'Vereinbarter Zuschlag 24.12. ab 14 Uhr (%)','number','0')}${field('newYearsEveRate',en?'Agreed Dec 31 premium from 2 p.m. (%)':'Vereinbarter Zuschlag 31.12. ab 14 Uhr (%)','number','0')}`);
  panel.querySelector('small').textContent=en?'Public holidays use the selected German state. Local exceptions can be enabled where available.':'Feiertage richten sich nach dem gewählten Bundesland. Verfügbare örtliche Ausnahmen können aktiviert werden.';
  settings.parentNode.insertBefore(mode, settings);
  settings.parentNode.insertBefore(panel, settings);
  document.querySelector('.calculator .summary').insertAdjacentHTML('beforeend', `<div class="metric"><span>${en ? 'Estimated tax-free premiums' : 'Voraussichtlich steuerfreie Zuschläge'}</span><strong id="monthlyTaxFree">–</strong></div><div class="metric"><span>${en ? 'Estimated taxable premiums' : 'Voraussichtlich steuerpflichtige Zuschläge'}</span><strong id="monthlyTaxable">–</strong></div><div class="metric"><span>${en ? 'Estimated social-insurance-free premiums' : 'Voraussichtlich SV-freie Zuschläge'}</span><strong id="monthlySvFree">–</strong></div><div class="metric"><span>${en ? 'Premiums subject to social insurance' : 'Voraussichtlich SV-pflichtige Zuschläge'}</span><strong id="monthlySvLiable">–</strong></div>`);
  const categories = en ? {late: 'Late shift', night: 'Night work', sunday: 'Sunday work', holiday: 'Public-holiday work', special: 'Dec 24/31 from 2 p.m.'} : {late: 'Spätschicht', night: 'Nachtarbeit', sunday: 'Sonntagsarbeit', holiday: 'Feiertagsarbeit', special: '24./31.12. ab 14 Uhr'};
  const detailRows = Object.entries(categories).map(([id, label]) => `<tr><th scope="row">${label}</th><td id="detail-${id}-hours">–</td><td id="detail-${id}-total">–</td><td id="detail-${id}-taxfree">–</td><td id="detail-${id}-taxable">–</td><td id="detail-${id}-svfree">–</td><td id="detail-${id}-svliable">–</td></tr>`).join('');
  document.querySelector('.calculator .summary').insertAdjacentHTML('afterend', `<section class="monthly-detail" aria-labelledby="monthlyDetailTitle"><h3 id="monthlyDetailTitle">${en ? 'Premium details' : 'Zuschläge im Detail'}</h3><div class="monthly-detail-scroll"><table><thead><tr><th>${en ? 'Type' : 'Art'}</th><th>${en ? 'Hours' : 'Stunden'}</th><th>${en ? 'Total' : 'Betrag'}</th><th>${en ? 'Tax-free' : 'Steuerfrei'}</th><th>${en ? 'Taxable' : 'Steuerpflichtig'}</th><th>${en ? 'Social-insurance-free' : 'SV-frei'}</th><th>${en ? 'Subject to social insurance' : 'SV-pflichtig'}</th></tr></thead><tbody>${detailRows}</tbody></table></div></section>`);
  document.querySelector('.monthly-detail').insertAdjacentHTML('beforebegin', `<section class="monthly-report-meta"><h3>${en?'Monthly report':'Monatsbericht'}</h3><p id="monthlyReportMeta">–</p><div class="monthly-export-actions"><button type="button" id="exportCsv" class="button secondary">${en?'Download CSV':'CSV herunterladen'}</button><button type="button" id="exportExcel" class="button secondary">${en?'Download Excel (.xls)':'Excel (.xls) herunterladen'}</button></div></section>`);
  document.querySelector('.monthly-detail').insertAdjacentHTML('afterend', `<section class="monthly-days" aria-labelledby="monthlyDaysTitle"><h3 id="monthlyDaysTitle">${en?'Shifts by day':'Schichten als Tagesliste'}</h3><p id="monthlyDaysEmpty">${en?'The daily list is available in automatic mode.':'Die Tagesliste ist im automatischen Modus verfügbar.'}</p><div class="monthly-days-scroll" hidden><table><thead><tr><th>${en?'Date':'Datum'}</th><th>${en?'Shift':'Schicht'}</th><th>${en?'Time':'Zeit'}</th><th>${en?'Break':'Pause'}</th><th>${en?'Paid':'Bezahlt'}</th><th>${en?'Night':'Nacht'}</th><th>${en?'Sunday':'Sonntag'}</th><th>${en?'Public holiday':'Feiertag'}</th><th>${en?'Special time':'Sonderzeit'}</th><th>${en?'Gross':'Brutto'}</th></tr></thead><tbody id="monthlyDaysBody"></tbody></table></div></section>`);
  document.querySelector('.calculator .summary').insertAdjacentHTML('afterend', `<p class="monthly-tax-note">${en ? 'Estimate under German Income Tax Act § 3b and Social Insurance Remuneration Ordinance § 1. Tax exemption requires premiums paid in addition to base pay for work actually performed. The tax hourly-wage ceiling is €50; the social-insurance ceiling is €25. Individual payroll treatment may differ.' : 'Schätzung nach § 3b EStG und § 1 SvEV. Steuerfreiheit setzt voraus, dass Zuschläge zusätzlich zum Grundlohn für tatsächlich geleistete Arbeit gezahlt werden. Steuerlich gilt eine Stundenlohngrenze von 50 €, sozialversicherungsrechtlich von 25 €. Die tatsächliche Lohnabrechnung kann abweichen.'} <a href="https://www.gesetze-im-internet.de/estg/__3b.html" target="_blank" rel="noopener">§ 3b EStG</a> · <a href="https://www.gesetze-im-internet.de/svev/__1.html" target="_blank" rel="noopener">§ 1 SvEV</a></p>`);

  const hourIds = ['paid', 'late', 'night', 'sunday', 'holiday'];
  let lastDailyRows=[];
  const number = id => Math.max(0, Number(q(id)?.value) || 0);
  const money = value => new Intl.NumberFormat(en ? 'en-GB' : 'de-DE', {style: 'currency', currency: 'EUR'}).format(value);
  const hours = value => `${value.toLocaleString(en ? 'en-GB' : 'de-DE', {maximumFractionDigits: 2})} h`;
  const dateKey = date => `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`;
  const holidayName=name=>!en?name:({'Neujahr':"New Year's Day",'Tag der Arbeit':'Labour Day','Tag der Deutschen Einheit':'German Unity Day','1. Weihnachtstag':'Christmas Day','2. Weihnachtstag':'Boxing Day','Heilige Drei Könige':'Epiphany','Internationaler Frauentag':"International Women's Day",'Augsburger Friedensfest':'Augsburg Peace Festival','Mariä Himmelfahrt':'Assumption Day','Weltkindertag':"World Children's Day",'Reformationstag':'Reformation Day','Allerheiligen':"All Saints' Day",'Karfreitag':'Good Friday','Ostersonntag':'Easter Sunday','Ostermontag':'Easter Monday','Christi Himmelfahrt':'Ascension Day','Pfingstsonntag':'Whit Sunday','Pfingstmontag':'Whit Monday','Fronleichnam':'Corpus Christi','Buß- und Bettag':'Day of Prayer and Repentance'}[name]||name);
  const localOptions=()=>{const state=q('monthlyState').value;if(state==='BY'){const place=window.LocalHolidayPlaces.byId(q('localPlace')?.value);return{augsburg:place?.id==='09761000',assumptionDay:Boolean(place?.assumptionDay)}}if(state==='SN')return{corpusChristi:Boolean(q('localPlace')?.value)};return{}};
  function renderLocalOptions(){const state=q('monthlyState').value,box=q('localHolidayOptions');if(state==='BY'){const options=window.LocalHolidayPlaces.BAVARIA.map(place=>`<option value="${place.id}">${place.name} (${place.district})</option>`).join('');box.innerHTML=`<label for="localPlace"><strong>${en?'Municipality':'Gemeinde'}</strong></label><select id="localPlace"><option value="">${en?'No municipality selected':'Keine Gemeinde ausgewählt'}</option>${options}</select><small>${en?'Determines Assumption Day and the Augsburg Peace Festival automatically.':'Erkennt Mariä Himmelfahrt und das Augsburger Friedensfest automatisch.'}</small>`}else if(state==='SN'){const options=window.LocalHolidayPlaces.SAXONY.map(place=>`<option value="${place}">${place}</option>`).join('');box.innerHTML=`<label for="localPlace"><strong>${en?'Municipality or locality':'Gemeinde oder Ortsteil'}</strong></label><select id="localPlace"><option value="">${en?'No listed locality selected':'Kein aufgeführter Ort ausgewählt'}</option>${options}</select><small>${en?'The official list may refer to today’s local district rather than the whole municipality.':'Die amtliche Liste kann einen heutigen Ortsteil statt der gesamten Gemeinde betreffen.'}</small>`}else box.innerHTML='';box.hidden=!box.innerHTML}

  const specialMinutes=(result,key)=>{const gross=window.ShiftTimeCore.recurringWindowMinutesForDateKeys(result.start,result.end,'14:00','00:00',[key]);const pause=result.breakStart?window.ShiftTimeCore.recurringWindowMinutesForDateKeys(result.breakStart,result.breakEnd,'14:00','00:00',[key]):0;return Math.max(0,gross-pause)};
  const renderDailyRows=()=>{const body=q('monthlyDaysBody'),scroll=document.querySelector('.monthly-days-scroll'),empty=q('monthlyDaysEmpty');body.innerHTML=lastDailyRows.map(row=>`<tr><td>${row.date}</td><td>${row.shift}</td><td>${row.time}</td><td>${row.break}</td><td>${hours(row.paid)}</td><td>${hours(row.night)}</td><td>${hours(row.sunday)}</td><td>${row.holiday||'–'}</td><td>${row.special||'–'}</td><td>${money(row.gross)}</td></tr>`).join('');scroll.hidden=!lastDailyRows.length;empty.hidden=Boolean(lastDailyRows.length)};

  function calculateAutomatic() {
    if (q('monthlyMode').value !== 'auto') return;
    const error = q('newCalculatorError');
    try {
      const monthValue = q('monthlyMonth').value;
      const match = /^(\d{4})-(\d{2})$/.exec(monthValue);
      const reference = new Date(`${q('monthlyReference').value}T00:00:00`);
      const tokens = window.MonthlyShiftCore.normalizeCycle(q('monthlyCycle').value);
      if (!match || !tokens.length || !Number.isFinite(reference.getTime())) throw new Error('invalid');
      const year = Number(match[1]), month = Number(match[2]) - 1, dates = window.MonthlyShiftCore.datesForMonth(year,month);
      const totals = {paid: 0, late: 0, night: 0, sunday: 0, holiday: 0, special:0, shifts: 0};
      const taxSegments = [], categorySegments = {late: [], night: [], sunday: [], holiday: [],special:[]};lastDailyRows=[];
      for (const date of dates) {
        const token = window.MonthlyShiftCore.tokenForDate(tokens, reference, date);
        if (['-', '–', 'O', 'OFF', 'FREI'].includes(token)) continue;
        const isLate = ['S', 'L'].includes(token), isNight = token === 'N', isEarly = ['F', 'E'].includes(token);
        if (!isLate && !isNight && !isEarly) throw new Error('token');
        const start = isNight ? q('nightShiftStart').value : isLate ? q('lateStart').value : q('earlyStart').value;
        const end = isNight ? q('nightShiftEnd').value : isLate ? q('lateEnd').value : q('earlyEnd').value;
        const breakPrefix=isNight?'night':isLate?'late':'early',breakStart=q(`${breakPrefix}BreakStart`).value,breakMinutes=number(`${breakPrefix}BreakMinutes`);
        const next = new Date(date.getFullYear(), date.getMonth(), date.getDate() + 1);
        const holidayDetails = [date, next].map(value => ({date: value, holiday: window.GermanHolidays.getHoliday(value, q('monthlyState').value,localOptions())})).filter(item => item.holiday);
        const holidayDates = holidayDetails.map(item => dateKey(item.date));
        const result = window.ShiftTimeCore.calculateShift({date: dateKey(date), start, end, breakStart, breakMinutes, nightStart: '22:00', nightEnd: '06:00', holidayDates});
        totals.shifts += 1;
        totals.paid += result.paidMinutes / 60;
        totals.late += isLate ? result.paidMinutes / 60 : 0;
        totals.night += result.nightMinutes / 60;
        const wage = number('wage'), lateRate = number('lateRate'), nightRate = number('nightRate'), sundayRate = number('sundayRate'), holidayRate = number('holidayRate');
        if (isLate && result.paidMinutes) { const segment = {actual: result.paidMinutes / 60 * wage * lateRate / 100, taxCap: 0, svCap: 0}; taxSegments.push(segment); categorySegments.late.push(segment); }
        if (result.nightMinutes) {
          const overnight = end <= start;
          const special = overnight && Number(start.slice(0, 2)) >= 20 ? window.ShiftTimeCore.calculateShift({date: dateKey(date), start, end, breakStart, breakMinutes, nightStart: '00:00', nightEnd: '04:00'}).nightMinutes : 0;
          const regular = Math.max(0, result.nightMinutes - special);
          const regularCaps = window.SfnTaxCore.caps(regular, wage, 25), specialCaps = window.SfnTaxCore.caps(special, wage, 40);
          const segment = {actual: result.nightMinutes / 60 * wage * nightRate / 100, taxCap: regularCaps.taxCap + specialCaps.taxCap, svCap: regularCaps.svCap + specialCaps.svCap}; taxSegments.push(segment); categorySegments.night.push(segment);
        }
        let holidaySundayMinutes = 0,eligibleHolidayMinutes=0;const appliedHolidayNames=[];
        for (const item of holidayDetails) {
          const minutes = window.ShiftTimeCore.calculateShift({date: dateKey(date), start, end, breakStart, breakMinutes, holidayDates: [dateKey(item.date)]}).holidayMinutes;
          if (!minutes) continue;
          appliedHolidayNames.push(holidayName(item.holiday.name));
          if (item.date.getDay() === 0) holidaySundayMinutes += minutes;
          const md = `${item.date.getMonth() + 1}-${item.date.getDate()}`;
          const capRate = ['5-1', '12-25', '12-26'].includes(md) ? 150 : 125;
          const eligible=item.date.getDay()===0&&q('overlapRule').value==='higher'&&sundayRate>holidayRate?0:minutes;eligibleHolidayMinutes+=eligible;
          const segment = {actual: eligible / 60 * wage * holidayRate / 100, ...window.SfnTaxCore.caps(eligible, wage, capRate)}; taxSegments.push(segment); categorySegments.holiday.push(segment);
        }
        let eligibleSunday=0;
        if (result.sundayMinutes) {
          const sundayOnly = Math.max(0, result.sundayMinutes - holidaySundayMinutes);eligibleSunday=q('overlapRule').value==='higher'&&holidayRate>=sundayRate?sundayOnly:result.sundayMinutes;
          const segment = {actual: eligibleSunday / 60 * wage * sundayRate / 100, ...window.SfnTaxCore.caps(sundayOnly, wage, 50)}; taxSegments.push(segment); categorySegments.sunday.push(segment);totals.sunday+=eligibleSunday/60;
        }
        totals.holiday+=eligibleHolidayMinutes/60;
        let special=0,specialLabel='';for(const specialDate of [date,next]){const md=`${specialDate.getMonth()+1}-${specialDate.getDate()}`;if(md!=='12-24'&&md!=='12-31')continue;const minutes=specialMinutes(result,dateKey(specialDate)),rate=md==='12-24'?number('christmasEveRate'):number('newYearsEveRate'),cap=md==='12-24'?150:125;if(minutes){special+=minutes/60;specialLabel+=(specialLabel?', ':'')+`${md==='12-24'?'24.12.':'31.12.'} ${hours(minutes/60)}`;if(rate){const segment={actual:minutes/60*wage*rate/100,...window.SfnTaxCore.caps(minutes,wage,cap)};taxSegments.push(segment);categorySegments.special.push(segment)}}}
        totals.special+=special;
        const base=result.paidMinutes/60*wage,premiums=(isLate?result.paidMinutes/60*wage*lateRate/100:0)+result.nightMinutes/60*wage*nightRate/100+eligibleSunday/60*wage*sundayRate/100+eligibleHolidayMinutes/60*wage*holidayRate/100+special*(specialLabel.includes('24.12.')?number('christmasEveRate'):number('newYearsEveRate'))/100*wage;
        lastDailyRows.push({date:new Intl.DateTimeFormat(en?'en-GB':'de-DE',{weekday:'short',day:'2-digit',month:'2-digit',year:'numeric'}).format(date),shift:isEarly?(en?'Early':'Früh'):isLate?(en?'Late':'Spät'):(en?'Night':'Nacht'),time:`${start}–${end}`,break:breakMinutes?`${breakStart} · ${breakMinutes} min`:'–',paid:result.paidMinutes/60,night:result.nightMinutes/60,sunday:eligibleSunday/60,holiday:appliedHolidayNames.join(', '),special:specialLabel,gross:base+premiums});
      }
      hourIds.forEach(id => { q(id).value = totals[id].toFixed(4); });
      const wage = number('wage');
      const base = totals.paid * wage;
      const specialTotal=categorySegments.special.reduce((sum,item)=>sum+item.actual,0);
      const allowances = totals.late * wage * number('lateRate') / 100 + totals.night * wage * number('nightRate') / 100 + totals.sunday * wage * number('sundayRate') / 100 + totals.holiday * wage * number('holidayRate') / 100+specialTotal;
      q('hoursResult').textContent = hours(totals.paid);
      q('baseResult').textContent = money(base);
      q('allowanceResult').textContent = money(allowances);
      q('totalResult').textContent = money(base + allowances);
      showSplit(window.SfnTaxCore.splitSegments(taxSegments));
      showDetails(totals, categorySegments);
      renderDailyRows();
      q('formula').textContent = en ? `${totals.shifts} shifts · ${hours(totals.night)} night · ${hours(totals.sunday)} Sunday · ${hours(totals.holiday)} public holiday. Base hours are counted once.` : `${totals.shifts} Schichten · ${hours(totals.night)} Nacht · ${hours(totals.sunday)} Sonntag · ${hours(totals.holiday)} Feiertag. Grundstunden werden nur einmal gezählt.`;
      const place=q('localPlace')?.selectedOptions?.[0]?.textContent;q('monthlyReportMeta').textContent=`${q('monthlyMonth').value} · ${q('monthlyCycle').value} · ${states[q('monthlyState').value]}${q('localPlace')?.value?` · ${place}`:''} · ${totals.shifts} ${en?'shifts':'Schichten'} · ${en?'Overlap':'Überschneidung'}: ${q('overlapRule').selectedOptions[0].textContent}`;
      error.textContent = '';
    } catch (problem) {
      error.textContent = en ? 'Check month, start date, shift times and rotation. Allowed codes: E, L, N, O.' : 'Prüfe Monat, Startdatum, Schichtzeiten und Schichtfolge. Erlaubt sind F, S, N und -.';
    }
  }

  function showSplit(split) {
    q('monthlyTaxFree').textContent = money(split.taxFree);
    q('monthlyTaxable').textContent = money(split.taxable);
    q('monthlySvFree').textContent = money(split.svFree);
    q('monthlySvLiable').textContent = money(split.svLiable);
  }

  function showDetails(detailHours, categorySegments) {
    Object.keys(categories).forEach(id => {
      const split = window.SfnTaxCore.splitSegments(categorySegments[id] || []);
      q(`detail-${id}-hours`).textContent = hours(detailHours[id] || 0);
      q(`detail-${id}-total`).textContent = money(split.total);
      q(`detail-${id}-taxfree`).textContent = money(split.taxFree);
      q(`detail-${id}-taxable`).textContent = money(split.taxable);
      q(`detail-${id}-svfree`).textContent = money(split.svFree);
      q(`detail-${id}-svliable`).textContent = money(split.svLiable);
    });
  }

  function calculateManualTax() {
    if (q('monthlyMode').value !== 'manual') return;
    const wage = number('wage');
    const categorySegments = {
      late: [{actual: number('late') * wage * number('lateRate') / 100, taxCap: 0, svCap: 0}],
      night: [{actual: number('night') * wage * number('nightRate') / 100, ...window.SfnTaxCore.caps(number('night') * 60, wage, 25)}],
      sunday: [{actual: number('sunday') * wage * number('sundayRate') / 100, ...window.SfnTaxCore.caps(number('sunday') * 60, wage, 50)}],
      holiday: [{actual: number('holiday') * wage * number('holidayRate') / 100, ...window.SfnTaxCore.caps(number('holiday') * 60, wage, 125)}],special:[]
    };
    const segments = Object.values(categorySegments).flat();
    showSplit(window.SfnTaxCore.splitSegments(segments));
    showDetails({late: number('late'), night: number('night'), sunday: number('sunday'), holiday: number('holiday')}, categorySegments);
    q('monthlyReportMeta').textContent=en?'Manual monthly entry · entered premium hours and rates':'Manuelle Monatseingabe · eingetragene Zuschlagsstunden und Sätze';
    lastDailyRows=[];renderDailyRows();
  }

  function syncMode() {
    const automatic = q('monthlyMode').value === 'auto';
    panel.hidden = !automatic;
    hourIds.forEach(id => { q(id).closest('.field').hidden = automatic; });
    if (automatic) calculateAutomatic(); else calculateManualTax();
  }
  q('monthlyMode').addEventListener('change', syncMode);
  q('monthlyState').addEventListener('change',()=>{renderLocalOptions();calculateAutomatic()});
  q('localHolidayOptions').addEventListener('change',calculateAutomatic);
  document.querySelector('.calculator').addEventListener('input', () => q('monthlyMode').value === 'auto' ? calculateAutomatic() : calculateManualTax());
  q('calculate').addEventListener('click', () => q('monthlyMode').value === 'auto' ? calculateAutomatic() : calculateManualTax());
  const copyButton=document.querySelector('[data-copy]');
  if(copyButton)copyButton.addEventListener('click',async event=>{event.stopImmediatePropagation();const lines=[en?'Shift Lion monthly report':'Shift Lion Monatsbericht',q('monthlyReportMeta').textContent,...document.querySelectorAll('.summary .metric')].flatMap(item=>typeof item==='string'?[item]:[`${item.querySelector('span')?.textContent}: ${item.querySelector('strong')?.textContent}`]);for(const row of document.querySelectorAll('.monthly-detail tbody tr'))lines.push([...row.cells].map(cell=>cell.textContent.trim()).join(' | '));lines.push(q('formula').textContent);try{await navigator.clipboard.writeText(lines.join('\n'));document.querySelector('.tool-result-status').textContent=en?'Complete monthly report copied.':'Vollständiger Monatsbericht wurde kopiert.'}catch(_error){}},true);
  const exportRows=()=>[[en?'Monthly report':'Monatsbericht',q('monthlyReportMeta').textContent],[],[en?'Date':'Datum',en?'Shift':'Schicht',en?'Time':'Zeit',en?'Break':'Pause',en?'Paid hours':'Bezahlte Stunden',en?'Night hours':'Nachtstunden',en?'Sunday hours':'Sonntagsstunden',en?'Public holiday':'Feiertag',en?'Special time':'Sonderzeit',en?'Gross EUR':'Brutto EUR'],...lastDailyRows.map(row=>[row.date,row.shift,row.time,row.break,row.paid.toFixed(2),row.night.toFixed(2),row.sunday.toFixed(2),row.holiday,row.special,row.gross.toFixed(2)])];
  const download=(blob,name)=>{const link=document.createElement('a');link.href=URL.createObjectURL(blob);link.download=name;link.click();setTimeout(()=>URL.revokeObjectURL(link.href),1000)};
  q('exportCsv').addEventListener('click',()=>{if(!lastDailyRows.length)return;const csv=exportRows().map(row=>row.map(cell=>`"${String(cell??'').replaceAll('"','""')}"`).join(';')).join('\r\n');download(new Blob(['\ufeff',csv],{type:'text/csv;charset=utf-8'}),`shiftlion-${q('monthlyMonth').value}.csv`)});
  q('exportExcel').addEventListener('click',()=>{if(!lastDailyRows.length)return;const html=`<html><head><meta charset="utf-8"></head><body><table>${exportRows().map(row=>`<tr>${row.map(cell=>`<td>${String(cell??'').replaceAll('&','&amp;').replaceAll('<','&lt;')}</td>`).join('')}</tr>`).join('')}</table></body></html>`;download(new Blob(['\ufeff',html],{type:'application/vnd.ms-excel'}),`shiftlion-${q('monthlyMonth').value}.xls`)});
  renderLocalOptions();
  syncMode();
})();
