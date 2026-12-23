// MACO TwinDesk — MACO 2.0 bridge actions for the Local API (shared/localapi.js, /v1/maco/*).
// Loaded by windows/main.js (one-to-one) and windows/mesh/main.js (Multi-device).
// The Local API is localhost-only, needs the per-run key from local-api.json and refuses browser
// requests (see docs/local-api.md), so only programs on this computer (MACO 2.0's
// maco/twindesk_bridge.py) can call these.
'use strict';

const APP = 'MACO TwinDesk';

// The TwinDesk Web side (the page an iPhone opens at http://twindesk.local: shared/web/webhub.js).
function webInfo(web) {
  let v = null;
  try { v = web && web.view ? web.view() : null; } catch (_) { v = null; }
  if (!v) return null;
  const l = v.running && v.links ? v.links : null;
  return {
    on: !!v.on,
    running: !!v.running,
    code: v.code || '',
    url: l ? (l.short || l.secure || l.plain) : '',
    short: l ? l.short || '' : '',
    secure: l ? l.secure || '' : '',
    plain: l ? l.plain || '' : '',
    qr: l ? l.qr || '' : '',
    host: l ? l.host || '' : '',
    port: l ? l.port || 0 : 0,
    ip: l ? l.ip || '' : '',
    allIps: l ? l.all || [] : [],
    devices: (v.devices || []).map((d) => ({
      id: d.id, name: d.name, os: d.os, model: d.model || '', online: !!d.online,
      ip: d.ip || '', remote: !!d.remote, watching: !!d.watching, pairedAt: d.pairedAt || null,
    })),
  };
}

// web: () => web  — the app assigns its web hub after the Local API is made, so read it through a getter.
function createMacoActions({ app, web, shell, status, extra }) {
  return {
    info: () => {
      const st = status ? status() : { connected: false, device: '' };
      const out = {
        app: APP, upstream: 'TwinDesk', version: app.getVersion(), platform: process.platform,
        connected: !!(st && st.connected), device: (st && st.device) || '',
        web: webInfo(web && web()),
      };
      if (extra) { try { Object.assign(out, extra()); } catch (_) {} }
      return out;
    },
    openWeb: () => {
      const w = webInfo(web && web());
      const url = (w && w.url) || 'http://twindesk.local/';
      try { shell.openExternal(url); } catch (e) { return { ok: false, url, error: e.message }; }
      return { ok: true, url };
    },
  };
}

module.exports = { APP, createMacoActions, webInfo };
