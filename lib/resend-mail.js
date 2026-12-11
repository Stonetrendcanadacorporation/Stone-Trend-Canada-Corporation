/**
 * Shared email helper for the serverless functions in api/ (sends through Resend).
 *
 * Vercel environment variables:
 *   RESEND_API_KEY      from resend.com → API Keys (needed to send anything)
 *   RESEND_FROM_EMAIL   sender, e.g. Stone Trend <noreply@yourdomain.com> (its domain must be verified in Resend)
 *   FORM_EMAIL          inbox that receives submissions (default: owenkoja@stonetrend.ca)
 */
const { Resend } = require('resend');

const DEFAULT_FORM_EMAIL = 'owenkoja@stonetrend.ca';
// Resend's shared test sender. It only delivers to the Resend account's own address,
// so set RESEND_FROM_EMAIL to an address on a verified domain for real use.
const DEFAULT_FROM_EMAIL = 'Stone Trend <onboarding@resend.dev>';

let client = null;

function getClient() {
  const apiKey = (process.env.RESEND_API_KEY || '').trim();
  if (!apiKey) {
    throw new Error('Email not configured. Set RESEND_API_KEY in Vercel.');
  }
  if (!client) {
    client = new Resend(apiKey);
  }
  return client;
}

function getFormRecipient() {
  return (process.env.FORM_EMAIL || DEFAULT_FORM_EMAIL).trim();
}

function getSender() {
  return (process.env.RESEND_FROM_EMAIL || DEFAULT_FROM_EMAIL).trim();
}

/**
 * Sends one email. Throws if Resend rejects it, so callers can answer with an error.
 * @param {{to: string|string[], subject: string, text?: string, html?: string,
 *          replyTo?: string, attachments?: {filename: string, content: Buffer}[]}} message
 */
async function sendEmail({ to, subject, text, html, replyTo, attachments }) {
  const payload = { from: getSender(), to, subject };
  if (text) payload.text = text;
  if (html) payload.html = html;
  if (replyTo) payload.replyTo = replyTo;
  if (attachments && attachments.length) payload.attachments = attachments;

  const { data, error } = await getClient().emails.send(payload);
  if (error) {
    throw new Error(error.message || 'The email service could not send this message.');
  }
  return data;
}

module.exports = { sendEmail, getFormRecipient };
