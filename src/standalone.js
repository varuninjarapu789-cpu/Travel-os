/*
 Travel OS: open edition engine.
 Lets the app run outside Claude, on the traveller's own Claude, GPT or Gemini API key.
 The key is kept in this browser only and is sent only to the chosen provider.
 Trips and settings are kept in this browser (localStorage).
*/
(function () {
  if (window.claude) return; // inside Claude: use Claude's own platform instead

  var PROVIDERS = {
    claude: { name: 'Claude', model: 'claude-sonnet-5-5', keyHelp: 'console.anthropic.com', keyStart: 'sk-ant-' },
    openai: { name: 'GPT', model: 'gpt-5.5', keyHelp: 'platform.openai.com', keyStart: 'sk-' },
    gemini: { name: 'Gemini', model: 'gemini-3.6-flash', keyHelp: 'aistudio.google.com', keyStart: '' }
  };
  var CFG_KEY = 'tos.engine';
  function loadCfg() { try { return JSON.parse(localStorage.getItem(CFG_KEY) || 'null'); } catch (e) { return null; } }
  function saveCfg(c) { try { localStorage.setItem(CFG_KEY, JSON.stringify(c)); } catch (e) {} }
  var cfg = loadCfg();
  var P = PROVIDERS[(cfg && cfg.provider) || 'claude'];
  var DEMO = /[?&]demo=1\b/.test(location.search) && !(cfg && cfg.key);
  window.TOS_ENGINE = { name: P.name, provider: (cfg && cfg.provider) || 'claude', demo: DEMO };
  if (DEMO) { try { localStorage.setItem('tos.onboarded', 'true'); } catch (e) {} } // skip first-run profile so the sample trip shows at once

  // ---------- reading the model's answer ----------
  function extractJSON(text) {
    var t = String(text || '').replace(/```(?:json)?/gi, '').trim();
    var start = t.indexOf('{');
    if (start < 0) throw { message: 'parse error: the answer was not valid JSON' };
    var depth = 0, inStr = false, esc = false;
    for (var i = start; i < t.length; i++) {
      var ch = t[i];
      if (inStr) { if (esc) esc = false; else if (ch === '\\') esc = true; else if (ch === '"') inStr = false; continue; }
      if (ch === '"') inStr = true;
      else if (ch === '{') depth++;
      else if (ch === '}') { depth--; if (depth === 0) { try { return JSON.parse(t.slice(start, i + 1)); } catch (e) { break; } } }
    }
    throw { message: 'parse error: the answer was not valid JSON' };
  }
  async function http(url, init, name) {
    var r;
    try { r = await fetch(url, init); }
    catch (e) {
      if (e && e.name === 'AbortError') throw e;
      throw { message: 'Couldn\u2019t reach ' + name + '. Check your internet connection and your API key in AI settings.' };
    }
    var body = null; try { body = await r.json(); } catch (e) {}
    if (r.status === 429) throw { code: 'rate_limited', message: name + ' is rate-limited right now.' };
    if (r.status === 401 || r.status === 403) throw { message: name + ' rejected the API key. Check it in AI settings.' };
    if (!r.ok) {
      var m = body && ((body.error && (body.error.message || body.error)) || body.message);
      throw { message: name + ' returned an error' + (m ? ': ' + String(m).slice(0, 200) : ' (' + r.status + ')') + '.' };
    }
    return body;
  }

  // ---------- one function per provider ----------
  var ask = {
    claude: async function (prompt, o) {
      var messages = [{ role: 'user', content: prompt }];
      for (var turn = 0; turn < 4; turn++) {
        var body = { model: o.model, max_tokens: 16000, messages: messages };
        if (o.web) body.tools = [{ type: 'web_search_20250305', name: 'web_search', max_uses: 5 }];
        var d = await http('https://api.anthropic.com/v1/messages', {
          method: 'POST', signal: o.signal,
          headers: { 'content-type': 'application/json', 'x-api-key': o.key, 'anthropic-version': '2023-06-01', 'anthropic-dangerous-direct-browser-access': 'true' },
          body: JSON.stringify(body)
        }, 'Claude');
        if (d.stop_reason === 'pause_turn') { messages = messages.concat([{ role: 'assistant', content: d.content }]); continue; }
        return (d.content || []).filter(function (b) { return b.type === 'text'; }).map(function (b) { return b.text; }).join('\n');
      }
      throw { message: 'Claude took too many steps to answer. Try again.' };
    },
    openai: async function (prompt, o) {
      var body = { model: o.model, input: prompt };
      if (o.web) body.tools = [{ type: 'web_search' }];
      var d = await http('https://api.openai.com/v1/responses', {
        method: 'POST', signal: o.signal,
        headers: { 'content-type': 'application/json', 'authorization': 'Bearer ' + o.key },
        body: JSON.stringify(body)
      }, 'GPT');
      if (d.output_text) return d.output_text;
      return (d.output || []).filter(function (x) { return x.type === 'message'; })
        .map(function (x) { return (x.content || []).map(function (c) { return c.text || ''; }).join(''); }).join('\n');
    },
    gemini: async function (prompt, o) {
      var body = { contents: [{ role: 'user', parts: [{ text: prompt }] }] };
      if (o.web) body.tools = [{ google_search: {} }];
      var d = await http('https://generativelanguage.googleapis.com/v1beta/models/' + encodeURIComponent(o.model) + ':generateContent', {
        method: 'POST', signal: o.signal,
        headers: { 'content-type': 'application/json', 'x-goog-api-key': o.key },
        body: JSON.stringify(body)
      }, 'Gemini');
      var c = d.candidates && d.candidates[0];
      return ((c && c.content && c.content.parts) || []).map(function (p) { return p.text || ''; }).join('');
    }
  };

  // ---------- the same shape Claude's platform gives the app ----------
  var sample = async function () { return { text: '' }; };
  sample.limits = async function () { return { webSearch: !!(cfg && cfg.web) }; };
  sample.json = async function (prompt, opts) {
    cfg = loadCfg();
    if (!cfg || !cfg.key) {
      if (DEMO) throw { message: 'This is a demo with a sample trip. To use this, choose \u201cDemo: sample trip \u00b7 add AI key\u201d and add your own key.' };
      openSettings(); throw { code: 'not_granted', message: 'Add an API key in AI settings first.' };
    }
    var o = { key: cfg.key, model: cfg.model || PROVIDERS[cfg.provider].model, web: !!(opts && opts.webSearch) && !!cfg.web, signal: opts && opts.signal };
    var text = await ask[cfg.provider](prompt + '\n\nReply with the JSON only, no other text.', o);
    return extractJSON(text);
  };

  var DB = 'tos.localdb';
  function rd() { try { return JSON.parse(localStorage.getItem(DB) || '{}'); } catch (e) { return {}; } }
  function wr(o) { localStorage.setItem(DB, JSON.stringify(o)); }
  var db = {
    doc: function (p) {
      return {
        set: async function (v) { var o = rd(); o[p] = v; wr(o); },
        get: async function () { var o = rd(); return { exists: !!o[p], data: function () { return o[p]; } }; }
      };
    },
    collection: function (p) {
      return {
        get: async function () {
          var o = rd(), depth = p.split('/').length + 1;
          return { metadata: { fromCache: false }, docs: Object.keys(o).filter(function (k) { return k.indexOf(p + '/') === 0 && k.split('/').length === depth; })
            .map(function (k) { return { id: k.split('/').pop(), data: function () { return o[k]; } }; }) };
        }
      };
    }
  };
  var user = { id: async function () { return 'local'; }, isOwner: async function () { return true; } };
  var downloads = {
    save: async function (a) {
      var url = URL.createObjectURL(a.data), link = document.createElement('a');
      link.href = url; link.download = a.filename; document.body.appendChild(link); link.click();
      setTimeout(function () { URL.revokeObjectURL(url); link.remove(); }, 1000);
    }
  };
  window.claude = {
    use: async function (n) {
      return n === 'sample' ? sample : n === 'db' ? db : n === 'user' ? user : n === 'downloads' ? downloads : null;
    }
  };

  // ---------- AI settings panel ----------
  var css = '.eng-ov{position:fixed;inset:0;z-index:99;background:rgba(5,6,10,.72);display:grid;place-items:center;font:14px/1.5 "Instrument Sans",system-ui,sans-serif;color:#ECE6DC}' +
    '.eng{width:min(460px,calc(100% - 32px));background:#10131b;border:1px solid rgba(255,255,255,.12);border-radius:18px;padding:22px 24px;box-shadow:0 30px 80px -20px #000}' +
    '.eng h2{font:600 26px/1.15 "Cormorant Garamond",Georgia,serif;margin:0 0 6px;color:#F6D7B5}.eng p{margin:0 0 14px;color:#ACA79E}' +
    '.eng label{display:block;margin:12px 0 4px;color:#CFC9BE}.eng input[type=text],.eng input[type=password]{width:100%;box-sizing:border-box;padding:10px 12px;border-radius:10px;border:1px solid rgba(255,255,255,.2);background:#0a0c12;color:#ECE6DC;font:inherit}' +
    '.eng .seg{display:flex;gap:6px}.eng .seg button{flex:1;padding:10px;border-radius:10px;border:1px solid rgba(255,255,255,.16);background:transparent;color:#CFC9BE;font:inherit;cursor:pointer;min-height:44px}' +
    '.eng .seg button.on{background:#E5A96D;color:#1C1209;border-color:#E5A96D}.eng .chk{display:flex;gap:8px;align-items:center;margin-top:12px}' +
    '.eng .act{display:flex;justify-content:space-between;gap:10px;margin-top:18px}.eng .act button{padding:10px 16px;border-radius:10px;font:inherit;cursor:pointer;min-height:44px;border:1px solid rgba(255,255,255,.16);background:transparent;color:#ECE6DC}' +
    '.eng .act .go{background:#E5A96D;color:#1C1209;border-color:#E5A96D;font-weight:600}.eng small{display:block;color:#8B909B;margin-top:6px}' +
    '.eng-pill{position:fixed;left:16px;bottom:120px;z-index:98;padding:8px 12px;border-radius:999px;background:rgba(10,12,18,.9);border:1px solid rgba(255,255,255,.14);color:#CFC9BE;font:13px "Instrument Sans",system-ui,sans-serif;cursor:pointer}' +
    '@media(max-width:980px){.eng-pill{left:8px;top:62px;bottom:auto;min-height:44px}body:has(.dtour) .eng-pill,body:has(.agent.open) .eng-pill,body:has([aria-modal=true]) .eng-pill{display:none}}' +
    '@media(max-width:600px){.eng-pill{max-width:calc(60vw - 12px);padding:8px 10px;font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}' +
    '.eng button:focus-visible,.eng input:focus-visible,.eng-pill:focus-visible{outline:2px solid #E5A96D;outline-offset:2px}';
  function el(tag, attrs, kids) {
    var e = document.createElement(tag);
    for (var k in (attrs || {})) { if (k === 'text') e.textContent = attrs[k]; else e.setAttribute(k, attrs[k]); }
    (kids || []).forEach(function (c) { e.appendChild(c); });
    return e;
  }
  function openSettings() {
    if (document.querySelector('.eng-ov')) return;
    var c = loadCfg() || { provider: 'claude', model: '', key: '', web: true };
    var prov = c.provider;
    var ov = el('div', { class: 'eng-ov', role: 'dialog', 'aria-modal': 'true', 'aria-labelledby': 'eng-t' });
    var box = el('div', { class: 'eng' });
    var seg = el('div', { class: 'seg', role: 'radiogroup', 'aria-label': 'AI provider' });
    var model = el('input', { type: 'text', id: 'eng-model', autocomplete: 'off' });
    var key = el('input', { type: 'password', id: 'eng-key', autocomplete: 'off', placeholder: 'Paste your API key' });
    var web = el('input', { type: 'checkbox', id: 'eng-web' });
    var help = el('small');
    key.value = c.key || ''; web.checked = c.web !== false;
    function paint() {
      seg.querySelectorAll('button').forEach(function (b) { var on = b.dataset.p === prov; b.className = on ? 'on' : ''; b.setAttribute('aria-checked', on); });
      model.placeholder = PROVIDERS[prov].model;
      if (c.provider !== prov) model.value = '';
      help.textContent = 'Get a key at ' + PROVIDERS[prov].keyHelp + '. API use is billed by that provider, separately from any chat subscription.';
    }
    Object.keys(PROVIDERS).forEach(function (p) {
      var b = el('button', { type: 'button', role: 'radio', 'data-p': p, text: PROVIDERS[p].name });
      b.onclick = function () { prov = p; paint(); };
      seg.appendChild(b);
    });
    model.value = c.model || '';
    var err = el('p', { role: 'alert', style: 'color:#F8B1A9;margin:10px 0 0' });
    var cancel = el('button', { type: 'button', text: loadCfg() ? 'Cancel' : 'Not now' });
    var save = el('button', { type: 'button', class: 'go', text: 'Save and reload' });
    cancel.onclick = function () { ov.remove(); };
    save.onclick = function () {
      if (!key.value.trim()) { err.textContent = 'Paste an API key first.'; key.focus(); return; }
      saveCfg({ provider: prov, model: model.value.trim(), key: key.value.trim(), web: web.checked });
      location.reload();
    };
    ov.onkeydown = function (e) { if (e.key === 'Escape') ov.remove(); };
    [
      el('h2', { id: 'eng-t', text: 'Choose your AI' }),
      el('p', { text: 'Travel OS works with Claude, GPT or Gemini on your own API key. The key stays in this browser and is sent only to the provider you choose.' }),
      el('label', { text: 'Provider' }), seg,
      el('label', { for: 'eng-model', text: 'Model (leave blank for the default)' }), model,
      el('label', { for: 'eng-key', text: 'API key' }), key, help,
      el('div', { class: 'chk' }, [web, el('label', { for: 'eng-web', text: 'Use live web search for events, fares, facts and entry rules', style: 'margin:0' })]),
      err,
      el('div', { class: 'act' }, [cancel, save])
    ].forEach(function (n) { box.appendChild(n); });
    ov.appendChild(box); document.body.appendChild(ov); paint(); key.focus();
  }
  window.TOS_ENGINE.openSettings = openSettings;
  function boot() {
    var st = el('style'); st.textContent = css; document.head.appendChild(st);
    var c = loadCfg();
    var pill = el('button', { type: 'button', class: 'eng-pill', text: c ? 'AI: ' + PROVIDERS[c.provider].name + (c.model ? ' \u00b7 ' + c.model : '') : DEMO ? 'Demo: sample trip \u00b7 add AI key' : 'Choose your AI' });
    pill.onclick = openSettings; document.body.appendChild(pill);
    if (!c && !DEMO) setTimeout(openSettings, 400);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
