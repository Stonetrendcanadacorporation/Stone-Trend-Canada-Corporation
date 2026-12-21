"""City page content, part A: Toronto, Scarborough, Markham, Richmond Hill.

Rules for everything written here (and in city_data_b.py / city_data_c.py):
  * Commercial, service-led content only. No history, population or development facts, no Wikipedia-style description of a city,
    no filler that exists purely for SEO.
  * No invented projects, testimonials, reviews, completed-job claims, timelines, guarantees, certifications or statistics.
    Scenarios are written conditionally ("if your kitchen is open to the family room...") and never as past jobs.
  * Neighbourhood names say who we serve and what a homeowner there might be planning. Each page has its own angle
    (feature section, quotation checklist, FAQs) so the ten pages are not the same text with the city swapped.
  * Brand names are described only as suppliers Stone Trend can source through, subject to availability.
  * Tokens: [[quote]] [[consult]] [[viewing]] [[estimate]] become prefilled links in build-city-pages.py.

Fields: slug name title desc h1 eyebrow lede photos intro[] local_heading local[] nbh_list services_heading services[(title, html)]
materials_heading materials[(title, html)] quote_heading quote_items[] quote_note feature_heading feature[] pricing faqs[(q, a)]
trade_heading trade nearby[]
"""

TORONTO = dict(
    slug="toronto", name="Toronto",
    title="Stone Countertops Toronto | Condo & Home Renovations | Stone Trend",
    desc="Quartz, granite, marble and porcelain countertops in Toronto: condo kitchens, Yorkville, The Annex, North York and Etobicoke. Fabrication, installation, in-home consultations.",
    h1="Stone Countertops for Toronto Homes and Condominiums",
    eyebrow="Toronto",
    lede="Kitchen and bathroom countertops, waterfall islands and slab backsplashes for Toronto condominiums and houses, from material selection to installation.",
    photos=["kitchen/white-grey-veined-island-full-height-backsplash.png", "kitchen/black-cabinets-marble-look-wall-waterfall-island.webp", "bathroom/floating-grey-vanity-white-stone-top.webp"],
    intro=[
        "Stone Trend Canada fabricates and installs custom quartz, granite, marble, quartzite and porcelain countertops throughout Toronto, including Yorkville, The Annex, Leaside, Rosedale, Forest Hill, The Beaches, Leslieville, North York, Etobicoke and East York, as well as condominiums in King West, Queen West and Liberty Village.",
        "Whether you are replacing existing <a href=\"kitchen-countertops.html\">kitchen countertops</a>, designing a <a href=\"waterfall-islands.html\">waterfall island</a> or pairing new cabinetry with a <a href=\"kitchen-backsplashes.html\">full-height stone backsplash</a>, our team handles material selection, measurements, fabrication and installation. We also fabricate <a href=\"bathroom-vanities.html\">bathroom vanity tops</a>, <a href=\"porcelain-shower-walls.html\">porcelain shower walls</a> and <a href=\"fireplace-surrounds.html\">fireplace surrounds</a> to match.",
        "We offer <a href=\"[[consult]]\">complimentary in-home consultations</a> across Toronto, so you can compare stone samples beside your existing cabinetry, flooring and lighting before you decide. If you would rather see full slabs, you can <a href=\"[[viewing]]\">book a private showroom viewing</a>.",
    ],
    local_heading="Planning a countertop project in Toronto",
    local=[
        "<strong>Condominium kitchens and bathrooms.</strong> In King West, Queen West, Liberty Village and the towers around Downtown Toronto, the building's rules matter as much as the stone. Most buildings require a booked elevator and a delivery window, and some ask for insurance details or renovation approval, so send us your building's requirements with your quote request. Compact layouts suit a single-slab countertop with a matching full-height backsplash, and a slim waterfall peninsula can add a feature without crowding the room.",
        "<strong>Houses in established neighbourhoods.</strong> In Yorkville, Forest Hill, Rosedale, The Annex, Leaside, High Park, The Beaches and Leslieville, we template on site once your cabinets are in, so the stone is cut to the room as it actually is. If your cabinets are sound and level, you may be able to replace the countertops and add a backsplash without a full kitchen renovation. If something needs attention first, we will say so before fabrication.",
        "<strong>North York, Etobicoke and East York.</strong> These are part of our regular service area. Tell us your neighbourhood when you request a quote, and whether the project is a single kitchen, a vanity or a whole-home renovation.",
    ],
    nbh_list=["Downtown Toronto", "Yorkville", "Forest Hill", "Rosedale", "The Annex", "Leaside", "The Beaches", "Leslieville", "High Park", "Liberty Village", "King West", "Queen West", "North York", "Etobicoke", "East York"],
    services_heading="Countertop and stone services in Toronto",
    services=[
        ("Kitchen countertops and replacement", "Custom <a href=\"kitchen-countertops.html\">kitchen countertops</a> in quartz, granite, marble, quartzite and porcelain, including replacement over existing cabinets where they are sound."),
        ("Waterfall islands and backsplashes", "<a href=\"waterfall-islands.html\">Waterfall islands</a> with vein-matched mitred panels, and <a href=\"kitchen-backsplashes.html\">full-height backsplashes</a> cut from the same slab."),
        ("Cabinets with your countertops", "Choose <a href=\"kitchen-cabinets.html\">kitchen cabinets</a> and stone together for a coordinated kitchen renovation. See <a href=\"kitchen-cabinet-styles.html\">cabinet styles</a>."),
        ("Bathroom vanities and shower walls", "<a href=\"bathroom-vanities.html\">Vanity tops</a> with sink and faucet cutouts, and <a href=\"porcelain-shower-walls.html\">porcelain shower walls</a> for condominium and house bathrooms."),
        ("Slabs from another supplier", "Already chosen a slab? We can <a href=\"stone-slab-fabrication-toronto.html\">fabricate slabs selected from another supplier</a>."),
    ],
    materials_heading="Choosing a material for a Toronto kitchen or bath",
    materials=[
        ("Quartz", "<a href=\"quartz-slabs.html\">Quartz</a> is non-porous and consistent in colour, a practical match for busy family kitchens and condominium suites."),
        ("Quartzite and marble", "<a href=\"quartzite-slabs.html\">Quartzite</a> and <a href=\"marble-slabs.html\">marble</a> bring natural veining to islands that are part of the living space. Marble is softer and can etch with acids, so we talk through the trade-offs first."),
        ("Porcelain and sintered stone", "Large-format <a href=\"porcelain-slabs.html\">porcelain</a> and <a href=\"sintered-stone-slabs.html\">sintered stone</a> slabs suit shower walls, feature walls and backsplashes behind a range."),
    ],
    quote_heading="What to send for a Toronto quotation",
    quote_items=[
        "Your layout, drawings or measurements, or photos of the room if you do not have them yet",
        "The material or collection you prefer, or the look you want if you are still choosing",
        "The project type: countertop replacement, new kitchen, island, vanity or shower walls",
        "Backsplash height, sink and cooktop details, and whether the cabinets are new or existing",
        "For condominiums: your building's elevator, delivery-window, insurance and approval requirements",
        "Access notes such as narrow stairs or shared hallways, which affect how a slab is handled and where seams fall",
    ],
    quote_note="Final measurements are taken on site once the cabinets are installed. <a href=\"our-process.html\">See how our process works</a>, or <a href=\"[[quote]]\">request your quote</a> now.",
    feature_heading="Carrying one stone through the whole renovation",
    feature=[
        "If you are renovating more than one room, it helps to choose materials together. A kitchen island, a vanity top, shower walls and a living-room fireplace can be cut from the same or coordinating slabs, which keeps the look consistent from room to room. In a condominium, one slab may cover the countertop and the backsplash; in a house, the same collection can continue into the primary bathroom.",
        "Bring your tile, flooring and cabinet samples to your consultation and we will lay stone samples beside them, so you are judging colour against what is staying rather than against a showroom light.",
    ],
    pricing="Countertop pricing in Toronto depends on the material, the square footage, the edge profile, the cutouts and any optional work such as waterfall edges or removal of existing counters. A compact condominium kitchen and a large house kitchen with an island can land at very different totals, so the quickest route to a real figure is a quotation based on your layout. Your written quotation lists what is included and any applicable minimum project size.",
    faqs=[
        ("Can you install countertops in a Toronto condominium?", "Yes. Send your building's rules, such as elevator bookings, delivery windows and any insurance or approval requirements, with your quote request so fabrication and installation can be planned around them."),
        ("Can I replace my countertops without renovating my whole kitchen?", "Often, yes, if your cabinets are sound, level and able to support the new stone. We check this when we measure on site. See <a href=\"kitchen-countertops.html\">kitchen countertops</a> for more."),
        ("Do you serve North York, Etobicoke and East York?", "Yes, along with downtown and the rest of Toronto. Tell us your neighbourhood in your quote request and we will confirm next steps."),
        ("Can I see slabs and samples before I choose?", "Yes. Book a private showroom viewing to see full slabs, or arrange a complimentary in-home consultation where we bring selected samples to your home."),
        ("Can you supply cabinets as well as countertops?", "Yes. <a href=\"kitchen-cabinets.html\">Kitchen cabinets</a> can be coordinated with your stone selection, and your countertops are templated once the cabinets are in."),
    ],
    trade_heading="Designers, builders and commercial projects",
    trade="Designers, general contractors and builders working on Toronto condominiums and custom homes can ask about <a href=\"trade-partners.html\">trade partnerships</a> and read <a href=\"why-builders-work-with-us.html\">why builders work with us</a>. Restaurants, lobbies, reception desks and retail fit-outs are covered on our <a href=\"commercial-tenders.html\">commercial page</a>.",
    nearby=["scarborough", "mississauga", "vaughan", "markham"],
)

SCARBOROUGH = dict(
    slug="scarborough", name="Scarborough",
    title="Countertops Scarborough | Fabrication & Installation | Stone Trend",
    desc="Quartz, granite and stone countertops in Scarborough: Agincourt, Malvern, Guildwood, West Hill and Port Union. Replacement, vanities and in-home consultations.",
    h1="Countertop Fabrication and Installation in Scarborough",
    eyebrow="Scarborough",
    lede="Countertop replacement, new kitchens, vanities and fireplace surrounds for Scarborough houses and condominiums, from a Scarborough-based team.",
    photos=["kitchen/long-white-waterfall-island-grey-veining.png", "kitchen/grey-cabinets-peninsula-new-kitchen.webp", "fireplace/white-stone-fireplace-surround-front-view.webp"],
    intro=[
        "Stone Trend Canada is based in Scarborough and fabricates and installs custom quartz, granite, marble, quartzite and porcelain countertops throughout the area, including Agincourt, Milliken, Malvern, Woburn, Bendale, Guildwood, West Hill, Highland Creek, Port Union and surrounding communities.",
        "If you are replacing worn <a href=\"kitchen-countertops.html\">kitchen countertops</a>, adding a <a href=\"waterfall-islands.html\">waterfall island</a> or pairing new cabinets with a <a href=\"kitchen-backsplashes.html\">full-height backsplash</a>, we handle material selection, measurements, fabrication and installation. Bathrooms are covered too: <a href=\"bathroom-vanities.html\">vanity tops</a>, and <a href=\"porcelain-shower-walls.html\">porcelain shower walls</a> that use large slabs with very few joints.",
        "<a href=\"[[consult]]\">Complimentary in-home consultations</a> let you compare samples against your existing cabinets, flooring and lighting in your own space before you choose.",
    ],
    local_heading="Replacing countertops in a Scarborough home",
    local=[
        "<strong>Kitchens that need a refresh, not a rebuild.</strong> If you live in Agincourt, Milliken, Malvern, Woburn or Bendale and your kitchen still has laminate or worn counters, start by checking whether the cabinet boxes are sound. When they are, new stone, an undermount sink and a matching backsplash can change the room without a full renovation. We check cabinet condition on site and tell you plainly if something needs attention first.",
        "<strong>Lakeside and east-end homes.</strong> In Guildwood, Cliffside, Birch Cliff, West Hill, Highland Creek, Port Union and Rouge, an in-home consultation lets you see samples in your own light before choosing between a bright white quartz, a softly veined quartzite or a darker stone.",
        "<strong>Condominium suites.</strong> If your suite is in a high-rise, such as near Scarborough City Centre, share the building's elevator booking and delivery rules with your quote request.",
    ],
    nbh_list=["Agincourt", "Milliken", "Malvern", "West Hill", "Woburn", "Guildwood", "Rouge", "Bendale", "Birch Cliff", "Cliffside", "Highland Creek", "Port Union"],
    services_heading="Stone services for Scarborough projects",
    services=[
        ("Countertop replacement", "Replace worn kitchen counters in quartz, granite, quartzite, marble or porcelain, often keeping cabinets that are in good condition. See <a href=\"kitchen-countertops.html\">kitchen countertops</a>."),
        ("Islands and backsplashes", "<a href=\"waterfall-islands.html\">Waterfall islands</a> and <a href=\"kitchen-backsplashes.html\">full-height backsplashes</a>, with seams and veining planned before any cutting."),
        ("Vanities and shower walls", "<a href=\"bathroom-vanities.html\">Vanity tops</a> with sink and faucet cutouts, plus <a href=\"porcelain-shower-walls.html\">porcelain shower walls</a> for a seamless, easy-to-clean finish."),
        ("Cabinets, fireplaces and feature walls", "<a href=\"kitchen-cabinets.html\">Kitchen cabinets</a> coordinated with your stone, with <a href=\"fireplace-surrounds.html\">fireplace surrounds</a> or <a href=\"feature-walls.html\">feature walls</a> to match."),
    ],
    materials_heading="Materials for Scarborough kitchens and bathrooms",
    materials=[
        ("Quartz", "A practical default for family kitchens. <a href=\"quartz-slabs.html\">Browse quartz</a> in whites, greys, blacks and veined patterns."),
        ("Granite and quartzite", "<a href=\"granite-slabs.html\">Granite</a> and <a href=\"quartzite-slabs.html\">quartzite</a> suit people who want hard-wearing natural stone with real variation."),
        ("Porcelain", "<a href=\"porcelain-slabs.html\">Porcelain slabs</a> suit shower walls, fireplace surrounds and backsplashes where a seamless, low-maintenance surface matters."),
    ],
    quote_heading="Information that helps us quote your Scarborough project",
    quote_items=[
        "Photos of the kitchen or bathroom, plus a sketch or measurements if you have them",
        "Whether you plan to keep your existing cabinets or replace them",
        "Your preferred material and colour direction, or a few photos of looks you like",
        "Sink type (undermount, vessel or drop-in), cooktop and faucet details",
        "Backsplash height: a short splash or full height to the cabinets or hood",
        "Whether existing countertops need to be removed, which is priced separately",
        "Your neighbourhood, and your building's access rules if you live in a condominium",
    ],
    quote_note="We take final measurements on site once your cabinets are in. <a href=\"our-process.html\">Read how our process works</a> or <a href=\"[[quote]]\">request a quote</a>.",
    feature_heading="Bathrooms that match the kitchen",
    feature=[
        "Many Scarborough renovations touch more than one room. A vanity top, shower walls and a fireplace can be quoted alongside the kitchen, using the same collection or a coordinating one. Porcelain shower walls use large slabs with very few joints, which means less grout to maintain than tile, and a vanity top in a related colour ties the bathroom to the kitchen.",
        "If you would like several rooms priced together, list them in your quote request and we will itemize each one so you can see where the cost comes from.",
    ],
    pricing="Scarborough pricing follows the same factors as any countertop project: material, square footage, edge profile, cutouts and optional work. Replacing counters on a straight run is a smaller project than an island with waterfall panels and a full-height backsplash, because the amount of stone, the number of seams and the finishing all change.",
    faqs=[
        ("Are you based in Scarborough?", "Yes. Stone Trend is a Scarborough-based stone fabricator and installer serving Scarborough, Toronto and the wider GTA. Our office is at Unit 3, 795 Middlefield Rd, Scarborough, in association with Pandora Porcelain and Quartz. Showroom visits are by appointment only. Please contact us in advance to book your visit."),
        ("Do you serve Rouge, Port Union and Highland Creek?", "Yes, along with Agincourt, Malvern, Guildwood and every other part of Scarborough. Tell us your neighbourhood when you request your quote."),
        ("Can you replace my countertops without replacing my cabinets?", "Often, yes, if the cabinets are sound and level. We check on site and tell you if anything needs attention first."),
        ("Can you do my bathroom vanity and shower walls at the same time as the kitchen?", "Yes. List each room in your quote request and we will itemize them. See <a href=\"bathroom-vanities.html\">vanities</a> and <a href=\"porcelain-shower-walls.html\">shower walls</a>."),
        ("Do you offer in-home consultations in Scarborough?", "Yes. Our complimentary in-home consultation includes selected samples, a review of your space and personalized recommendations."),
    ],
    trade_heading="Builders, contractors and commercial work",
    trade="Builders and general contractors working in Scarborough can ask about <a href=\"trade-partners.html\">trade partnerships</a> and <a href=\"why-builders-work-with-us.html\">what working with us involves</a>. Offices, restaurants and retail fit-outs are covered on our <a href=\"commercial-tenders.html\">commercial page</a>.",
    nearby=["toronto", "markham", "pickering", "ajax"],
)

MARKHAM = dict(
    slug="markham", name="Markham",
    title="Quartz Countertops Markham | Unionville to Cornell | Stone Trend",
    desc="Quartz, granite, marble and porcelain countertops in Markham: Unionville, Cornell, Angus Glen, Berczy Village and Wismer. Waterfall islands and in-home consultations.",
    h1="Quartz and Stone Countertops in Markham",
    eyebrow="Markham",
    lede="Custom countertops, waterfall islands and full-height stone backsplashes for Markham kitchens and bathrooms.",
    photos=["kitchen/large-white-kitchen-navy-island-hood.webp", "kitchen/gold-veined-waterfall-island-under-window.webp", "bathroom/double-vanity-greige-drawers-white-stone-top-mirrors.webp"],
    intro=[
        "Stone Trend Canada fabricates and installs custom quartz, granite, marble, quartzite and porcelain countertops throughout Markham, including Unionville, Cornell, Angus Glen, Berczy Village and surrounding communities.",
        "Whether you are replacing existing <a href=\"kitchen-countertops.html\">kitchen countertops</a>, designing a <a href=\"waterfall-islands.html\">waterfall island</a> or coordinating new <a href=\"kitchen-cabinets.html\">cabinetry</a> with a <a href=\"kitchen-backsplashes.html\">full-height stone backsplash</a>, our team handles everything from material selection and precise measurements to fabrication and installation.",
        "We offer <a href=\"[[consult]]\">complimentary in-home consultations</a> throughout Markham, allowing you to compare stone samples alongside your existing cabinetry, flooring and lighting before making a decision.",
    ],
    local_heading="Kitchen projects in Markham homes and condominiums",
    local=[
        "<strong>Open-plan family kitchens.</strong> In Cornell, Berczy Village, Wismer, Greensborough, Cachet, Box Grove and Milliken Mills, if your kitchen opens onto the family room, a long island with seating and a continuous backsplash can tie the two spaces together. When an island is longer than one slab, we plan the seam position and vein direction before cutting so the layout looks deliberate.",
        "<strong>Upgrading builder-standard counters.</strong> If your home came with builder-grade countertops, a quotation for quartz, quartzite or porcelain shows what an upgrade involves in your layout. Bring your cabinet plan and appliance specifications and we will quote the stone you prefer.",
        "<strong>Unionville, Markham Village, Angus Glen and Downtown Markham.</strong> In homes with established millwork or trim, bring photos and, if you can, cabinet door and flooring samples to your consultation so we can compare stone against what is staying. Condominium owners in Downtown Markham should send their building's elevator and delivery rules with the quote request. Thornhill spans Markham and Vaughan, and we serve both sides.",
    ],
    nbh_list=["Unionville", "Cornell", "Angus Glen", "Berczy Village", "Cachet", "Box Grove", "Milliken Mills", "Markham Village", "Wismer", "Greensborough", "Downtown Markham", "Thornhill"],
    services_heading="Countertop services for Markham homeowners",
    services=[
        ("Quartz and stone countertops", "New and replacement <a href=\"kitchen-countertops.html\">kitchen countertops</a> in quartz, granite, marble, quartzite and porcelain."),
        ("Waterfall islands", "Mitred waterfall ends and vein-matched panels for islands and peninsulas, with seating overhangs planned up front. See <a href=\"waterfall-islands.html\">waterfall islands</a>."),
        ("Full-height backsplashes and feature walls", "<a href=\"kitchen-backsplashes.html\">Full-height backsplashes</a> that continue from the countertop, and <a href=\"feature-walls.html\">feature walls</a> in slab."),
        ("Cabinets with countertops", "Choose <a href=\"kitchen-cabinets.html\">kitchen cabinets</a> and stone together, or ask us to quote only the countertops."),
        ("Bathrooms and fireplaces", "<a href=\"bathroom-vanities.html\">Vanity tops</a>, <a href=\"porcelain-shower-walls.html\">porcelain shower walls</a> and <a href=\"fireplace-surrounds.html\">fireplace surrounds</a> to continue the kitchen's look."),
    ],
    materials_heading="Material ideas for Markham kitchens",
    materials=[
        ("Quartz for long islands", "Consistent colour across a long island and perimeter counters is where <a href=\"quartz-slabs.html\">quartz</a> excels."),
        ("Quartzite for a natural look", "<a href=\"quartzite-slabs.html\">Quartzite</a> offers natural veining with high hardness, an alternative to marble for large islands."),
        ("Porcelain behind the range", "<a href=\"porcelain-slabs.html\">Porcelain</a> is non-porous and heat tolerant, which suits full-height backsplashes behind a range, shower walls and fireplace surrounds."),
    ],
    quote_heading="What to prepare for a Markham quotation",
    quote_items=[
        "Your kitchen layout or your builder's cabinet drawings, plus appliance and sink specifications",
        "Island dimensions, seating overhang and whether you want waterfall ends",
        "Your preferred material, or two or three slabs you are comparing",
        "The backsplash plan: standard height, full height to the hood or ceiling, or a feature wall",
        "Any bathrooms, vanities or fireplaces you would like quoted at the same time",
        "For Downtown Markham condominiums: building access, elevator and delivery-window rules",
    ],
    quote_note="We confirm details on site once cabinets are installed. <a href=\"our-process.html\">See our process</a>, or <a href=\"[[quote]]\">request a quote</a>. Already bought a slab elsewhere? We can <a href=\"stone-slab-fabrication-toronto.html\">fabricate it for you</a>.",
    feature_heading="Planning a large Markham island",
    feature=[
        "A large island is often the most visible piece of stone in the house, so it is worth deciding the details early. Island length can exceed a single slab, which means a seam, and we plan where it falls and how the veining runs across it. Tell us if the island will have a seating overhang, a waterfall end on one or both sides, or a sink or cooktop, because each affects layout and support.",
        "See <a href=\"waterfall-islands.html\">waterfall islands</a> and <a href=\"edge-profiles.html\">edge profiles</a> for the options, then bring your shortlist to the consultation.",
    ],
    pricing="In Markham, the biggest swing factor is usually the island. Perimeter counters on a standard run are a straightforward project, while a long island with waterfall ends uses more stone and more fabrication. Premium designer materials are also priced differently from the starting collections. Ask for your quotation to separate the perimeter, the island and the backsplash, so you can decide where to spend.",
    faqs=[
        ("Do you work in Unionville and Markham Village?", "Yes. We template on site, which is helpful wherever walls and cabinet runs are not perfectly square."),
        ("Can I upgrade my builder-standard countertops?", "Yes. Send your layout and the stone you would like, and we will prepare a personalized quotation. If you are still choosing, ask for a complimentary in-home consultation."),
        ("Do you serve Thornhill on the Markham side?", "Yes. Thornhill spans the Markham and Vaughan boundary, and we serve both sides. See also our <a href=\"stone-countertops-vaughan.html\">Vaughan page</a>."),
        ("Can you match a backsplash to a waterfall island?", "Yes. A <a href=\"kitchen-backsplashes.html\">full-height backsplash</a> can be cut from the same slab as the island or from a coordinating slab, with seams and veining planned in advance."),
        ("What should I know about permits?", "Replacing countertops like for like usually does not need a building permit in Ontario, but moving plumbing, gas or electrical lines may. Rules vary by municipality, so check with the City of Markham if you are doing more than replacement."),
    ],
    trade_heading="Builders, designers and commercial projects",
    trade="Builders, designers and contractors working in Markham can ask about <a href=\"trade-partners.html\">trade partnerships</a> and <a href=\"why-builders-work-with-us.html\">why builders work with us</a>. Offices, retail and hospitality projects are covered on our <a href=\"commercial-tenders.html\">commercial page</a>.",
    nearby=["richmond-hill", "vaughan", "scarborough", "toronto"],
)

RICHMOND_HILL = dict(
    slug="richmond-hill", name="Richmond Hill",
    title="Kitchen Countertop Replacement Richmond Hill | Stone Trend",
    desc="Countertop replacement and new stone kitchens in Richmond Hill: Bayview Hill, Mill Pond, Oak Ridges, Jefferson, Langstaff and Observatory. Quartz, quartzite and porcelain.",
    h1="Countertop Replacement and Stone Kitchens in Richmond Hill",
    eyebrow="Richmond Hill",
    lede="Quartz, quartzite, granite, marble and porcelain countertops for Richmond Hill kitchens, whether you are replacing counters over sound cabinets or redesigning around a feature island.",
    photos=["kitchen/gold-veined-waterfall-island-tile-floor.webp", "kitchen/full-height-veined-backsplash-range-hood.webp", "fireplace/tall-slab-fireplace-coffered-ceiling.webp"],
    intro=[
        "Stone Trend Canada fabricates and installs custom quartz, granite, marble, quartzite and porcelain countertops throughout Richmond Hill, including Bayview Hill, Oak Ridges, Jefferson, Mill Pond, Westbrook, Crosby, Observatory, Rouge Woods and North Richvale.",
        "A <a href=\"kitchen-countertops.html\">countertop replacement</a> can be one of the most effective ways to update a kitchen, particularly when it is paired with a <a href=\"kitchen-backsplashes.html\">full-height backsplash</a> or a new <a href=\"waterfall-islands.html\">island</a>. Our team handles material selection, measurements, fabrication and installation, and can coordinate new cabinetry with the stone.",
        "<a href=\"[[consult]]\">Complimentary in-home consultations</a> are available across Richmond Hill. We bring samples to your kitchen so you can compare them with your cabinets, flooring and lighting, and we give recommendations for your space.",
    ],
    local_heading="Kitchen upgrades in Richmond Hill homes",
    local=[
        "<strong>Larger family kitchens.</strong> In Bayview Hill, Westbrook, Crosby, Observatory and neighbourhoods like them, a bigger kitchen leaves room for a long island with seating, a stone cooktop wall and generous perimeter counters. If your existing cabinets are sound, replacement keeps them where they are and changes the stone, the sink cutout and the backsplash.",
        "<strong>Mill Pond, North Richvale and Rouge Woods.</strong> If your cabinetry and trim are traditional, honed finishes and softer veining can sit comfortably alongside them. Bring photos or door samples to your consultation so we can compare stone against what is staying.",
        "<strong>Oak Ridges, Jefferson and Langstaff.</strong> If you are upgrading a newer kitchen, a feature island or a slab backsplash is a natural first project. Around Langstaff and the Yonge Street corridor, condominium suites typically need a booked elevator and delivery window, so send the building's rules with your quote request.",
    ],
    nbh_list=["Oak Ridges", "Bayview Hill", "Jefferson", "Langstaff", "Mill Pond", "Westbrook", "Crosby", "Observatory", "Rouge Woods", "North Richvale"],
    services_heading="Stone services for Richmond Hill projects",
    services=[
        ("Countertop replacement", "<a href=\"kitchen-countertops.html\">Kitchen countertop fabrication, installation and replacement</a> over cabinets that are in good condition."),
        ("Cabinets to match your stone", "<a href=\"kitchen-cabinets.html\">Kitchen cabinets</a> chosen alongside the countertop, so layout, seams and cutouts work together."),
        ("Waterfall islands and slab backsplashes", "<a href=\"waterfall-islands.html\">Waterfall islands</a> and <a href=\"kitchen-backsplashes.html\">full-height backsplashes</a>, with outlets, windows and range hoods coordinated during layout."),
        ("Vanities and shower walls", "<a href=\"bathroom-vanities.html\">Bathroom vanities</a> and <a href=\"porcelain-shower-walls.html\">porcelain shower walls</a> for primary ensuites and family bathrooms."),
        ("Fireplaces and outdoor kitchens", "<a href=\"fireplace-surrounds.html\">Fireplace surrounds</a> to match a kitchen island, and <a href=\"outdoor-kitchens.html\">outdoor kitchen countertops</a> for patio spaces."),
    ],
    materials_heading="Choosing stone for a Richmond Hill kitchen",
    materials=[
        ("Quartz", "<a href=\"quartz-slabs.html\">Quartz countertops</a> give consistent colour and minimal maintenance for busy family kitchens."),
        ("Quartzite and marble", "For a more dramatic look, <a href=\"quartzite-slabs.html\">quartzite</a> and <a href=\"marble-slabs.html\">marble</a> provide natural movement, with marble needing more care."),
        ("Porcelain slabs", "<a href=\"porcelain-slabs.html\">Porcelain</a> works for large, seamless backsplashes, fireplace surrounds and wall cladding."),
    ],
    quote_heading="Planning your Richmond Hill quotation",
    quote_items=[
        "Photos of the existing kitchen, and a sketch with approximate dimensions",
        "Whether the cabinets are staying, being refaced or being replaced",
        "The new sink, faucet and cooktop or range, so cutouts can be planned",
        "Slab or collection preferences, including any samples you have already seen",
        "Whether the existing countertop and backsplash need to be removed, which is quoted separately",
        "Whether you would like the island, a fireplace or a vanity quoted in a matching material",
    ],
    quote_note="<a href=\"our-process.html\">See how the process works</a>, or use the <a href=\"[[estimate]]\">cost estimator</a> first and then <a href=\"[[quote]]\">request a quote</a>.",
    feature_heading="Replacing countertops over your existing cabinets",
    feature=[
        "Replacement works best when the cabinets are sound, level and able to carry the weight of the new stone, which we check on site before fabrication. Changing the countertop usually affects the backsplash, the sink and sometimes the wall finish behind it, so decide early whether you want a short splash, a full-height slab or a new tile layout.",
        "Before you approve a quotation, ask what it includes: removal of the existing counters, sink and cooktop cutouts and the edge profile. Your written quotation itemizes what is included for your project, and if a step you expect is not listed, ask us about it.",
    ],
    pricing="For a Richmond Hill replacement, the quotation usually turns on three things: the square footage of countertop, the material you choose, and whether you are adding a full-height backsplash or an island at the same time. Smaller add-ons such as extra cutouts or a decorative edge are quoted as options, so you can see the cost of each choice.",
    faqs=[
        ("Can you replace my countertops and keep my cabinets?", "Often, yes. We check on site that your cabinets are sound, level and able to support the new stone."),
        ("Do you serve Oak Ridges and Jefferson?", "Yes, along with Bayview Hill, Mill Pond, Langstaff, Westbrook, Crosby, Observatory, Rouge Woods and North Richvale. Mention your neighbourhood when you request a quote."),
        ("Can you match my kitchen island to my fireplace?", "Yes. We can cut a fireplace surround and a kitchen island from the same or a coordinating material. See <a href=\"fireplace-surrounds.html\">fireplace surrounds</a>."),
        ("Can the backsplash be done at the same time?", "Yes. A <a href=\"kitchen-backsplashes.html\">full-height backsplash</a> can be cut from the same slab as the countertop or from a coordinating slab, and we coordinate outlets, windows and range hoods during layout."),
        ("How do I get started?", "Use the <a href=\"kitchen-countertops.html#estimate\">cost estimator</a> for a starting figure, then request a quote or a complimentary in-home consultation."),
    ],
    trade_heading="Builders, designers and commercial projects",
    trade="Builders, designers and renovation contractors working in Richmond Hill can ask about <a href=\"trade-partners.html\">trade partnerships</a>, and condominium projects near Langstaff are planned around elevator and delivery rules. Offices, medical suites and retail are covered on our <a href=\"commercial-tenders.html\">commercial page</a>.",
    nearby=["markham", "vaughan", "toronto", "scarborough"],
)

CITIES_A = [TORONTO, SCARBOROUGH, MARKHAM, RICHMOND_HILL]
