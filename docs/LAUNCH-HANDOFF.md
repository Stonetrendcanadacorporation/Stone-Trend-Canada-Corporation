# Stone Trend Canada: launch handoff

Everything below is something only you can do (accounts, credentials, business facts, approvals). The website changes that could be done and checked from the repository are already on the `launch-prep` branch. Nothing has been published to production, and no account, DNS or listing has been touched.

## 1. Publishing this work

- Production deploys from `main`. The launch work and the ten rewritten city pages are on `main`. The homepage hero is the original full-screen scroll-through 3D kitchen again (the framed "View it" square was taken out at the owner's request, 2026-12-14); the Dekton removal stays.
- The quote form sends email through Resend using three variables that exist only in Vercel: `RESEND_API_KEY`, `RESEND_FROM_EMAIL`, `FORM_EMAIL`. They were not touched. Check all three are set for Production. If `FORM_EMAIL` is missing, the code falls back to `owenkoja@stonetrend.ca`, which is not the address on the website (`info@stonetrendcanada.com`).
- `RESEND_FROM_EMAIL` must use a domain verified in Resend. The default test sender only delivers to the Resend account owner's own address.
- Delivery has NOT been verified. The form was tested with a stand-in for the mail service so no fake lead was sent. After going live, submit one real test quote from your phone and confirm it arrives, with the "Where this lead came from" lines and the attached photo.

## 2. Still to confirm (business facts I cannot verify)

Confirmed by you on 2026-12-14 and now on the site: 8,000+ completed installations, 10+ years of experience, and the residential warranty wording. The homepage testimonials are left as they are. Nothing below was invented: these are existing statements that still need your yes, or a change.

1. **Pricing.** The Signature rate of $55 per sq. ft. is provisional. Also confirm what each starting rate includes (material, fabrication, templating, installation, delivery) and any minimum project size or mandatory charge. The estimator and cost page say only that the written quotation itemizes this.
2. **Supplier and brand names.** The homepage brand strip (27 names) and the quartz slabs page list brands "subject to availability". Confirm each is a relationship you can state. The three collection cards on the calculator and kitchen pages now name Lucent Quartz, HanStone, Caesarstone and Silestone, in wording the owner supplied on 14 December 2026; the rest of the brand strip is still to confirm.
3. **Opening hours** in the contact section and structured data: Mon to Fri 10:00 to 18:00, Sat 10:00 to 17:00, Sun closed. Confirm these are the hours you take calls and appointments, since the showroom is by appointment only.
4. **In-home consultations** "where we bring selected samples" (city pages). Confirm this is what happens.
5. **Privacy policy.** I added one paragraph about campaign-source tracking and updated the date. Have it reviewed against your own advice on Canadian privacy law and your plan for a cookie or consent notice.
6. **Condo guide** (The Stone Journal). It lists general questions to ask a building. It states no Stone Trend policy beyond templating on site after cabinets are installed and cutting before delivery. Confirm those two.

The installations and years figures live in `scripts/site-config.json` (`stats`). The note under them on the homepage says they reflect the team's combined experience, including previous and current operations. Keep or reword that note as you prefer.

## 3. Domain and search engines

- The sitemap, canonical tags, robots.txt and structured data currently use the Vercel address. When you choose the final domain: set `site_url` in `scripts/seo.config.json` (or the `SITE_URL` environment variable at build), run `bash scripts/build-site.sh`, commit and deploy. DNS and domain settings were not changed.
- Pick one version (with or without `www`) in Vercel and redirect the other to it.
- Optional once the domain is live: add `{ "source": "/index.html", "destination": "/", "permanent": true }` to `redirects` in `vercel.json`, so `/` and `/index.html` are one page. Canonical tags already point to `/`. Vercel allows 2,048 redirects and about 2,000 are in use, so keep the list tight.
- **Vercel:** add the domain under Domains, confirm HTTPS, confirm the three environment variables above.
- **Google Search Console:** add the domain as a Domain property (DNS verification), then submit `https://YOUR-DOMAIN/sitemap.xml` (an index of 14 sitemaps, 1,544 pages). Inspect the homepage, quartz countertops, waterfall islands, countertop cost and the city pages, and request indexing.
- **Bing Webmaster Tools:** import from Search Console, submit the same sitemap.

## 4. Analytics (GA4)

The site reuses nothing from before: there was no analytics. `js/track.js` is installed on every page and sends nothing anywhere until you add a GA4 measurement ID.

1. In GA4 create a property and a Web data stream for the final domain. Copy the Measurement ID (looks like `G-ABC123XYZ9`).
2. Paste it into `analytics.ga4_measurement_id` in `scripts/site-config.json`, run `bash scripts/build-site.sh`, commit and deploy. The build adds the Google addresses to the Content-Security-Policy only when an ID is set.
3. In GA4 Admin, mark these events as key events: `quote_submit`, `click_to_call`, `calculator_to_quote`, `appointment_request`.
4. Register these event parameters as custom dimensions so reports can split by them: `lead_channel`, `lead_source`, `lead_medium`, `lead_campaign`, `request_type`, `contact_method`, `link_location`, `has_attachment`, `from_calculator`.
5. Counted events: `quote_submit` fires only after the server accepts the form (never on a click, a failed send or a spam-trap submission). `quote_submit_error` records failures. `click_to_call` and `click_email` record taps. `calculator_to_quote` records the estimator button. `appointment_request` fires when a consultation or showroom request is submitted.
6. No names, phone numbers, emails, postal codes or typed project details are sent. The page address sent to Google carries only the `utm_` campaign tags. Google signals and ad personalization are switched off in the tracking code.

## 5. Tracking links for every listing

Use these on each profile so traffic stays separate. Replace `YOUR-DOMAIN` with the final domain. The source is remembered across the visit and attached to every quote request.

- Google Business Profile website link: `https://YOUR-DOMAIN/?utm_source=google&utm_medium=organic&utm_campaign=gbp`
- Google Business Profile appointment link: `https://YOUR-DOMAIN/index.html?utm_source=google&utm_medium=organic&utm_campaign=gbp-appointment#quote`
- Facebook Marketplace listings: `https://YOUR-DOMAIN/?utm_source=facebook&utm_medium=marketplace&utm_campaign=countertops`
- Facebook page: `https://YOUR-DOMAIN/?utm_source=facebook&utm_medium=social&utm_campaign=page`
- HomeStars: `https://YOUR-DOMAIN/?utm_source=homestars&utm_medium=directory&utm_campaign=profile`
- Houzz: `https://YOUR-DOMAIN/?utm_source=houzz&utm_medium=directory&utm_campaign=profile`
- Bing Places: `https://YOUR-DOMAIN/?utm_source=bing&utm_medium=organic&utm_campaign=bing-places`
- Apple Business Connect: `https://YOUR-DOMAIN/?utm_source=apple&utm_medium=organic&utm_campaign=apple-business-connect`
- Google Ads (later): `https://YOUR-DOMAIN/?utm_source=google&utm_medium=cpc&utm_campaign=NAME-OF-CAMPAIGN`
- Plain Google search, with no tag, is recognised from the referrer and reported as `google_search`. Visitors with no referrer are `direct`.

## 6. Business details to use on every listing

Use identical wording everywhere (Google Business Profile, HomeStars, Houzz, Bing Places, Apple Business Connect, Facebook, any directory).

- Business name: Stone Trend Canada Corporation (trade name: Stone Trend)
- Phone: +1 (905) 512-5163
- Email: info@stonetrendcanada.com
- Website: the final domain
- What we do: residential stone countertops, waterfall islands, backsplashes, bathroom vanities, porcelain shower walls and kitchen cabinets, fabricated and installed across Toronto and the GTA
- Short description: "Custom stone countertops, waterfall islands and backsplashes. Fabricated and installed across Toronto and the GTA. Complimentary in-home consultations and private showroom viewings by appointment."
- Address wording: "Scarborough, Ontario. Private showroom viewings and in-home consultations by appointment only. Location shared when you book." Decide once whether a street address is shown on listings, and use the same choice everywhere. Do not list the showroom as open to walk-ins.
- Hours: as confirmed in section 2.
- Only describe services and areas you actually cover. Match the city list on the site: Toronto, Scarborough, Mississauga, Brampton, Vaughan, Markham, Richmond Hill, Pickering, Ajax, Whitby.

Account creation, verification (postcards, calls, video), publishing and any paid plans are yours to complete. I have not created or changed any account or listing.

## 7. Photos and credits to gather

- **Project facts:** `docs/project-photo-facts.csv` lists 24 gallery photos with the facts that can be read from each photo (project type, what the surface looks like, what was fabricated, the visible edge, whether work was still in progress). Columns marked OWNER ONLY are what a photo cannot show: city or neighbourhood, house or condo, stone material and brand and colour name, thickness, year, and permission to publish with a photo credit. Photos 3 and 13 look like the same fireplace wall, and photos 7 and 11 look like the same kitchen. I did not build individual project pages: without the owner-only facts they would repeat what the gallery already says.
- **Partner credits:** names of designers, builders, cabinet makers or suppliers you may credit, in writing.
- **New photography:** finished kitchens from two angles, a waterfall island close-up showing the vein match, a full-height backsplash, a vanity, the workshop (CNC and waterjet), the team, and the logo and a cover image for each profile.
- **Reviews:** the existing homepage testimonials are left as they are. Reviews on Google, HomeStars and Houzz can be added whenever you are ready; use customers' real words and never edit or invent one.

## 8. Seeing which sources bring booked jobs

Each quote email now ends with "Where this lead came from" (channel, source, medium, campaign, landing page, first visit). Log each lead in the Stone Trend lead tracker sheet: date, source from the email, qualified yes or no, quote sent, booked, job value. Its summary tab shows qualified requests and booked jobs by source, so Facebook Marketplace, Google Search, Google Maps / Business Profile and directories stay separate.

## 9. What was changed (for the record)

- Quote form: phone or email (one is enough, checked in the browser and on the server); photo and drawing upload is visible; city, product and estimator details still carry through; spam protection kept.
- Phone action bar (Call, Get a Quote, Materials) on every page on phones.
- Cost Calculator is its own menu item: in the top bar on wide screens (1366 px and up), at the top of the phone and tablet menu, and always inside the Services dropdown. At widths in between it stays in the dropdown so the header never wraps to two lines.
- Cost calculator results: the three collections (Essential, Signature, Prestige) show side by side at the visitor's area, each with its total and the exact difference from the lowest rate. Selecting a column, or a card above, chooses the collection carried into the quote request. The collection cards above it also stay three across on phones (compact row, with the selected collection's description on one line beneath). The same layout is on the kitchen countertops page and the cost page.
- Homepage figures: 8,000+ completed installations and 10+ years, as you confirmed.
- New pages: Quartz Countertops (service), Countertop Cost estimator page (same calculator as the kitchen page), Condo countertop installation guide. The quartz slabs page is now the browse-the-collection page.
- Quote-preparation block (what we handle, how to prepare, in-home consultation, showroom by appointment, slabs from other suppliers) on waterfall, backsplash, vanity, shower wall and cabinet pages.
- Journal guides link onward to the relevant service, material, estimator and quote pages.
- 3D kitchen previews on product pages now load on request on phones.
- Lead tracking, GA4 switch, hide-unverified-stats switch, source lines in the lead email.
