(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.GermanHolidays = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  const ALL = ['BW','BY','BE','BB','HB','HH','HE','MV','NI','NW','RP','SL','SN','ST','SH','TH'];
  const STATE_NAMES = { BW:'Baden-Württemberg',BY:'Bayern',BE:'Berlin',BB:'Brandenburg',HB:'Bremen',HH:'Hamburg',HE:'Hessen',MV:'Mecklenburg-Vorpommern',NI:'Niedersachsen',NW:'Nordrhein-Westfalen',RP:'Rheinland-Pfalz',SL:'Saarland',SN:'Sachsen',ST:'Sachsen-Anhalt',SH:'Schleswig-Holstein',TH:'Thüringen' };
  const inStates = (state, states) => states.includes(state);
  const key = date => `${date.getFullYear()}-${String(date.getMonth()+1).padStart(2,'0')}-${String(date.getDate()).padStart(2,'0')}`;
  const addDays = (date, days) => new Date(date.getFullYear(), date.getMonth(), date.getDate() + days);

  function easterSunday(year) {
    const a=year%19,b=Math.floor(year/100),c=year%100,d=Math.floor(b/4),e=b%4,f=Math.floor((b+8)/25),g=Math.floor((b-f+1)/3),h=(19*a+b-d-g+15)%30,i=Math.floor(c/4),k=c%4,l=(32+2*e+2*i-h-k)%7,m=Math.floor((a+11*h+22*l)/451),month=Math.floor((h+l-7*m+114)/31),day=(h+l-7*m+114)%31+1;
    return new Date(year, month - 1, day);
  }

  function repentanceDay(year) {
    const nov23 = new Date(year, 10, 23);
    const daysBack = (nov23.getDay() + 4) % 7 || 7;
    return addDays(nov23, -daysBack);
  }

  function getHoliday(date, state, local) {
    if (!(date instanceof Date) || !Number.isFinite(date.getTime()) || !ALL.includes(state)) return null;
    local = local || {};
    const md = `${date.getMonth()+1}-${date.getDate()}`;
    const fixed = {
      '1-1':'Neujahr', '5-1':'Tag der Arbeit', '10-3':'Tag der Deutschen Einheit',
      '12-25':'1. Weihnachtstag', '12-26':'2. Weihnachtstag'
    };
    if (fixed[md]) return { name: fixed[md], scope:'nationwide' };
    if (md==='1-6' && inStates(state,['BW','BY','ST'])) return {name:'Heilige Drei Könige',scope:'state'};
    if (md==='3-8' && inStates(state,['BE','MV'])) return {name:'Internationaler Frauentag',scope:'state'};
    if (md==='8-8' && state==='BY' && local.augsburg) return {name:'Augsburger Friedensfest',scope:'local'};
    if (md==='8-15' && (state==='SL' || (state==='BY' && local.assumptionDay))) return {name:'Mariä Himmelfahrt',scope:state==='SL'?'state':'local'};
    if (md==='9-20' && state==='TH') return {name:'Weltkindertag',scope:'state'};
    if (md==='10-31' && inStates(state,['BB','HB','HH','MV','NI','SN','ST','SH','TH'])) return {name:'Reformationstag',scope:'state'};
    if (md==='11-1' && inStates(state,['BW','BY','NW','RP','SL'])) return {name:'Allerheiligen',scope:'state'};

    const easter = easterSunday(date.getFullYear());
    const movable = [
      [-2,'Karfreitag',ALL], [0,'Ostersonntag',['BB']], [1,'Ostermontag',ALL],
      [39,'Christi Himmelfahrt',ALL], [49,'Pfingstsonntag',['BB']], [50,'Pfingstmontag',ALL],
      [60,'Fronleichnam',['BW','BY','HE','NW','RP','SL']]
    ];
    for (const [offset,name,states] of movable) if (key(date)===key(addDays(easter,offset)) && inStates(state,states)) return {name,scope:states===ALL?'nationwide':'state'};
    if (key(date)===key(addDays(easter,60)) && state==='SN' && local.corpusChristi) return {name:'Fronleichnam',scope:'local'};
    if (state==='SN' && key(date)===key(repentanceDay(date.getFullYear()))) return {name:'Buß- und Bettag',scope:'state'};
    return null;
  }

  function holidaysForInterval(start, end, state, local) {
    const result = [];
    let cursor = new Date(start.getFullYear(), start.getMonth(), start.getDate());
    while (cursor < end) {
      const holiday = getHoliday(cursor,state,local);
      if (holiday) result.push({...holiday,date:key(cursor)});
      cursor = addDays(cursor,1);
    }
    return result;
  }

  return { ALL, STATE_NAMES, easterSunday, getHoliday, holidaysForInterval, key };
});
