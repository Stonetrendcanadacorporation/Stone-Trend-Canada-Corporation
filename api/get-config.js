/**
 * Vercel serverless: public site config for the frontend.
 * The displayed/fallback form address is always info@stonetrendcanada.com.
 */
const FORM_EMAIL = 'info@stonetrendcanada.com';

module.exports = async (req, res) => {
  res.setHeader('Content-Type', 'application/json');
  res.setHeader('Access-Control-Allow-Origin', '*');

  if (req.method !== 'GET') {
    res.setHeader('Allow', 'GET');
    return res.status(405).json({ error: 'Method not allowed' });
  }

  return res.status(200).json({
    formEmail: FORM_EMAIL,
  });
};
