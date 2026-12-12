/* Minimal usage logging for the standalone practice pages (mental maths, market-making).
   Same anonymous browser id and tables as the main app; no cookies, no personal data.
   Honours the privacy page's measurement switch and Global Privacy Control.
   Records nothing for crawlers, automated browsers or local test runs. */
(function(){
  var URL_ = 'https://lnbbwfzjerkjmijteuxt.supabase.co/rest/v1/';
  var KEY = 'sb_publishable_YiNeuRdKATfVncjRIxGs0g_-e3h04mP';
  var ID_KEY = 'flashprep_visitor_id_v1', ATTR_KEY = 'vp-first-touch-v1';
  function notPerson(){
    try{
      if (navigator.webdriver) return true;
      if (/bot|crawl|spider|slurp|headless|lighthouse|preview|facebookexternalhit|embedly|quora link|pingdom|monitor/i.test(navigator.userAgent || '')) return true;
      var h = location.hostname;
      return h === 'localhost' || h === '127.0.0.1' || h === '' || location.protocol === 'file:';
    }catch(e){ return true; }
  }
  // Switched off on the privacy page (vp-no-measure) or by a Global Privacy Control signal.
  function measureOff(){
    try{ return navigator.globalPrivacyControl === true || localStorage.getItem('vp-no-measure') === '1'; }
    catch(e){ return true; }
  }
  if (measureOff()) { try{ localStorage.removeItem(ID_KEY); localStorage.removeItem(ATTR_KEY); }catch(e){} }
  function vid(){
    if (notPerson() || measureOff()) return null;
    try{
      var id = localStorage.getItem(ID_KEY);
      if (!id){ id = (window.crypto && crypto.randomUUID) ? crypto.randomUUID() : 'v-' + Date.now() + '-' + Math.random().toString(36).slice(2); localStorage.setItem(ID_KEY, id); }
      return id;
    }catch(e){ return null; }
  }
  function send(table, row){
    try{
      fetch(URL_ + table, { method: 'POST', keepalive: true,
        headers: { 'apikey': KEY, 'Authorization': 'Bearer ' + KEY, 'Content-Type': 'application/json', 'Prefer': 'return=minimal' },
        body: JSON.stringify(row) }).catch(function(){});
    }catch(e){}
  }
  window.vpTrack = function(name, props){
    var id = vid(); if (!id) return;
    send('events', { visitor_id: id, name: name, props: props || {} });
  };
  var id = vid(); if (!id) return;
  send('visits', { visitor_id: id });
  var q = {}; try{ new URLSearchParams(location.search).forEach(function(v, k){ q[k] = v; }); }catch(e){}
  var ref = ''; try{ ref = document.referrer ? new URL(document.referrer).hostname : ''; }catch(e){}
  if (ref === location.hostname) ref = '';
  var src = { source: q.utm_source || q.ref || '', medium: q.utm_medium || '', campaign: q.utm_campaign || '',
              content: q.utm_content || '', referrer: ref, path: location.pathname };
  var first = null;
  try{
    first = JSON.parse(localStorage.getItem(ATTR_KEY) || 'null');
    if (!first){ first = Object.assign({ at: new Date().toISOString() }, src); localStorage.setItem(ATTR_KEY, JSON.stringify(first)); }
  }catch(e){}
  src.first_source = first ? (first.source || first.referrer || 'direct') : '';
  src.first_campaign = first ? first.campaign : '';
  window.vpTrack('landing', src);
})();
