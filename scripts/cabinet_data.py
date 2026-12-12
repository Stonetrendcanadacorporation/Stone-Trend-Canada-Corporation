# -*- coding: utf-8 -*-
"""
The 50 cabinet styles shown in the Stone Trend catalogue.

Every entry is a digital style reference, not a photo of a finished job. Copy follows the site rule
(see build-new-pages.py): no prices, no warranties, no invented offerings. What is actually built, in which
material and finish, is confirmed with the customer at the consultation.

Fields
  name, slug       original names (Ontario place names); slug is the page address
  door             Slab | Shaker | Slim shaker | Fluted | Inset | Glass-front | Traditional
  fin              Painted | Natural wood | Two-tone
  col              the colour / finish as it appears in the title
  fam              white | grey | bluegreen | dark | wood | earth      (colour filter)
  hw               hardware shown in the render
  noun             what the page calls the cabinets
  room             where the style is normally used
  hook             hand-written meta description (the builder adds the Stone Trend / Richmond Hill tail)
  lede / look / fit  page copy
  r                render settings for render-cabinets.py
"""


def P(c, sh="satin"):
    return {"k": "paint", "c": c, "sheen": sh}


def Wd(w, o="v"):
    return {"k": "wood", "w": w, "o": o}


K = "Kitchen Cabinets"

CABINETS = [
    # ------------------------------------------------------------------ SLAB
    dict(name="Muskoka", slug="muskoka-rift-white-oak-slab-cabinets", door="Slab", fin="Natural wood", col="Rift White Oak", fam="wood",
         hw="Brass bar pulls", noun=K, room="Kitchen",
         hook="Rift white oak slab kitchen cabinets with brass bar pulls. Straight grain, flat doors, calm to look at.",
         lede="A flat white oak door with the grain running straight down, finished with long brass bar pulls. Rift-sawn oak is one of the most asked-for wood looks right now because the lines stay quiet.",
         look="Every front is a flat slab with a softly rounded edge. The grain runs vertically on the doors and drawers, so the whole run reads like one piece of timber. Each base bay has three drawers with a brass bar pull, and the wall cabinets above carry the same grain and the same pulls.",
         fit="Works well in open-plan kitchens and condos where the kitchen is visible from the living room. White stone with a little gold in the vein brings out the warmth in the oak without making the room feel yellow.",
         r=dict(scene="run", style="slab", lower=Wd("rift_oak"), upper=Wd("rift_oak"), hw=("bar", "brass"), stone="white_gold", layout="B", seed=5)),

    dict(name="Algonquin", slug="algonquin-natural-white-oak-handleless-slab-cabinets", door="Slab", fin="Natural wood", col="Natural White Oak", fam="wood",
         hw="Handleless (finger groove)", noun=K, room="Kitchen",
         hook="Natural white oak handleless slab kitchen cabinets. Pale grain, no pulls, a clean flat face.",
         lede="Pale natural white oak with no handles at all. A shallow finger groove along the top of each front does the job of a pull, so the doors stay completely flat.",
         look="The lighter oak keeps the cabinets bright, and the grain is allowed to show instead of being hidden under paint. The groove casts a thin shadow line across every drawer and door, which gives the run a clean horizontal rhythm. Nothing sticks out anywhere.",
         fit="A good pick for smaller kitchens and condo galleys, where flat fronts and light wood make the space feel bigger. Handleless doors also suit families who are tired of bumping into pulls.",
         r=dict(scene="run", style="slab", lower=Wd("oak_pale"), upper=Wd("oak_pale"), groove=True, hw=None, stone="white_grey", layout="A", seed=21)),

    dict(name="Rosedale", slug="rosedale-warm-white-slab-cabinets", door="Slab", fin="Painted", col="Warm White", fam="white",
         hw="Brushed brass bar pulls", noun=K, room="Kitchen",
         hook="Warm white slab kitchen cabinets with brass bar pulls. A soft white that does not go cold or blue.",
         lede="A warm white painted slab door with slim brass bar pulls. The white leans slightly creamy, so it sits well next to wood floors and does not look clinical under cool LED lighting.",
         look="Flat fronts, a very soft edge and a low-sheen finish that does not mirror the room. Two bays of drawers and doors run under a marble-look counter, and the upper cabinets match, so the white wraps the whole wall. The brass pulls are the only warm accent.",
         fit="Suits traditional homes that want a simpler door, and newer builds where the buyer wants something that will not look dated. Easy to change later with new hardware or a different stone.",
         r=dict(scene="run", style="slab", lower=P("warm_white", "matte"), upper=P("warm_white", "matte"), hw=("bar", "brass"), stone="carrara", layout="C", seed=31)),

    dict(name="Yorkville", slug="yorkville-matte-black-slab-cabinets", door="Slab", fin="Painted", col="Matte Black", fam="dark",
         hw="Brass edge pulls", noun=K, room="Kitchen",
         hook="Matte black slab kitchen cabinets with brass edge pulls. Flat, dark and sharp against white stone.",
         lede="Flat matte black doors with thin brass edge pulls set into the top of each front. It is a dramatic look, and it only works if the stone and lighting are chosen with it.",
         look="The black has almost no shine, so the flat fronts read as solid shapes with sharp edges. Slim brass pulls catch the light along the top of every drawer and door. A white stone splash with gold veining stands out strongly against the dark base.",
         fit="Best in kitchens with plenty of natural light, or with under-cabinet lighting along the wall run. In smaller rooms, use black on the base cabinets only and keep the uppers lighter.",
         r=dict(scene="run", style="slab", lower=P("black", "matte"), upper=P("black", "matte"), hw=("edge", "brass"), stone="white_gold", layout="B", seed=41)),

    dict(name="Haliburton", slug="haliburton-walnut-handleless-slab-cabinets", door="Slab", fin="Natural wood", col="Walnut", fam="wood",
         hw="Handleless (finger groove)", noun=K, room="Kitchen",
         hook="Walnut handleless slab kitchen cabinets. Deep brown grain, flat fronts and no visible hardware.",
         lede="Dark walnut slab doors with a finger groove instead of handles. The grain does all the decorating, so the rest of the kitchen can stay quiet.",
         look="Walnut has more movement in the grain than oak, with darker streaks running through a medium brown. Because there are no pulls, nothing interrupts that grain across the drawers. The white stone splash keeps the wood from feeling heavy.",
         fit="A strong choice for a main wall or a long island, with lighter cabinets elsewhere in the room. Walnut can look very dark in a kitchen with little daylight, so check the sample in your own light.",
         r=dict(scene="run", style="slab", lower=Wd("walnut"), upper=Wd("walnut"), groove=True, hw=None, stone="white_grey", layout="A", seed=51)),

    dict(name="Kleinburg", slug="kleinburg-dove-grey-handleless-slab-cabinets", door="Slab", fin="Painted", col="Dove Grey", fam="grey",
         hw="Handleless (finger groove)", noun=K, room="Kitchen",
         hook="Dove grey handleless slab kitchen cabinets. A soft light grey with flat fronts and no pulls.",
         lede="A soft, light grey with no warmth or blue in it, on flat handleless doors. It is a neutral that goes with almost any floor.",
         look="Matte grey paint on slab fronts, with a finger groove at the top of each door and drawer. Three equal drawers in each base bay line up with the grooves across the run. The marble-look counter and splash are close in tone, so the whole wall stays calm.",
         fit="Good for rental-ready or resale-minded kitchens, and for anyone who wants grey without going dark. Pair it with a warmer counter if the room gets mostly cool daylight.",
         r=dict(scene="run", style="slab", lower=P("dove", "matte"), upper=P("dove", "matte"), groove=True, hw=None, stone="white_grey", layout="B", seed=61)),

    dict(name="Georgian", slug="georgian-navy-blue-two-tone-slab-cabinets", door="Slab", fin="Two-tone", col="Navy Blue and Warm White", fam="bluegreen",
         hw="Brass bar pulls", noun=K, room="Kitchen",
         hook="Navy blue and white two-tone slab kitchen cabinets with brass pulls. Dark base, light wall cabinets.",
         lede="Navy blue base cabinets under warm white wall cabinets, all flat slab doors with brass bar pulls. Navy below and white above is one of the easiest two-tone mixes to get right.",
         look="The deep blue sits low on the wall, so the room still feels light overhead. Brass bars on the drawers and doors tie the two colours together. The counter and splash stay in a pale marble look so the navy is the only strong colour in the picture.",
         fit="A safe way to try a dark colour. If you tire of it, the base can be repainted or swapped without touching the uppers. Works especially well in kitchens with an island.",
         r=dict(scene="run", style="slab", lower=P("navy", "satin"), upper=P("warm_white", "matte"), hw=("bar", "brass"), stone="white_gold", layout="A", seed=71)),

    dict(name="Cobourg", slug="cobourg-smoked-oak-slab-cabinets", door="Slab", fin="Natural wood", col="Smoked Oak", fam="wood",
         hw="Matte black bar pulls", noun=K, room="Kitchen",
         hook="Smoked oak slab kitchen cabinets with matte black bar pulls. Dark, textured wood grain, flat doors.",
         lede="Oak that has been darkened to a deep grey-brown but still shows its grain, on flat slab doors with black bar pulls. It sits between natural wood and painted black.",
         look="The grain is still easy to read, only in a much darker tone than natural oak. Black bar pulls almost disappear into it, so the eye goes to the grain and the white stone behind. Drawers and doors are flat, with soft edges.",
         fit="Good for kitchens that want wood warmth without the honey or orange tones. Keep the counter light so the room does not get too dark overall.",
         r=dict(scene="run", style="slab", lower=Wd("smoked_oak"), upper=Wd("smoked_oak"), hw=("bar", "matte_black"), stone="white_grey", layout="C", seed=81)),

    dict(name="Bayview", slug="bayview-fog-grey-slab-cabinets", door="Slab", fin="Painted", col="Fog Grey", fam="grey",
         hw="Brushed nickel bar pulls", noun=K, room="Kitchen",
         hook="Fog grey slab kitchen cabinets with brushed nickel bar pulls. A pale cool grey, flat doors.",
         lede="A pale, slightly cool grey on flat slab doors with brushed nickel bar pulls. The nickel does not fight the paint the way brass sometimes can with cooler greys.",
         look="The colour reads as a light grey with a little blue in shadow. Nickel pulls are a similar tone, so hardware stays low-key. A marble-look splash with grey veining runs between the counter and the wall cabinets.",
         fit="Fits apartments and condos with a lot of white trim and grey flooring. If your room is north-facing, hold the sample up in the evening as well as the morning.",
         r=dict(scene="run", style="slab", lower=P("fog", "satin"), upper=P("fog", "satin"), hw=("bar", "nickel"), stone="carrara", layout="A", seed=91)),

    dict(name="Lakefield", slug="lakefield-natural-ash-slab-cabinets", door="Slab", fin="Natural wood", col="Natural Ash", fam="wood",
         hw="Matte black bar pulls", noun=K, room="Kitchen",
         hook="Natural ash slab kitchen cabinets with matte black bar pulls. Light wood with a visible, open grain.",
         lede="Natural ash has a more open, striped grain than oak, in a creamy light tone. Here it is on flat slab doors with slim matte black pulls.",
         look="The lines in ash are bolder and straighter than oak, and the colour is lighter with a faint yellow cast. Black bar pulls give a clear contrast against that pale wood. The stone behind is white with soft grey veining.",
         fit="Suits Scandinavian-style and modern cottage kitchens. If you want the wood lighter or warmer than shown, say so at your consultation.",
         r=dict(scene="run", style="slab", lower=Wd("ash"), upper=Wd("ash"), hw=("bar", "matte_black"), stone="white_grey", layout="B", seed=101)),

    dict(name="Don Mills", slug="don-mills-walnut-and-white-two-tone-slab-cabinets", door="Slab", fin="Two-tone", col="Walnut and Warm White", fam="wood",
         hw="Brass bar pulls", noun=K, room="Kitchen",
         hook="Walnut and white two-tone slab kitchen cabinets with brass pulls. Dark wood base, light wall cabinets.",
         lede="Walnut base cabinets with warm white wall cabinets, all flat slab doors with brass bars. A wood-and-white mix is easier to live with than all wood.",
         look="The walnut grounds the room at counter height, and the white uppers keep the top of the wall light. Brass bars on both levels tie them together. The counter and splash stay a clean white so they do not compete with the wood.",
         fit="A good pick if you love wood but worry that a full wall of it will make the kitchen feel dark. Works in both condos and larger family homes.",
         r=dict(scene="run", style="slab", lower=Wd("walnut"), upper=P("warm_white", "matte"), hw=("bar", "brass"), stone="white_grey", layout="A", seed=111)),

    dict(name="Bronte", slug="bronte-greige-slab-cabinets", door="Slab", fin="Painted", col="Greige", fam="grey",
         hw="Bronze bar pulls", noun=K, room="Kitchen",
         hook="Greige slab kitchen cabinets with bronze bar pulls. A warm grey-beige on flat modern doors.",
         lede="Greige is the colour between grey and beige. On flat slab doors with bronze bar pulls, it gives a neutral kitchen that is a little warmer than plain grey.",
         look="A soft, matte greige paint across drawers and doors, with dark bronze pulls for definition. A cream stone counter and splash keep the whole wall in the same warm family.",
         fit="A reliable choice for homes with beige or warm wood floors, where cool greys tend to look flat. Greige also hides everyday marks better than white.",
         r=dict(scene="run", style="slab", lower=P("greige", "matte"), upper=P("greige", "matte"), hw=("bar", "bronze"), stone="cream", layout="C", seed=121)),

    # ---------------------------------------------------------------- SHAKER
    dict(name="Unionville", slug="unionville-white-shaker-cabinets", door="Shaker", fin="Painted", col="White", fam="white",
         hw="Brushed nickel knobs", noun=K, room="Kitchen",
         hook="White shaker kitchen cabinets with brushed nickel knobs. The classic five-piece door, in a clean bright white.",
         lede="A white shaker door with a square recessed centre panel and brushed nickel knobs. It is one of the most searched kitchen cabinet styles, and it suits nearly every home.",
         look="The door frame is made up of four flat pieces around a recessed panel, which gives you a clear outline on every drawer and door. A marble-look splash with grey veining sits between the counter and the white wall cabinets.",
         fit="Works in a heritage house in Unionville or a new build in Markham. If you are selling in a few years, this is the lowest-risk choice. Change the hardware and the whole feel changes.",
         r=dict(scene="run", style="shaker", lower=P("white", "satin"), upper=P("white", "satin"), hw=("knob", "nickel"), stone="white_grey", layout="A", seed=131)),

    dict(name="Credit", slug="credit-navy-blue-shaker-cabinets", door="Shaker", fin="Two-tone", col="Navy Blue and White", fam="bluegreen",
         hw="Brass knobs", noun=K, room="Kitchen",
         hook="Navy blue shaker kitchen base cabinets with white uppers and brass knobs. A classic two-tone kitchen.",
         lede="Navy blue shaker base cabinets under white wall cabinets, with small brass knobs on every door and drawer. Interest in navy kitchens has climbed sharply in the last couple of years.",
         look="The base is a deep blue with a satin finish, and the shaker frame throws a thin shadow around each panel. White uppers and a white stone splash keep the top half bright. Brass knobs sit at the corner of each door.",
         fit="A natural fit for a kitchen with an island, where the island can carry the navy and the perimeter can stay white. Check the colour in your own light, because navy reads differently under warm and cool bulbs.",
         r=dict(scene="run", style="shaker", lower=P("navy", "satin"), upper=P("white", "satin"), hw=("knob", "brass"), stone="white_grey", layout="A", seed=3)),

    dict(name="Elora", slug="elora-sage-green-shaker-cabinets", door="Shaker", fin="Painted", col="Sage Green", fam="bluegreen",
         hw="Brass knobs", noun=K, room="Kitchen",
         hook="Sage green shaker kitchen cabinets with brass knobs. A soft grey-green that works as a neutral.",
         lede="A soft, greyed sage green on shaker doors with small brass knobs. Searches for green kitchens have climbed fast, and sage is the easiest green to live with.",
         look="The green is muted enough to read as a neutral, and it looks different through the day, greyer in the morning and warmer at night. Brass knobs and a white marble-look counter keep it fresh instead of heavy.",
         fit="Pairs with natural wood floors and cream walls. A good alternative for anyone who likes grey but wants something with a bit more personality.",
         r=dict(scene="run", style="shaker", lower=P("sage", "satin"), upper=P("sage", "satin"), hw=("knob", "brass"), stone="white_grey", layout="C", seed=141)),

    dict(name="Collingwood", slug="collingwood-warm-white-shaker-cabinets", door="Shaker", fin="Painted", col="Warm White", fam="white",
         hw="Bronze bar pulls", noun=K, room="Kitchen",
         hook="Warm white shaker kitchen cabinets with bronze bar pulls. A creamier white on a traditional door.",
         lede="A shaker door in warm white, with dark bronze bar pulls for contrast. It is the white that looks best next to oak and brass.",
         look="The warm tone takes the harshness out of white, and the shaker frame gives the doors some depth. Long bronze bars on the drawers, shorter ones on the doors. A Carrara-style stone runs up the splash.",
         fit="Good for ski-chalet and cottage-style homes as well as city kitchens. Choose warm white over pure white if your room has a lot of yellow light or wood.",
         r=dict(scene="run", style="shaker", lower=P("warm_white", "satin"), upper=P("warm_white", "satin"), hw=("bar", "bronze"), stone="carrara", layout="B", seed=151)),

    dict(name="Temagami", slug="temagami-forest-green-shaker-cabinets", door="Shaker", fin="Painted", col="Forest Green", fam="bluegreen",
         hw="Brass cup pulls", noun=K, room="Kitchen",
         hook="Forest green shaker kitchen cabinets with brass cup pulls. A deep green with a classic door.",
         lede="A deep forest green shaker with antique-style brass cup pulls on the drawers. It is a darker, richer green than sage, and it works well against cream and gold.",
         look="The dark green gives the cabinets a depth that you do not get from white or grey. Cup pulls on the drawers and knobs on the doors are in brass. A white stone with fine gold veining picks up the hardware colour.",
         fit="A strong choice for an island, a butler's pantry or a library-style wall of cabinets. In a small room, use the green on the base only.",
         r=dict(scene="run", style="shaker", lower=P("forest", "satin"), upper=P("forest", "satin"), hw=("cup", "brass"), stone="white_gold", layout="A", seed=161)),

    dict(name="Rouge", slug="rouge-charcoal-shaker-cabinets", door="Shaker", fin="Painted", col="Charcoal", fam="dark",
         hw="Matte black bar pulls", noun=K, room="Kitchen",
         hook="Charcoal shaker kitchen cabinets with matte black bar pulls. A dark grey that is softer than black.",
         lede="A dark charcoal grey shaker with matte black bar pulls. It gives you most of the drama of black without the harsh edge.",
         look="The grey picks up a hint of light in the shaker frames, so the panel detail stays visible even in a dark finish. Black pulls blend in and the white stone splash lifts the wall.",
         fit="A good choice for modern townhouses and condos. Plan the lighting early, since dark cabinets need under-cabinet lights to feel balanced.",
         r=dict(scene="run", style="shaker", lower=P("charcoal", "matte"), upper=P("charcoal", "matte"), hw=("bar", "matte_black"), stone="white_grey", layout="B", seed=171)),

    dict(name="Wasaga", slug="wasaga-greige-shaker-cabinets", door="Shaker", fin="Painted", col="Greige", fam="grey",
         hw="Brushed nickel bar pulls", noun=K, room="Kitchen",
         hook="Greige shaker kitchen cabinets with brushed nickel bar pulls. A warm neutral on a classic door.",
         lede="Greige shaker cabinets with long brushed nickel bar pulls. If white feels too bright and grey too cool, this sits in the middle.",
         look="A mid-light warm grey paint on five-piece shaker doors. Long nickel bars sit on the base drawers and doors, and the upper cabinets match. The counter is a soft white stone with grey veins.",
         fit="Easy to pair with most flooring. It also suits family homes where a slightly darker colour hides the marks from daily use.",
         r=dict(scene="run", style="shaker", lower=P("greige", "satin"), upper=P("greige", "satin"), hw=("bar", "nickel"), stone="white_grey", layout="A", seed=181)),

    dict(name="Stouffville", slug="stouffville-cream-shaker-cabinets", door="Shaker", fin="Painted", col="Cream", fam="white",
         hw="Bronze knobs", noun=K, room="Kitchen",
         hook="Cream shaker kitchen cabinets with bronze knobs. A buttery off-white for a warm, traditional kitchen.",
         lede="A buttery cream on shaker doors with dark bronze knobs. This is the colour for people who find white too stark.",
         look="Cream shows more character than white, especially around the edges of the recessed panels where shadows pick up the tone. Bronze knobs on every door and drawer, and a cream stone counter that matches the cabinets.",
         fit="Suits country-style and farmhouse kitchens, and also homes with older wood trim that would clash with bright white.",
         r=dict(scene="run", style="shaker", lower=P("cream", "satin"), upper=P("cream", "satin"), hw=("knob", "bronze"), stone="cream", layout="C", seed=191)),

    dict(name="Orillia", slug="orillia-slate-blue-shaker-cabinets", door="Shaker", fin="Painted", col="Slate Blue", fam="bluegreen",
         hw="Brushed nickel knobs", noun=K, room="Kitchen",
         hook="Slate blue shaker kitchen cabinets with brushed nickel knobs. A grey-blue between navy and grey.",
         lede="A muted grey-blue on shaker doors, with brushed nickel knobs. Lighter and softer than navy, so it works in smaller rooms.",
         look="The blue is dusty, with a lot of grey in it, and it changes with the light. The shaker frame is outlined by thin shadows. A white stone with soft grey veining and nickel hardware keep it cool and calm.",
         fit="A good way to bring blue into a kitchen without the weight of navy. Works with white or pale grey walls.",
         r=dict(scene="run", style="shaker", lower=P("slate", "satin"), upper=P("slate", "satin"), hw=("knob", "nickel"), stone="white_grey", layout="A", seed=201)),

    # ------------------------------------------------------------ SLIM SHAKER
    dict(name="Niagara", slug="niagara-white-slim-shaker-cabinets", door="Slim shaker", fin="Painted", col="White", fam="white",
         hw="Matte black bar pulls", noun=K, room="Kitchen",
         hook="White slim shaker kitchen cabinets with matte black bar pulls. A narrow frame, crisp and modern.",
         lede="A white shaker with a much narrower frame than the traditional version, finished with thin black bar pulls. It keeps the look of shaker but feels lighter.",
         look="The slim frame leaves a wider panel in the middle of each door, so the faces look cleaner and less busy. Black bar pulls give strong contrast against the white. The splash behind is a Carrara-style marble look.",
         fit="A strong choice for people who like shaker but find the standard frame too heavy. Works in new builds and renovated older homes.",
         r=dict(scene="run", style="slim", lower=P("white", "satin"), upper=P("white", "satin"), hw=("bar", "matte_black"), stone="carrara", layout="B", seed=211)),

    dict(name="Kawartha", slug="kawartha-olive-green-slim-shaker-cabinets", door="Slim shaker", fin="Painted", col="Olive Green", fam="bluegreen",
         hw="Brass bar pulls", noun=K, room="Kitchen",
         hook="Olive green slim shaker kitchen cabinets with brass bar pulls. A warm, earthy green.",
         lede="An earthy olive green on a slim shaker door, with brass bar pulls. It has more yellow in it than sage, so it sits well with wood and brass.",
         look="The olive is dusty and warm, not bright. Narrow frames keep the doors flat looking, and the brass bars pick up the yellow in the paint. A white stone with gold veining ties it together.",
         fit="Good for kitchens with oak floors or open shelving in natural wood. Olive can look dull under cool lights, so choose warm bulbs.",
         r=dict(scene="run", style="slim", lower=P("olive", "satin"), upper=P("olive", "satin"), hw=("bar", "brass"), stone="white_gold", layout="A", seed=221)),

    dict(name="Tobermory", slug="tobermory-teal-slim-shaker-cabinets", door="Slim shaker", fin="Painted", col="Teal", fam="bluegreen",
         hw="Brass bar pulls", noun=K, room="Kitchen",
         hook="Teal slim shaker kitchen cabinets with brass bar pulls. A deep blue-green with a narrow frame.",
         lede="A deep blue-green teal on a slim shaker door, with brass bar pulls. It sits right between blue and green, so it suits people who cannot decide.",
         look="The colour is saturated but not bright, and the thin frame lets it read as a solid block of colour. Brass bars pick up warm tones. A white stone counter and splash give the teal room to stand out.",
         fit="Use it as a statement base with white wall cabinets, or on an island in an otherwise neutral kitchen.",
         r=dict(scene="run", style="slim", lower=P("teal", "satin"), upper=P("teal", "satin"), hw=("bar", "brass"), stone="white_grey", layout="C", seed=231)),

    dict(name="Humber", slug="humber-dove-grey-slim-shaker-cabinets", door="Slim shaker", fin="Painted", col="Dove Grey", fam="grey",
         hw="Brushed nickel bar pulls", noun=K, room="Kitchen",
         hook="Dove grey slim shaker kitchen cabinets with brushed nickel bar pulls. Light grey, narrow frame.",
         lede="A light dove grey on a slim shaker door with brushed nickel bar pulls. The narrow frame makes it feel a little more current than a traditional shaker.",
         look="The grey is light and neutral. The slim frame is just visible as a fine outline around each panel. Nickel bars and a Carrara-style splash keep the whole wall in the same pale family.",
         fit="A flexible choice for open-plan homes. Easy to match with white, black or brass accents in the rest of the room.",
         r=dict(scene="run", style="slim", lower=P("dove", "satin"), upper=P("dove", "satin"), hw=("bar", "nickel"), stone="carrara", layout="A", seed=241)),

    dict(name="Port Hope", slug="port-hope-white-oak-slim-shaker-cabinets", door="Slim shaker", fin="Natural wood", col="Natural White Oak", fam="wood",
         hw="Matte black bar pulls", noun=K, room="Kitchen",
         hook="Natural white oak slim shaker kitchen cabinets with black bar pulls. Wood grain and a narrow frame.",
         lede="A slim shaker door in natural white oak, with matte black bar pulls. The frame and panel have their own grain direction, which makes the wood look properly built.",
         look="On a wood shaker, the side pieces of the frame run vertically and the top and bottom pieces run across. That small difference is what makes a real wood door look like one. Black bars give contrast against the pale oak.",
         fit="Suits Scandinavian and modern farmhouse kitchens. Natural oak shows a lot of colour variation, so ask to see more than one sample.",
         r=dict(scene="run", style="slim", lower=Wd("oak_pale"), upper=Wd("oak_pale"), hw=("bar", "matte_black"), stone="white_grey", layout="B", seed=251)),

    dict(name="Gananoque", slug="gananoque-black-slim-shaker-cabinets", door="Slim shaker", fin="Painted", col="Black", fam="dark",
         hw="Brass bar pulls", noun=K, room="Kitchen",
         hook="Black slim shaker kitchen cabinets with brass bar pulls. Deep black paint, narrow frame, warm metal.",
         lede="A true black slim shaker with brass bar pulls. The brass keeps black from feeling flat.",
         look="Black paint hides the shaker detail more than a lighter colour would, so the slim frame appears as a subtle outline. Bright brass bars carry most of the interest. White stone with gold veining gives high contrast.",
         fit="A bold choice for a feature wall, a bar area or a whole kitchen with good natural light. Fingerprints show more on black, so a matte finish is worth asking about.",
         r=dict(scene="run", style="slim", lower=P("black", "satin"), upper=P("black", "satin"), hw=("bar", "brass"), stone="white_gold", layout="A", seed=261)),

    dict(name="Aurora", slug="aurora-warm-white-and-oak-two-tone-slim-shaker-cabinets", door="Slim shaker", fin="Two-tone", col="Warm White and White Oak", fam="white",
         hw="Brushed nickel bar pulls", noun=K, room="Kitchen",
         hook="Warm white and white oak two-tone slim shaker kitchen cabinets. Painted base, wood wall cabinets.",
         lede="Warm white base cabinets under natural white oak wall cabinets, in a slim shaker door. Wood above and paint below is a newer twist on two-tone.",
         look="Putting the wood up high brings the grain to eye level and keeps the base light and easy to clean. Nickel bar pulls work on both. A cream-white counter completes the palette.",
         fit="A nice way to get wood in a kitchen without the cost or weight of a full wood run. Works in galley kitchens where the base can be painted and the uppers show off the grain.",
         r=dict(scene="run", style="slim", lower=P("warm_white", "satin"), upper=Wd("oak_pale"), hw=("bar", "nickel"), stone="cream", layout="C", seed=271)),

    dict(name="Prince Edward", slug="prince-edward-taupe-slim-shaker-cabinets", door="Slim shaker", fin="Painted", col="Taupe", fam="grey",
         hw="Brass edge pulls", noun=K, room="Kitchen",
         hook="Taupe slim shaker kitchen cabinets with brass edge pulls. A warm grey-brown, narrow frame.",
         lede="A warm taupe slim shaker with discreet brass edge pulls. It is a quieter alternative to grey and a good match for natural stone.",
         look="Taupe looks tan in some light and grey in others, which makes it a flexible backdrop. The edge pulls sit along the top of each front, so the doors are completely clear from the front. A cream stone counter keeps the tones close.",
         fit="Suits homes with warm flooring or beige tile. A good choice when you want something calmer than white but not as cold as grey.",
         r=dict(scene="run", style="slim", lower=P("taupe", "satin"), upper=P("taupe", "satin"), hw=("edge", "brass"), stone="cream", layout="B", seed=281)),

    # ---------------------------------------------------------------- FLUTED
    dict(name="Annex", slug="annex-walnut-fluted-island-cabinets", door="Fluted", fin="Natural wood", col="Walnut", fam="wood",
         hw="None shown", noun="Fluted Island Cabinets", room="Kitchen island",
         hook="Walnut fluted kitchen island cabinets. Vertical reeded wood fronts under a white stone top.",
         lede="A walnut kitchen island with fluted fronts, the vertical half-round ridges you see on feature islands and bars. No handles are shown, so the doors would open with push latches.",
         look="Each door is cut into evenly spaced rounded ridges that catch light along their length, so the island changes with the time of day. Walnut gives depth, and a white stone top overhangs the front. Two brass pendants hang above.",
         fit="Fluted fronts show best on an island, a bar or the end of a cabinet run, where people see them straight on. A little goes a long way; keep the other cabinets plain.",
         r=dict(scene="island", style="fluted", lower=Wd("walnut"), hw=None, counter="white_grey", pendant="brass", layout="A", seed=7)),

    dict(name="Leaside", slug="leaside-white-oak-fluted-island-cabinets", door="Fluted", fin="Natural wood", col="Natural White Oak", fam="wood",
         hw="Brass bar pulls", noun="Fluted Island Cabinets", room="Kitchen island",
         hook="White oak fluted kitchen island cabinets with brass bar pulls. Light reeded wood with a stone top.",
         lede="A light white oak island with fluted drawers and doors and slim brass bar pulls. A lighter take on fluting than walnut.",
         look="The ridges are fine and regular, and the pale oak makes them soft instead of dramatic. Drawers on one side and doors on the other, each with a brass bar. Black pendants hang above for contrast.",
         fit="A pretty fit for family kitchens where the island is the main surface. ",
         r=dict(scene="island", style="fluted", lower=Wd("oak_pale"), hw=("bar", "brass"), counter="white_gold", pendant="black", layout="B", seed=301)),

    dict(name="Distillery", slug="distillery-charcoal-fluted-island-cabinets", door="Fluted", fin="Painted", col="Charcoal", fam="dark",
         hw="None shown", noun="Fluted Island Cabinets", room="Kitchen island",
         hook="Charcoal painted fluted kitchen island cabinets. Dark reeded fronts under a light stone top.",
         lede="A charcoal painted island with fluted fronts and no visible handles. It is the same texture as the wood versions, in a solid colour.",
         look="Painted flutes catch light and shadow in clean stripes, which gives the dark colour some life. The island is topped with white stone with thin grey veining, and two brass pendants hang overhead.",
         fit="Good where the surrounding cabinets are white or light wood and you want one dark piece in the middle of the room.",
         r=dict(scene="island", style="fluted", lower=P("charcoal", "matte"), hw=None, counter="white_grey", pendant="brass", layout="A", seed=311)),

    dict(name="Beaches", slug="beaches-sage-green-fluted-pantry-cabinets", door="Fluted", fin="Painted", col="Sage Green", fam="bluegreen",
         hw="Brass bar pulls", noun="Fluted Pantry Cabinets", room="Pantry",
         hook="Sage green fluted pantry cabinets with brass bar pulls. Tall doors with a reeded texture.",
         lede="A tall sage green pantry with fluted doors and brass bar pulls, next to a small base and upper run. Fluting works on tall doors because the lines run the full height.",
         look="Reeded texture on the tall doors and on the base and upper cabinets beside them. The sage paint softens the ridges. A white marble-look counter and short splash sit between the lower and upper cabinets.",
         fit="A useful look for a pantry wall, a butler's pantry or a coffee station. Tall fluted doors can make a low ceiling feel higher.",
         r=dict(scene="pantry", style="fluted", lower=P("sage", "satin"), upper=P("sage", "satin"), hw=("bar", "brass"), stone="carrara", layout="A", seed=321)),

    dict(name="Kensington", slug="kensington-walnut-fluted-floating-vanity", door="Fluted", fin="Natural wood", col="Walnut", fam="wood",
         hw="None shown", noun="Fluted Floating Vanity", room="Bathroom vanity",
         hook="Walnut fluted floating vanity cabinet with a white stone top. Reeded drawers, brass faucet, oval mirror.",
         lede="A floating walnut vanity with fluted drawer fronts, a white stone top and an oval brass-framed mirror. The fluting is a small detail that gives a plain bathroom some texture.",
         look="Four fluted drawers on a wall-mounted base, with the floor visible underneath. The warm walnut contrasts with pale vertical tile behind. The faucet and mirror frame are both in brass.",
         fit="Works for powder rooms and main bathrooms, especially where you want one feature piece. Stone tops for bathroom vanities are covered on our vanities page.",
         r=dict(scene="vanity", style="fluted", lower=Wd("walnut"), hw=None, stone="white_grey", metal="brass", mirror="oval", layout="A", seed=331)),

    # ----------------------------------------------------------------- INSET
    dict(name="Cabbagetown", slug="cabbagetown-cream-inset-beaded-cabinets", door="Inset", fin="Painted", col="Cream", fam="white",
         hw="Bronze knobs", noun=K, room="Kitchen",
         hook="Cream inset beaded kitchen cabinets with bronze knobs. Traditional doors set inside the frame.",
         lede="In inset cabinets the doors sit inside the cabinet frame instead of covering it. This version is painted cream, with a fine bead around each door and bronze knobs.",
         look="You can see the cabinet frame between every door, with the doors sitting flush inside it. A thin bead outlines each panel. The cream paint and bronze hardware suit older houses, and the stone is a warm cream.",
         fit="A natural match for Victorian and Edwardian homes in Toronto. Inset construction is more detailed than standard overlay, so it is worth discussing at your consultation.",
         r=dict(scene="run", style="inset", lower=P("cream", "satin"), upper=P("cream", "satin"), hw=("knob", "bronze"), stone="cream", layout="A", seed=341)),

    dict(name="Forest Hill", slug="forest-hill-dove-grey-inset-cabinets", door="Inset", fin="Painted", col="Dove Grey", fam="grey",
         hw="Brushed nickel cup pulls", noun=K, room="Kitchen",
         hook="Dove grey inset kitchen cabinets with brushed nickel cup pulls. A refined, traditional door style.",
         lede="Dove grey inset doors with brushed nickel cup pulls on the drawers. The grey keeps the traditional style from feeling dated.",
         look="The face frame shows between the doors, and every door sits inside it with a narrow reveal. Nickel cup pulls on drawers and knobs on doors. A Carrara-style splash sits behind.",
         fit="Good in classic homes where you want more detail than a shaker, but a colour that is not cream or white.",
         r=dict(scene="run", style="inset", lower=P("dove", "satin"), upper=P("dove", "satin"), hw=("cup", "nickel"), stone="carrara", layout="C", seed=351)),

    dict(name="Thousand Islands", slug="thousand-islands-forest-green-inset-cabinets", door="Inset", fin="Painted", col="Forest Green", fam="bluegreen",
         hw="Brass cup pulls", noun=K, room="Kitchen",
         hook="Forest green inset kitchen cabinets with brass cup pulls. A deep green and a traditional, detailed door.",
         lede="Forest green inset cabinets with brass cup pulls. The dark paint and the detail in the door give it a more furniture-like look.",
         look="Doors sit flush inside the frame, with a bead around each panel. The green is deep and slightly glossy, and brass cup pulls shine against it. A white stone with fine gold veining sits above.",
         fit="Strong for a bar, a pantry or a kitchen island. Pairs well with brass lighting and warm wood floors.",
         r=dict(scene="run", style="inset", lower=P("forest", "satin"), upper=P("forest", "satin"), hw=("cup", "brass"), stone="white_gold", layout="A", seed=361)),

    # ----------------------------------------------------------------- GLASS
    dict(name="Blue Mountain", slug="blue-mountain-navy-blue-glass-front-cabinets", door="Glass-front", fin="Two-tone", col="Navy Blue with Glass-Front Uppers", fam="bluegreen",
         hw="Brass bar pulls", noun="Glass-Front Kitchen Cabinets", room="Kitchen",
         hook="Navy blue base with white glass-front wall cabinets and brass pulls. Display dishes behind clear glass.",
         lede="Navy blue base cabinets and white wall cabinets with glass fronts and a grid of thin bars. Glass-front uppers break up a solid wall of doors and give you a place to show dishes.",
         look="Clear glass in a white frame with grid bars, and shelves inside with plates, mugs and glasses. The navy shaker base below has brass bar pulls. A white stone splash and counter bridge the two.",
         fit="Good for a section of wall near the dining area, where open dishes can look good. Keep the inside tidy, or choose reeded glass for a softer look.",
         r=dict(scene="run", style="shaker", lower=P("navy", "satin"), upper=P("white", "satin"), upper_mode="glass", upper_style="shaker", glass="grid", interior="white", hw=("bar", "brass"), stone="white_grey", layout="A", seed=371)),

    dict(name="Rice Lake", slug="rice-lake-sage-green-glass-front-cabinets", door="Glass-front", fin="Painted", col="Sage Green with Glass-Front Uppers", fam="bluegreen",
         hw="Brass knobs", noun="Glass-Front Kitchen Cabinets", room="Kitchen",
         hook="Sage green shaker cabinets with glass-front wall cabinets and brass knobs. Soft colour, display shelving.",
         lede="Sage green shaker cabinets top and bottom, with glass fronts and thin bars on the uppers. It is a cottage kitchen look, but kept light.",
         look="Gridded glass doors on the wall cabinets show white dishes against a light interior. The base cabinets are plain sage shaker with brass knobs. A white marble-look splash runs between them.",
         fit="Good for cottage and country kitchens, and for anyone with a good set of dishes they would like to show.",
         r=dict(scene="run", style="shaker", lower=P("sage", "satin"), upper=P("sage", "satin"), upper_mode="glass", upper_style="shaker", glass="grid", interior="white", hw=("knob", "brass"), stone="white_grey", layout="C", seed=381)),

    dict(name="Port Perry", slug="port-perry-walnut-reeded-glass-cabinets", door="Glass-front", fin="Natural wood", col="Walnut with Reeded Glass Uppers", fam="wood",
         hw="Brass bar pulls", noun="Reeded Glass Kitchen Cabinets", room="Kitchen",
         hook="Walnut slab base with reeded glass wall cabinets and brass bar pulls. Textured glass hides the clutter.",
         lede="Walnut slab base cabinets with slim-framed wall cabinets in reeded glass. The ribbed glass gives you the light of glass without showing everything inside.",
         look="The reeded glass blurs shapes behind it into soft colour. The slim frames are walnut to match the base. Brass bars on both levels. A white stone splash is simple and clean.",
         fit="A good option when you like the idea of glass doors but do not want to keep the shelves styled. Popular for upper cabinets around a range or sink wall.",
         r=dict(scene="run", style="slab", lower=Wd("walnut"), upper=Wd("walnut"), upper_mode="glass", upper_style="slim", glass="reeded", interior="white", hw=("bar", "brass"), stone="white_grey", layout="B", seed=391)),

    dict(name="Oak Ridges", slug="oak-ridges-charcoal-glass-front-cabinets", door="Glass-front", fin="Painted", col="Charcoal with Glass-Front Uppers", fam="dark",
         hw="Matte black bar pulls", noun="Glass-Front Kitchen Cabinets", room="Kitchen",
         hook="Charcoal slim shaker base with black-framed glass wall cabinets. Warm wood shelves inside.",
         lede="Charcoal base cabinets with thin dark frames around clear glass on the uppers, and warm wood shelves inside. A moodier take on glass-front cabinets.",
         look="Dark frames around large glass panes make the uppers look like a display case. The wood interior adds warmth. Slim shaker bases with black bar pulls below, and a white stone splash.",
         fit="Works in kitchens with a bar or coffee area, and in homes with industrial or loft-style details.",
         r=dict(scene="run", style="slim", lower=P("charcoal", "matte"), upper=P("charcoal", "matte"), upper_mode="glass", upper_style="slim", glass="clear", interior="wood", hw=("bar", "matte_black"), stone="white_grey", layout="A", seed=401)),

    # ----------------------------------------------------------- TRADITIONAL
    dict(name="Kingston", slug="kingston-white-raised-panel-cabinets", door="Traditional", fin="Painted", col="White", fam="white",
         hw="Bronze knobs", noun=K, room="Kitchen",
         hook="White raised panel kitchen cabinets with bronze knobs. A traditional door with a shaped centre panel.",
         lede="White raised panel doors, where the centre of each door stands out from the frame, with bronze knobs. A traditional style that is still widely used in classic homes.",
         look="The raised centre panel and the shaped frame give each door more depth and shadow than a shaker. Bronze knobs on doors and drawers. The counter and splash are white stone with grey veins.",
         fit="Suits formal homes, older houses and anyone who wants a classic kitchen. If you like the look but not the detail, a shaker is a plainer alternative.",
         r=dict(scene="run", style="raised", lower=P("white", "satin"), upper=P("white", "satin"), hw=("knob", "bronze"), stone="white_grey", layout="A", seed=411)),

    dict(name="Newmarket", slug="newmarket-cream-cathedral-arch-cabinets", door="Traditional", fin="Painted", col="Cream", fam="white",
         hw="Brass knobs", noun=K, room="Kitchen",
         hook="Cream raised panel kitchen cabinets with cathedral arch wall doors and brass knobs. A classic look.",
         lede="Cream raised panel base cabinets with arched cathedral doors on the wall cabinets. It is a classic combination that has returned in traditional renovations.",
         look="The arch at the top of each wall door breaks up the straight line of the cabinets. The base has plain raised panels, and every door has a brass knob. A cream stone counter and splash match the paint.",
         fit="Good for homes with traditional trim and crown moulding. If you only want a hint of the style, use arched doors on one wall.",
         r=dict(scene="run", style="raised", upper_style="cathedral", lower=P("cream", "satin"), upper=P("cream", "satin"), hw=("knob", "brass"), stone="cream", layout="C", seed=421)),

    dict(name="Beausoleil", slug="beausoleil-fog-grey-beadboard-cabinets", door="Traditional", fin="Painted", col="Fog Grey", fam="grey",
         hw="Brushed nickel knobs", noun=K, room="Kitchen",
         hook="Fog grey beadboard kitchen cabinets with brushed nickel knobs. A cottage-style door with vertical grooves.",
         lede="Beadboard doors have fine vertical grooves in the centre panel, a cottage detail. This version is painted fog grey with brushed nickel knobs.",
         look="The grooves run the full height of each panel and catch the light in thin lines. Nickel knobs on every door. A white stone with grey veining sits above the base cabinets.",
         fit="Suits cottages, lake houses and farmhouse kitchens. Beadboard shows dust in the grooves, so it is best for kitchens that do not get heavy grease.",
         r=dict(scene="run", style="beadboard", lower=P("fog", "satin"), upper=P("fog", "satin"), hw=("knob", "nickel"), stone="white_grey", layout="A", seed=431)),

    dict(name="Bancroft", slug="bancroft-cherry-raised-panel-cabinets", door="Traditional", fin="Natural wood", col="Cherry", fam="wood",
         hw="Bronze bar pulls", noun=K, room="Kitchen",
         hook="Cherry wood raised panel kitchen cabinets with bronze bar pulls. Warm red-brown, traditional doors.",
         lede="Cherry cabinets have a warm red-brown tone and a smooth grain. They are a traditional wood and look good with bronze hardware.",
         look="The raised panel doors are in a reddish-brown wood, with the grain of the frame running in a different direction from the panel. Bronze bars on every drawer and door. The stone is a quiet beige.",
         fit="A fit for traditional homes with dark floors or trim. Cherry slowly deepens in colour with light, so ask about this when choosing it.",
         r=dict(scene="run", style="raised", lower=Wd("cherry"), upper=Wd("cherry"), hw=("bar", "bronze"), stone="beige", layout="B", seed=441)),

    dict(name="Bracebridge", slug="bracebridge-honey-oak-flat-panel-cabinets", door="Traditional", fin="Natural wood", col="Honey Oak", fam="wood",
         hw="Bronze bar pulls", noun=K, room="Kitchen",
         hook="Honey oak flat panel kitchen cabinets with bronze bar pulls. Warm golden oak on a simple mission door.",
         lede="Honey oak on a flat panel mission-style door with bronze bar pulls. Interest in honey oak kitchens has been climbing as people move back to warmer wood.",
         look="The door has a narrow frame and a flat centre panel, with no raised profile. The oak is a golden amber colour with visible grain. Bronze bars sit on each front. A cream stone ties to the wood.",
         fit="Good for cottage kitchens and for homes where you want to keep some of the warm wood from an older renovation but update the look.",
         r=dict(scene="run", style="mission", lower=Wd("honey_oak"), upper=Wd("honey_oak"), hw=("bar", "bronze"), stone="cream", layout="A", seed=451)),

    # ------------------------------------------------------------ OTHER ROOMS
    dict(name="Riverdale", slug="riverdale-fog-grey-shaker-floating-vanity", door="Shaker", fin="Painted", col="Fog Grey", fam="grey",
         hw="Brushed nickel knobs", noun="Shaker Floating Vanity", room="Bathroom vanity",
         hook="Fog grey shaker floating vanity cabinet with a white stone top and chrome faucet. Wall-mounted, with brushed nickel knobs.",
         lede="A wall-mounted vanity in fog grey with shaker drawer fronts and small nickel knobs. Floating the cabinet keeps the floor visible and the room looking larger.",
         look="Four shaker-front drawers under a white stone top, with space between the cabinet and the floor. A chrome faucet and an oval mirror sit over a pale vertical tile wall.",
         fit="A natural fit for main bathrooms and ensuites where floor space is tight. Stone tops for bathroom vanities are covered on our vanities page.",
         r=dict(scene="vanity", style="shaker", lower=P("fog", "satin"), hw=("knob", "nickel"), stone="white_grey", metal="chrome", mirror="oval", layout="B", seed=461)),

    dict(name="Sunnybrook", slug="sunnybrook-taupe-shaker-pantry-cabinets", door="Shaker", fin="Painted", col="Taupe", fam="grey",
         hw="Bronze bar pulls", noun="Shaker Pantry Cabinets", room="Pantry",
         hook="Taupe shaker pantry cabinets with bronze bar pulls. A full-height pantry wall with a small counter beside it.",
         lede="A tall pantry in taupe shaker doors with bronze bar pulls, set next to a short run of base and wall cabinets. Pantry storage is the one place a kitchen can never have too much of.",
         look="Four tall doors cover the pantry, two on top and two below, with a short counter and upper cabinets at the side. Bronze bars on every door. The stone is a quiet beige.",
         fit="Good for kitchens that have the wall space to fit a full-height unit. Shelving and interior layout are confirmed project by project.",
         r=dict(scene="pantry", style="shaker", lower=P("taupe", "satin"), upper=P("taupe", "satin"), hw=("bar", "bronze"), stone="beige", layout="A", seed=471)),

    dict(name="Lakeview", slug="lakeview-warm-grey-shaker-laundry-room-cabinets", door="Shaker", fin="Painted", col="Warm Grey", fam="grey",
         hw="Brass knobs", noun="Laundry Room Cabinets", room="Laundry room",
         hook="Warm grey shaker laundry room cabinets with brass knobs. Wall and base storage with a work counter.",
         lede="A set of warm grey shaker cabinets for a laundry room, with brass knobs and a counter for folding. Laundry rooms are one of the best places to add storage cheaply.",
         look="Wall cabinets above and base cabinets below, with a speckled grey stone counter and splash in between. The colour is a warm mid-grey, and the brass knobs lift it.",
         fit="Works for main-floor laundry rooms and mudrooms. A stone counter gives you a hard, wipe-clean surface for folding.",
         r=dict(scene="run", style="shaker", lower=P("warm_grey", "satin"), upper=P("warm_grey", "satin"), hw=("knob", "brass"), stone="grey", layout="C", seed=481)),

    dict(name="Bluffs", slug="bluffs-clay-slab-cabinets", door="Slab", fin="Painted", col="Clay", fam="earth",
         hw="Brass edge pulls", noun=K, room="Kitchen",
         hook="Clay slab kitchen cabinets with brass edge pulls. A warm terracotta-beige on flat doors.",
         lede="A soft clay colour, warm and slightly pink-brown, on flat slab doors with brass edge pulls. Warm earth colours are an easy alternative if cool grey no longer appeals.",
         look="The clay reads as a dusty terracotta in daylight and more neutral in the evening. Flat fronts, edge pulls along the top of each drawer, and a cream stone counter and splash.",
         fit="A good choice for people who want colour but not blue or green. Pairs with warm wood floors, brass lighting and cream walls.",
         r=dict(scene="run", style="slab", lower=P("clay", "matte"), upper=P("clay", "matte"), hw=("edge", "brass"), stone="cream", layout="A", seed=491)),
]

DOORS = ["Slab", "Shaker", "Slim shaker", "Fluted", "Inset", "Glass-front", "Traditional"]
FINISHES = ["Painted", "Natural wood", "Two-tone"]
FAMILIES = [("white", "Whites and creams"), ("grey", "Greys and greige"), ("bluegreen", "Blues and greens"),
            ("dark", "Blacks and charcoals"), ("wood", "Wood tones"), ("earth", "Earth colours")]

STONE_TEXT = {
    "white_grey": ("a white stone with soft grey veining", [("Quartz slabs", "quartz-slabs.html"), ("Porcelain slabs", "porcelain-slabs.html")]),
    "white_gold": ("a white stone with fine gold veining", [("Quartz slabs", "quartz-slabs.html"), ("Quartzite slabs", "quartzite-slabs.html")]),
    "carrara": ("a Carrara-style white and grey marble look", [("Marble slabs", "marble-slabs.html"), ("Porcelain slabs", "porcelain-slabs.html")]),
    "cream": ("a warm cream stone", [("Quartzite slabs", "quartzite-slabs.html"), ("Marble slabs", "marble-slabs.html")]),
    "beige": ("a quiet beige stone", [("Quartz slabs", "quartz-slabs.html"), ("Granite slabs", "granite-slabs.html")]),
    "grey": ("a speckled grey stone", [("Quartz slabs", "quartz-slabs.html"), ("Granite slabs", "granite-slabs.html")]),
}

assert len(CABINETS) == 50, len(CABINETS)
assert len({c["slug"] for c in CABINETS}) == 50
