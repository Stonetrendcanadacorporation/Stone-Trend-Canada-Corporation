/**
 * Email helper for api/send-form.js. Talks to Resend's web API directly, so the site has no npm packages to keep patched.
 * Files in a folder that starts with "_" are never served or turned into an endpoint by Vercel.
 *
 * Vercel environment variables:
 *   RESEND_API_KEY      from resend.com → API Keys (needed to send anything; never put it in this repository)
 *   RESEND_FROM_EMAIL   sender, e.g. Stone Trend <quotes@stonetrendcanada.com>
 *                       (its domain must be verified in Resend)
 */
const ENDPOINT = 'https://api.resend.com/emails';

// Every quote and partner submission is delivered to this inbox.
const FORM_RECIPIENT = 'info@stonetrendcanada.com';

// Resend's shared test sender. It only delivers to the Resend account's own address,
// so set RESEND_FROM_EMAIL to an address on a verified domain for real use.
const DEFAULT_FROM_EMAIL = 'Stone Trend <onboarding@resend.dev>';

const apiKey = () => (process.env.RESEND_API_KEY || '').trim();

function isConfigured() {
  return apiKey() !== '';
}

function getFormRecipient() {
  return FORM_RECIPIENT;
}

/**
 * Sends one plain-text email. Throws if Resend rejects it, so callers can answer with an error.
 * @param {{to: string, subject: string, text: string, replyTo?: string,
 *          attachments?: {filename: string, content: Buffer}[]}} message
 */
async function sendEmail({ to, subject, text, replyTo, attachments }) {
  if (!isConfigured()) throw new Error('RESEND_API_KEY is not set in Vercel');
  const payload = { from: (process.env.RESEND_FROM_EMAIL || DEFAULT_FROM_EMAIL).trim(), to: [to], subject, text };
  if (replyTo) payload.reply_to = replyTo;
  if (attachments && attachments.length) {
    payload.attachments = attachments.map((a) => ({ filename: a.filename, content: a.content.toString('base64') }));
  }
  const res = await fetch(ENDPOINT, {
    method: 'POST',
    headers: { Authorization: `Bearer ${apiKey()}`, 'Content-Type': 'application/json', 'User-Agent': 'stonetrendcanada.com' },
    body: JSON.stringify(payload),
    signal: AbortSignal.timeout(20000),
  });
  if (!res.ok) {
    const detail = await res.json().catch(() => ({}));
    throw new Error(`Resend answered ${res.status}: ${detail.message || 'no detail'}`);
  }
}

module.exports = { sendEmail, getFormRecipient, isConfigured };
