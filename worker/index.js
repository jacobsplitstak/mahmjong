// MahmJong on Cloudflare. Every file in dist/ is served as is, before this code runs.
// This code only answers /party/CODE, the shared table for "Play together", and hands anything else back to the files.
// Each party code gets its own Durable Object, a tiny server that holds that table and talks to every phone at it.
import { DurableObject } from 'cloudflare:workers';
import { hello, act, view, LIFE, CODE } from './room.mjs';

export default {
  async fetch(q, env) {
    const m = new URL(q.url).pathname.match(/^\/party\/([A-Z]{4})$/);
    if (!m || !CODE.test(m[1])) return env.ASSETS.fetch(q);
    if (q.headers.get('Upgrade') != 'websocket') return new Response('Open MahmJong to join a party.', { status: 426 });
    return env.TABLES.get(env.TABLES.idFromName(m[1])).fetch(q);
  }
};

export class Table extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    // phones send "ping" every 20 seconds so the connection stays open. Answering it doesn't wake the table up
    ctx.setWebSocketAutoResponse(new WebSocketRequestResponsePair('ping', 'pong'));
  }
  async load() { if (this.r === undefined) this.r = (await this.ctx.storage.get('r')) || null; return this.r }
  async fetch() {
    const [a, b] = Object.values(new WebSocketPair());
    this.ctx.acceptWebSocket(b);
    b.serializeAttachment({ key: '' });
    return new Response(null, { status: 101, webSocket: a });
  }
  keyOf(w) { try { return w.deserializeAttachment()?.key || '' } catch (e) { return '' } }
  // a phone counts as here if it spoke in the last minute. Phones ping every 20 seconds, and a dead battery never says goodbye
  online() {
    const now = Date.now();
    return this.ctx.getWebSockets().filter(w => {
      let t = 0; try { t = Math.max(w.deserializeAttachment()?.t || 0, this.ctx.getWebSocketAutoResponseTimestamp(w)?.getTime() || 0) } catch (e) {}
      return now - t < 60e3;
    }).map(w => this.keyOf(w)).filter(Boolean);
  }
  send(w, o) { try { w.send(JSON.stringify(o)) } catch (e) {} }
  push() {
    const r = this.r; if (!r) return;
    const on = this.online(); this.on = [...on].sort().join();
    const v = view(r, on);
    for (const w of this.ctx.getWebSockets()) { const k = this.keyOf(w); if (k) this.send(w, { t: 's', r: v, me: r.seats.findIndex(s => s && s.key == k) }) }
  }
  async save() {
    const r = this.r; r.v++; r.at = Date.now();
    if (r.step == 'over') { this.push(); await this.ctx.storage.deleteAll(); this.r = null; return }
    await this.ctx.storage.put('r', r);
    await this.ctx.storage.setAlarm(Date.now() + LIFE);
  }
  async webSocketMessage(w, raw) {
    if (typeof raw != 'string' || raw.length > 2000) return;
    let m; try { m = JSON.parse(raw) } catch (e) { return }
    const r = await this.load();
    if (m && m.t === 'hello') {
      const h = hello(r, m);
      if (h.err) { this.send(w, { t: 'err', e: h.err }); return }
      this.r = h.room; w.serializeAttachment({ key: m.key, t: Date.now() });
      await this.save(); this.push(); return;
    }
    const k = this.keyOf(w);
    if (k) try { w.serializeAttachment({ key: k, t: Date.now() }) } catch (e) {}
    if (!k || !r) { if (!r) this.send(w, { t: 'err', e: 'none' }); return }
    // a phone that has heard nothing for a while asks who is still here. Only tell the table if that changed:
    // a phone whose battery died never says goodbye, so nothing else would notice
    if (m && m.t === 'look') { if (this.online().sort().join() !== this.on) this.push(); return }
    // a message the rules can't read must never break the room
    let ch = 0; try { ch = act(r, k, m, this.online()) } catch (e) { ch = 0 }
    if (ch) { await this.save(); this.push() }
  }
  async webSocketClose(w) {
    try { w.serializeAttachment({ key: '' }) } catch (e) {}
    if (await this.load()) this.push();
  }
  async webSocketError(w) { return this.webSocketClose(w) }
  // 12 hours after the last tap the table is cleared away
  async alarm() {
    await this.ctx.storage.deleteAll(); this.r = null;
    for (const w of this.ctx.getWebSockets()) { this.send(w, { t: 'err', e: 'none' }); try { w.close(1000, 'ended') } catch (e) {} }
  }
}
