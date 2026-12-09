/**
 * POST /api/inquiry —— 询盘表单 -> 钉钉群机器人
 *
 * 为什么要有这一层：
 * 钉钉自定义机器人的 webhook 不返回跨域头，浏览器直接 POST 会被 CORS 拦截。
 * 所以由 Pages Function 在服务端转发，同时把 webhook 与加签密钥藏在环境变量里，
 * 不暴露在前端源码中。
 *
 * 需要在 Cloudflare Pages 项目 -> Settings -> Environment variables 配置：
 *   DINGTALK_WEBHOOK  必填，形如 https://oapi.dingtalk.com/robot/send?access_token=xxxx
 *   DINGTALK_SECRET   选填，机器人开启「加签」时填 SEC 开头的字符串
 *   DINGTALK_KEYWORD  选填，机器人安全设置用「自定义关键词」时填该关键词（会自动拼在消息顶部）
 *
 * 未配置 DINGTALK_WEBHOOK 时接口返回 503，前端会提示直接致电，不会假装提交成功。
 */

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' },
  });

const clip = (v, max) => String(v == null ? '' : v).trim().slice(0, max);

/** 只允许本站页面发起，挡掉直接 curl/脚本刷接口 */
const ALLOWED_ORIGINS = [
  'https://gdshiyu.com',
  'https://www.gdshiyu.com',
];
function fromOurSite(request) {
  const origin = request.headers.get('Origin') || '';
  const referer = request.headers.get('Referer') || '';
  const ok = (u) =>
    ALLOWED_ORIGINS.includes(u) ||
    /^https:\/\/[a-z0-9-]+\.gdshiyu-site\.pages\.dev$/.test(u);
  if (origin) return ok(origin);
  if (referer) {
    try { return ok(new URL(referer).origin); } catch (e) { return false; }
  }
  return false;
}

/** 同 IP 60 秒只放行一次；KV 未绑定时不阻断（fail open，避免误伤真实客户） */
async function rateLimited(env, ip) {
  const kv = env.INQUIRY_KV;
  if (!kv || !ip) return false;
  const key = `rl:${ip}`;
  try {
    if (await kv.get(key)) return true;
    await kv.put(key, String(Date.now()), { expirationTtl: 60 });
    return false;
  } catch (e) {
    return false;
  }
}

async function dingSign(secret, timestamp) {
  const enc = new TextEncoder();
  const key = await crypto.subtle.importKey(
    'raw', enc.encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']
  );
  const sig = await crypto.subtle.sign('HMAC', key, enc.encode(`${timestamp}\n${secret}`));
  return btoa(String.fromCharCode(...new Uint8Array(sig)));
}

export async function onRequestPost({ request, env }) {
  if (!fromOurSite(request)) {
    return json({ ok: false, error: '来源校验未通过' }, 403);
  }

  let data;
  try {
    data = await request.json();
  } catch (e) {
    return json({ ok: false, error: '请求格式不正确' }, 400);
  }

  const name = clip(data.name, 40);
  const phone = clip(data.phone, 30);
  const category = clip(data.category, 40);
  const size = clip(data.size, 60);
  const qty = clip(data.qty, 40);
  const message = clip(data.message, 800);

  if (!name) return json({ ok: false, error: '请填写称呼' }, 400);
  if (!/^1[3-9]\d{9}$|^0\d{2,3}-?\d{7,8}$|^\+?\d{7,15}$/.test(phone)) {
    return json({ ok: false, error: '联系电话格式不正确' }, 400);
  }

  const webhook = env.DINGTALK_WEBHOOK;
  if (!webhook) {
    return json({ ok: false, error: '后端未配置钉钉机器人，请直接致电 136-9042-2446' }, 503);
  }

  const ip0 = request.headers.get('CF-Connecting-IP') || '';
  if (await rateLimited(env, ip0)) {
    return json({ ok: false, error: '60 秒内已提交过一次，请稍后再试，急单直接致电 136-9042-2446' }, 429);
  }

  let url = webhook;
  if (env.DINGTALK_SECRET) {
    const ts = Date.now();
    const sign = await dingSign(env.DINGTALK_SECRET, ts);
    url += `&timestamp=${ts}&sign=${encodeURIComponent(sign)}`;
  }

  const now = new Date(Date.now() + 8 * 3600 * 1000).toISOString().replace('T', ' ').slice(0, 16);
  const ip = request.headers.get('CF-Connecting-IP') || '-';
  const referer = clip(request.headers.get('Referer') || '-', 120);
  const kw = env.DINGTALK_KEYWORD ? `【${env.DINGTALK_KEYWORD}】\n` : '';
  const row = (k, v) => (v ? `- **${k}**：${v}\n` : '');

  const text =
    kw +
    `### 官网新询盘\n\n` +
    row('称呼', name) +
    row('电话', phone) +
    row('类别', category) +
    row('尺寸', size) +
    row('数量', qty) +
    row('需求', message) +
    `\n> 时间 ${now}｜IP ${ip}\n> 来源 ${referer}`;

  try {
    const resp = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        msgtype: 'markdown',
        markdown: { title: `官网新询盘：${name} ${phone}`, text },
      }),
    });
    const out = await resp.json().catch(() => ({}));
    if (out.errcode !== 0) {
      return json({ ok: false, error: `钉钉返回错误 ${out.errcode || resp.status}` }, 502);
    }
    return json({ ok: true });
  } catch (e) {
    return json({ ok: false, error: '发送失败，请直接致电' }, 502);
  }
}

export async function onRequestGet() {
  return json({ ok: false, error: '请使用 POST' }, 405);
}
