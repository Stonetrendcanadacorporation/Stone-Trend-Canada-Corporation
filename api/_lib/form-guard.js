/**
 * Checks that run before a form submission is allowed to become an email:
 * who is asking, how often, how big, and what the attached file really is.
 */
const MAX_FILE = 4 * 1024 * 1024; // the page promises "one file, up to 4 MB"
const MAX_BODY = MAX_FILE + 400 * 1024;

const WINDOW_MS = 10 * 60 * 1000;
const MAX_PER_WINDOW = 3;
const hits = new Map();

// Only our own pages may post here. Previews work too, because the page and the endpoint share one host.
function sameSite(req) {
  let from = '';
  try { from = new URL(req.headers.origin || req.headers.referer || '').host.toLowerCase(); } catch (e) { return false; }
  const host = String(req.headers['x-forwarded-host'] || req.headers.host || '').toLowerCase();
  return from === host || from === 'stonetrendcanada.com' || from === 'www.stonetrendcanada.com';
}

// First line of defence against floods from one address. Each server instance keeps its own count,
// so the Vercel Firewall rate limit is the one that holds across all of them.
function tooMany(req, now = Date.now()) {
  const ip = String(req.headers['x-real-ip'] || req.headers['x-forwarded-for'] || 'unknown').split(',')[0].trim();
  if (hits.size > 5000) for (const [k, v] of hits) if (now - v.start > WINDOW_MS) hits.delete(k);
  if (hits.size > 20000) hits.clear();
  const h = hits.get(ip);
  if (!h || now - h.start > WINDOW_MS) { hits.set(ip, { start: now, n: 1 }); return false; }
  h.n += 1;
  return h.n > MAX_PER_WINDOW;
}

class FormError extends Error {
  constructor(status, message) { super(message); this.status = status; }
}

async function readForm(req) {
  const type = String(req.headers['content-type'] || '');
  if (!/^multipart\/form-data;/i.test(type) || type.length > 200) throw new FormError(415, 'Invalid form data.');
  if (Number(req.headers['content-length'] || 0) > MAX_BODY) throw new FormError(413, 'That file is over the 4 MB limit.');
  const chunks = [];
  let size = 0;
  for await (const chunk of req) {
    size += chunk.length;
    if (size > MAX_BODY) throw new FormError(413, 'That file is over the 4 MB limit.');
    chunks.push(chunk);
  }
  let form;
  try {
    form = await new Response(Buffer.concat(chunks), { headers: { 'content-type': type } }).formData();
  } catch (e) {
    throw new FormError(400, 'Invalid form data.');
  }
  const fields = Object.create(null);
  let file = null;
  let count = 0;
  for (const [name, value] of form) {
    if (++count > 100) throw new FormError(400, 'Invalid form data.');
    if (typeof value !== 'string') {
      if (name === 'attachment' && value.size > 0) {
        if (file) throw new FormError(400, 'Please attach one file only.');
        if (value.size > MAX_FILE) throw new FormError(413, 'That file is over the 4 MB limit.');
        file = { name: value.name, content: Buffer.from(await value.arrayBuffer()) };
      }
      continue;
    }
    const text = clean(value, LONG.has(name) ? 8000 : 300);
    // Checkbox groups (e.g. project-type) send one field per ticked box: keep them all.
    fields[name] = fields[name] && text ? `${fields[name]}, ${text}`.slice(0, 8000) : text || fields[name] || '';
  }
  return { fields, file };
}

const LONG = new Set(['details', 'partner-notes', 'measurements', 'materials-preference']);

// Drops control characters and the invisible ones that can disguise text or reverse a file name, and caps the length.
function clean(value, max) {
  const text = value.replace(/\r\n?/g, '\n').replace(/[\u0000-\u0008\u000b-\u001f\u007f-\u009f\u200b\u200e\u200f\u202a-\u202e\u2066-\u2069\ufeff]/g, '');
  return text.length > max ? `${text.slice(0, max)} [cut: too long]` : text;
}

// What the file is, read from its own bytes. The name and type the sender claims are never trusted.
function sniff(b) {
  const at = (hex, i = 0) => b.length >= i + hex.length / 2 && b.subarray(i, i + hex.length / 2).toString('hex') === hex;
  const ascii = (i, n) => b.subarray(i, i + n).toString('latin1');
  if (at('ffd8ff')) return 'jpg';
  if (at('89504e470d0a1a0a')) return 'png';
  if (/^GIF8[79]a$/.test(ascii(0, 6))) return 'gif';
  if (ascii(0, 4) === 'RIFF' && ascii(8, 4) === 'WEBP') return 'webp';
  if (ascii(4, 4) === 'ftyp') {
    const brands = ascii(8, 32);
    if (/^(heic|heix|heim|heis|hevc|hevx|mif1|msf1)/.test(brands)) return /avif/.test(brands) ? 'avif' : 'heic';
    if (/^(avif|avis)/.test(brands)) return 'avif';
    return '';
  }
  if (at('49492a00') || at('4d4d002a')) return 'tif';
  if (at('424d') && b.length > 54 && b.readUInt32LE(6) === 0) return 'bmp';
  if (at('255044462d')) return 'pdf';
  if (at('504b0304') && b.includes('word/document.xml') && !b.includes('vbaProject')) return 'docx';
  return '';
}

function safeAttachment(file) {
  const ext = sniff(file.content);
  if (!ext) throw new FormError(400, 'We can only accept a photo, a PDF or a Word .docx file. Please choose a different file, or leave it out and email it to us.');
  const base = clean(String(file.name || ''), 200).split(/[\\/]/).pop().replace(/\.[^.]*$/, '')
    .replace(/[^\p{L}\p{N} _-]+/gu, ' ').replace(/\s+/g, ' ').trim().slice(0, 60) || 'attachment';
  return { filename: `${base}.${ext}`, content: file.content };
}

const EMAIL = /^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]{1,64}@(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z]{2,24}$/;
const isEmail = (v) => v.length <= 254 && EMAIL.test(v) && !/\.\.|^\.|\.@/.test(v);

module.exports = { sameSite, tooMany, readForm, safeAttachment, isEmail, FormError, sniff };
