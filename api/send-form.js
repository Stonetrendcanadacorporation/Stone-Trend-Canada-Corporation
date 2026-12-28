/**
 * Vercel serverless: quote and partner form submissions, emailed to info@stonetrendcanada.com through Resend.
 * Checks on the sender, size, rate and attached file live in _lib/form-guard.js; settings in _lib/resend-mail.js.
 */
const { sendEmail, getFormRecipient, isConfigured } = require('./_lib/resend-mail');
const { sameSite, tooMany, readForm, safeAttachment, isEmail, FormError } = require('./_lib/form-guard');

function dash(value) {
  const text = (value || '').trim();
  return text || '—';
}

function oneLine(value) {
  return (value || '').replace(/\s+/g, ' ').trim();
}

// One reliable way to reach the visitor is enough: a phone number, an email, or both.
function validateQuote(fields) {
  const name = oneLine(fields.name);
  const phone = oneLine(fields.phone);
  const email = oneLine(fields.email);
  if (!name) return 'Please add your name.';
  if (!oneLine(fields.location)) return 'Please add your city or postal code.';
  if (!phone && !email) return 'Please add a phone number or an email so we can reply.';
  if (email && !isEmail(email)) return 'That email address does not look right.';
  if (phone && phone.replace(/\D/g, '').length < 7) return 'That phone number looks too short.';
  if (!oneLine(fields.consent)) return 'Please tick the box to agree to be contacted about your project.';
  return '';
}

function validatePartner(fields) {
  const email = oneLine(fields['partner-email']);
  if (!oneLine(fields['partner-company'])) return 'Please add your company name.';
  if (!oneLine(fields['partner-contact-name'])) return 'Please add your name.';
  if (!isEmail(email)) return 'Please add a valid email address.';
  if (!oneLine(fields.consent)) return 'Please tick the box to agree to be contacted about your application.';
  return '';
}

// Where the lead came from (campaign tags or referrer), sent by js/track.js. Facts about the visit only, never personal details.
function sourceLines(fields) {
  const get = (k) => oneLine(fields['src_' + k]).slice(0, 120);
  const channel = get('channel');
  if (!channel) return [];
  const lines = ['', 'Where this lead came from:', `Channel: ${channel}`];
  const detail = [['Source', 'source'], ['Medium', 'medium'], ['Campaign', 'campaign'], ['Landing page', 'landing_page'], ['Page when submitted', 'page']];
  detail.forEach(([label, key]) => { if (get(key)) lines.push(`${label}: ${get(key)}`); });
  if (get('first_channel')) {
    lines.push(`First visit: ${get('first_channel')}${get('first_source') ? ' / ' + get('first_source') : ''}${get('first_campaign') ? ' / ' + get('first_campaign') : ''}${get('first_visit') ? ' on ' + get('first_visit') : ''}`);
  }
  return lines;
}

function buildQuoteEmail(fields) {
  const name = oneLine(fields.name);
  const reference = /^ST-\d{6}-[A-Z0-9]{4}$/.test(oneLine(fields.reference)) ? oneLine(fields.reference) : '';
  const budget = fields.budget === 'Custom amount' && oneLine(fields['budget-custom'])
    ? `Custom amount: $${oneLine(fields['budget-custom'])}`
    : fields.budget;
  const subject = `Stone Trend – Project submission${name ? ` from ${name}` : ''}${reference ? ` [${reference}]` : ''}`;
  const lines = [
    'Project submission from Stone Trend website',
    reference ? `Reference number: ${reference}` : null,
    '',
    `Name: ${dash(fields.name)}`,
    `Phone: ${dash(fields.phone)}`,
    `Email: ${dash(fields.email)}`,
    `City or postal code: ${dash(fields.location)}`,
    `Project type: ${dash(fields['project-type'])}`,
    oneLine(fields.material) ? `Preferred material: ${oneLine(fields.material)}` : null,
    oneLine(fields.product) ? `Selected product: ${oneLine(fields.product)}` : null,
    oneLine(fields['project-type-other']) ? `Other project: ${oneLine(fields['project-type-other'])}` : null,
    `Budget: ${dash(budget)}`,
    `Timeline: ${dash(fields.timeline)}`,
    `Agreed to be contacted: ${fields.consent ? 'Yes' : 'No'}`,
    '',
    'Project details:',
    dash(fields.details),
    '',
  ];
  // Fields from the earlier version of the form, in case an old copy of the page is still open.
  if (oneLine(fields.company)) lines.push(`Company: ${oneLine(fields.company)}`, '');
  if (oneLine(fields.measurements)) lines.push('Measurements & scope:', fields.measurements.trim(), '');
  if (oneLine(fields['materials-preference'])) lines.push('Material preferences:', fields['materials-preference'].trim(), '');
  lines.push(...sourceLines(fields));
  lines.push('', '(If the visitor attached a file, it is included with this email. Open files from people you do not know with care.)');

  return {
    subject,
    text: lines.filter((line) => line !== null).join('\n'),
    replyTo: oneLine(fields.email) || undefined,
  };
}

function buildPartnerEmail(fields) {
  const company = dash(oneLine(fields['partner-company']));
  const contactName = dash(oneLine(fields['partner-contact-name']));
  const subject = `Stone Trend – Partner inquiry${company !== '—' ? ` from ${company}` : contactName !== '—' ? ` from ${contactName}` : ''}`;
  const text = [
    'Partner inquiry from Stone Trend website',
    '',
    `Company: ${company}`,
    `Primary contact: ${contactName}`,
    `Email: ${dash(fields['partner-email'])}`,
    `Phone: ${dash(fields['partner-phone'])}`,
    `Trade / service category: ${dash(fields['partner-trade-type'])}`,
    `Service area: ${dash(fields['partner-service-area'])}`,
    `Agreed to be contacted: ${fields.consent ? 'Yes' : 'No'}`,
    '',
    'Website / social links:',
    dash(fields['partner-website']),
    '',
    'Notes about company:',
    dash(fields['partner-notes']),
  ].join('\n');

  return {
    subject,
    text,
    replyTo: oneLine(fields['partner-email']) || undefined,
  };
}

module.exports = async (req, res) => {
  res.setHeader('Cache-Control', 'no-store');
  const fail = (status, error) => res.status(status).json({ ok: false, error });

  if (req.method !== 'POST') {
    res.setHeader('Allow', 'POST');
    return fail(405, 'Method not allowed');
  }
  if (!sameSite(req)) return fail(403, 'Please send this from the form on our website.');
  if (tooMany(req)) {
    res.setHeader('Retry-After', '600');
    return fail(429, 'You have sent a few requests already. Please wait ten minutes and try again, or call us at +1 (905) 512-5163.');
  }

  try {
    const { fields, file } = await readForm(req);
    const done = () => res.status(200).json({ ok: true, message: 'Thank you. Your submission has been sent.' });

    // Spam trap: people never see the "website" box on the forms, so only bots fill it in.
    if (oneLine(fields.website)) return done();

    const kinds = { quote: [validateQuote, buildQuoteEmail], partner: [validatePartner, buildPartnerEmail] };
    const kind = Object.prototype.hasOwnProperty.call(kinds, oneLine(fields.form_type)) ? kinds[oneLine(fields.form_type)] : null;
    if (!kind) return fail(400, 'Unknown form type');
    const problem = kind[0](fields);
    if (problem) return fail(400, problem);

    const mail = kind[1](fields);
    const attachments = file && fields.form_type === 'quote' ? [safeAttachment(file)] : [];
    if (!isConfigured()) {
      console.error('send-form: RESEND_API_KEY is not set in Vercel, so this submission could not be emailed.');
      return fail(503, 'Our form cannot send right now. Please email or call us.');
    }
    await sendEmail({ to: getFormRecipient(), subject: mail.subject.slice(0, 200), text: mail.text, replyTo: mail.replyTo, attachments });
    return done();
  } catch (err) {
    if (err instanceof FormError) return fail(err.status, err.message);
    // Say what broke, never who was writing: addresses are stripped before anything reaches the log.
    console.error('send-form:', String((err && err.message) || err).replace(/\S+@\S+/g, '[address]').slice(0, 300));
    return fail(500, 'Could not send email. Please try again or email us directly.');
  }
};
