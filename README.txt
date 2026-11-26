BOG COUTURE: projectM / MilkDrop preset pack (126 presets)
===========================================================
Celtic and pagan imagery, bog finds, landmarks, Irish weather, the Good Room, Y2K tech and
industrial hardcore, crashed into fashion-house glamour and neo-rave silliness (UV haze,
lasers, neon HUDs, rotating slogan towers, glitch screens). Built to be driven
by jungle, breakcore and gabber (beat detection tuned for 160-200 BPM). Every brand is made up and
everything has a hand-printed finish: boiling outlines, halftone dots, off-register inks and
photocopy grain. The artwork is original, except the eight portraits and the animals and objects in
Vols. 7 and 8, which are cut out of public-domain and CC0 photographs and paintings ("ARTWORK SOURCES.txt"
lists every one).


INSTALL (projectM standalone on Mac)
------------------------------------
1. Keep the whole "Bog Couture" folder (presets + textures together) somewhere permanent, then
   tell projectM where it is. Both paths are needed, presets AND textures:
   - In ~/Library/Preferences/projectM/projectM.properties (older builds call the file
     projectMSDL.properties):
         projectM.presetPath: /path/to/Bog Couture/presets/
         projectM.texturePath: /path/to/Bog Couture/textures/
   - Or launch with:
         projectM --presetPath="/path/to/Bog Couture/presets" --texturePath="/path/to/Bog Couture/textures"
   If you move the folder later, update both paths.
2. Do NOT put "Spare - flipped textures" inside the preset folder (see "If something looks wrong").

Smoother preset changes (optional, Steam build 2.0.0): that build freezes the picture for about
half a second every time a preset loads. Running
    "Source (for tinkering)/launcher/build_launcher.sh"
makes "Bog Couture.app" in ~/Applications: a copy of projectM with a small fix loaded, which cuts
the freeze to roughly a fifth of a second. It uses the same settings file as the Steam app.
Re-run the script after Steam updates projectM. macOS asks for microphone access again each time
the copy is rebuilt.


SETTINGS FOR A 7-HOUR NIGHT (projectMSDL.properties)
----------------------------------------------------
   projectM.displayDuration = 30        (seconds per preset; 126 presets = ~63 min loop)
   projectM.transitionDuration = 2
   projectM.hardCutsEnabled = true      (jumps to a new preset on a big drop)
   projectM.hardCutDuration = 15
   projectM.shuffleEnabled = true
   projectM.fps = 60                    (drop to 45 or 30 if the MacBook Air gets hot)
   window.fullscreen = true
   If you run ONLY this pack, you can also set projectM.meshX = 32 and projectM.meshY = 18.
   None of these presets use the per-vertex mesh, so that saves CPU. Leave the defaults if
   you mix in other preset packs.

Each preset counts time from when it loads and picks a random seed each time it comes round,
so it's as crisp in hour 7 as in minute 1 and repeats don't look identical.

The Mac:
   - Keep the charger in, and raise the Air off the table for airflow (it has no fan).
   - Stop it sleeping: open Terminal and run   caffeinate -d
     (leave that window open; Ctrl-C ends it).
   - Turn on Do Not Disturb so no notifications pop up on the projector.
   - Close everything else (browsers especially) before the night.

Audio: projectM listens to an audio INPUT, not the Mac's own output.
   - At the party: pick the Denon X1800 as the input. On the mixer, set
     Utility > Advanced Audio > USB Audio so Master goes to USB 1/2.
   - At home with music playing on the Mac: use BlackHole (free loopback driver) plus a
     Multi-Output Device, and pick BlackHole as the input.
   - Allow microphone access when macOS asks, or projectM hears nothing.


THE PRESETS
-----------
Slogans: only from the approved list in SLOGANS.txt, and one at a time. Each slogan preset picks one line when it
comes on and keeps it until a drop; where a preset shows several at once (stacks, towers, marquees) they all say
that line. Errortext P303, Weather Board, Newsroom and The Count are the exceptions: there the list is the joke.
Presets where the picture is the point carry no slogans at all.

Vol. 1: Bog Couture
01 Knotwork Wormhole        - two-colour tunnel of Celtic interlace that spins with the kick; mirror phrases
02 Flower of Life Pressure  - sacred-geometry linework with trails, colour walks round the wheel
03 Fairy Fort Fractal       - fractal sky over the Kilmogue portal tomb (Co. Kilkenny) and real standing stones
                              under the real moon, all from photographs; lightning lights up the stone
04 High Cross Gabber Strobe - bone-white Celtic symbols on emerald knotwork, red ghosts thrown out on kicks; every
                              other strobe a real stone instead: Muiredach's high cross, the Kilmogue dolmen, a
                              standing stone, the Newgrange entrance stone
05 Triskele Heel Vortex     - a triskele that turns into a pink stiletto, kick-stamped ghosts, spiral ground
06 Runway at Newgrange      - catwalk models from 1960s fashion-show photographs strutting on the beat, Newgrange
                              itself on the horizon with the solstice sun rising behind it, real standing stones
                              beside the runway, paparazzi sparkles; NEWGRANGE FASHION WEEK
07 Heel Storm               - three layers of falling heels, handbags, cars, lipsticks, perfume and sunglasses (the
                              photo cut-outs), small and dim far off, big with drop shadows up close; snare flips a
                              few to negative, hats glint, a drop twists the storm into a vortex. No slogans
08 Maison du Bog            - fashion-ad cards changing colour and item, glitch on treble
09 Handbag Kaleidoscope     - two-ring kaleidoscope of fashion items and triquetras on a mandala; every eighth flash
                              the deck deals in: the inner ring turns into real court cards printed in the preset's
                              inks, the outer ring into the four suits
   (05-09: since the 26 November review the heel, handbag, car, sunglasses, lipstick and perfume are cut out
    of photographs, printed in three tones; the car is a front three-quarter view)
10 Bring Your Own Logo      - your images (user1-4.png) on two-ink wallpaper, pink copies thrown out on kicks. Until
                              you add your own, the four are the traced stag, stiletto, Testarossa and hare as
                              three-ink screenprints

Vol. 2: Collisions
13 Silage Bale Monogram     - silage bales as quilted luxury handbags on a monogram canvas; along the bottom,
                              the approved slogans, a new one every eight kicks
16 Puca Morph               - the puca's shapes, cut out of photographs: hare, stag, raven, swan, owl, ram, black
                              horse and wild goat, shapeshifting one into the next, each printed in its own ink
17 Giants Causeway Soundsystem - basalt hexagons as a neon LED wall, pumping like speaker cones
18 Murmuration Wordmarks    - starlings swarm into the approved slogans at sunset, standing stones and the Kilmogue
                              dolmen (from photographs) in silhouette on the horizon; 52 pickup on the drop: the
                              word bursts into a deck of cards that tumble through the flock's currents and are
                              dealt back into place
19 Salmon of Knowledge      - the striped sun setting into the water; the approved slogans turn round it like a
                              kaleidoscope, rain down onto the water and leap out of it, reflected below
20 Gabba Gaeilge            - the classic: the giant triskele stomping round a third of a turn on every kick between
                              bands of hazard tape, an approved slogan slammed over it on every capped flash; a
                              hazard-tape tunnel; a wall of slogans with a triskele window into the negative; three
                              triskeles in a row, one each for the kick, the snare and the hats

Vol. 3: The Raid (shapes melt into each other)
22 The Good Room            - sixteen real objects (teapot, mug, sliced pan, spud, biscuit tin, milk bottle, switch,
                              decanter, kettle, telephone, radio, toaster, cup and saucer, clock, armchair, lamp)
                              melting into each other on a doily, printed like transfer china in the wallpaper's
                              inks
24 Landmarks in Weather     - Poolbeg, St Canice's and its round tower, Kilkenny Castle, Hook Head, the Kilmogue
                              dolmen, the Spire, the Cliffs of Moher and Muiredach's high cross, cut out of
                              photographs and printed in three inks, melting into each other through rain, sun and
                              rainbow, and storm with real lightning; FIERCE MILD and the wind that cut the bollocks
                              off you
25 Y2K Industrial Meltdown  - real tech and kit (computer, video, floppy, mobile, pager, mouse, games console,
                              cassette, oil drum, extinguisher, cog, girders, spanner, padlock, cooling towers, hard
                              hat) melting as a phosphor print, CRT burn-in trails, system-message bar
26 Neo-Rave Ceili           - acid smileys, inflatables and placards (CUP OF SCALD, AMEN, LADS, ANY CRAIC?...): the
                              op-art checks with the big shape melting from object to placard; a crowd of placards
                              waving under the lasers; two rings of smileys dancing round each other, swapping on
                              the snare; real traffic cones bouncing and whistles swinging under glow sticks. On the
                              drop a heap of real balloons falls through
27 Everything Melts         - six tiles, each melting through photographs of Good Room objects, landmarks (St
                              Canice's, Kilkenny Castle, Poolbeg, Hook Head...) and tech, in neon three-ink print

Vol. 4: Neo-Rave Bog (UV haze, lasers and screen visuals)
28 Saint of the Bog         - rainbow sunburst halo and double neon hexagon; inside, saints in real stained glass
                              (Patrick, Brigid, Brigid by Michael Healy, Columba by Karl Parsons) in full colour;
                              every five seconds the window breaks into big leaded glass pixels and builds back up
                              as the next saint, and a snare knocks it into pixels for a moment
29 Pixel Riot               - rainbow pixel blocks making pictures: an animal, a Celtic symbol, a piece of Y2K tech,
                              a Kilkenny dolmen (the animals, tech and dolmens cut from photographs). Each picture
                              holds for ten flashes; the next arrives over two seconds, block by block: turning over
                              like cards in a wave from the corner or from the middle, flying in as the old one
                              flies out, or turning at random
30 HUD Ceili                - neon square tunnel, sliding brackets, dashed rings, LED chase and
                              Celtic key boxes; the whole palette rotates on the beat
31 Mirror Beasts            - two neon beasts face to face like a heraldic pair, cut out of photographs (sixteen
                              animals, from Puca Morph's hare and stag to a wolfhound and a peacock), printed in
                              three inks by their own tones and melting into each other; reticle, lens flares; the
                              snare swaps the inks
32 Slogan Stack             - slanted, scrolling stacks of the approved slogans in rotating neon colours; 52 pickup
                              on the drop: the stacks burst into a deck of cards, dealt back face up
33 Slogan Towers            - glass towers of the approved slogans turning in 3D, colours running up and round them
                              and jumping on the beat; three towers, a carousel of seven seen from above, and one
                              huge tower like a combination lock, rows clicking round on every beat
34 Turbine Mandala          - black, red and bone turbine rings round a red triskele, every other ring spinning the
                              four suits; a tunnel of turbine rings; the card wheel (twelve cards round a roulette
                              rim, a big suit turning over on the snare); overdrive, six ways in every colour.
                              Scenes change through an iris, a clock hand or ring by ring
35 Liquid Mosh              - a liquid glitch collage where everything melts: red and cyan with the fashion
                              photographs; acid rainbow swirl with Celtic symbols, folded six ways; datamosh blocks
                              in neon green and magenta with the puca's animals; a gold and purple drip, four ways

Vol. 5: Cross-Pollination (the strongest ideas bred with each other)
36 Slogan Wormhole          - a tunnel whose rings alternate between slogans and knotwork, spinning against each
                              other, with a triskele in the portal; a drop reverses the flight, and the slogan rings
                              burst into a deck of cards that is dealt back (52 pickup)
37 Turbine Beasts           - the black, red and bone turbine as a full tunnel of rings, half of them carrying the
                              four suits (hearts and diamonds red, spades and clubs ink); the animals cut out of
                              photographs shapeshift in the hub, printed in bone, red and ink
38 Hazard Halo              - sunburst of hazard-yellow wedges with chevrons racing outward, tape band, one
                              enormous slogan slammed on it; snares throw red and cyan ghost copies
39 Slogan Meltdown          - three rows of slogans printed crisp, one row per flash, melting as liquid in between;
                              snares stamp Celtic symbols and animals (from photographs) that melt with them
40 Stack Canyon             - a corridor in perspective: slogan stacks for walls (readable on both sides),
                              op-art floor, knotwork ceiling, light at the end; a drop sends you backwards
41 Puca Stampede            - rings of five animals cut out of photographs flying out of an op-art tunnel at you,
                              each printed in its ring's ink by its own tones, shapeshifting as it comes; mirror and
                              kaleidoscope phrases
42 Hex Marquee              - an LED wall of hexagon pixels with a giant slogan scrolling across it; a drop
                              lights the whole wall
43 Tile Riot                - a sheet of tiles, each melting between a Good Room photograph and a piece of tech;
                              every eight flashes each tile deals itself a new pair, so all 32 come round; a drop
                              re-cuts the sheet

Vol. 6: New Concepts
44 N17 Night Drive          - outrun night road with yellow dashed edge lines, cat's-eyes, poles and wires, real
                              landmarks (photographs) on the horizon catching the sunset, and 200 BPM speed signs
                              coming up at the roadside
45 Ogham Matrix             - digital rain in ogham script; a slogan three screens wide drifts through it
46 Errortext P303           - a teletext page: slogans in chunky mosaic blocks, a live three-band level
                              meter, a page number that goes up on every drop
47 Tractor Beam             - a flying saucer over the fields at night taking the animals (cut out of photographs,
                              lit by the beam) up its beam; two real portal tombs on the horizon, Kilmogue (Co.
                              Kilkenny) and Brownshill; it darts somewhere new on a drop
48 No Mink                  - the NO MINK sign on its pole, lanes of mink running past behind it, a red X
                              landing on them with the kick; the sign spins on a drop
49 Spud Slots               - three-reel slot machine of real Good Room objects; a drop pays out three spuds
50 Stained Glass Ceili      - a rose window of jewel panes in black leading round a gold Celtic medallion
51 Bodhran Chladni          - the patterns sand makes on a vibrating drum skin; each snare retunes the drum
52 Screensaver at Newgrange - the bouncing-logo screensaver: the real Newgrange entrance stone (a photograph) over
                              MAISON DU BOG, new colour off every wall, trails behind it; three more logos join in a
                              snare roll

Errortext (teletext; it was Bogtext until the 26 November review)
46 Errortext P303 is the acid page; these two run the whole service:
53 Errortext P100           - one big screen working through the pages (index, news, weather with a map of
                              Ireland and live rain, sport, TV listings, lotto with rolling numbers) and
                              three small screens showing what's next. A running clock and page number in
                              the header. A drop cuts every screen to P112, STATUS RED: RAVE.
54 Errortext Wall           - a wall of televisions all tuned to Errortext: twelve small screens, or one big
                              and three small, or two medium over four small, re-arranging on a drop


Vol. 7: The Thirty (thirty picked from the ninety ideas in "CONCEPTS.txt")
Each of these is several scenes in one. It moves to another scene every dozen flashes or so, and on every
drop, with a one-second dissolve, and each has its own surprise on the drop.

The greats (likenesses traced from public-domain portraits)
55 The Joyce Tenner         - a banknote: guilloche rosettes, Joyce engraved in the oval, CENTRAL BANK OF THE BROWN
                              MOUNTAIN, TWO HUNDRED BPM. Also the rosette close up, a wall of notes with all eight heads, and
                              the note held to the light. Negative inks on a drop
56 Wilde Pop                - pop-art screenprints of Wilde in clashing inks: four panels, one huge, a wall of
                              twelve, sliding strips, a quip along the bottom. On a drop every panel is a different great
57 Yeats' Gyres             - his two interlocking cones and the 28 phases of the moon; side-on, down the gyre,
                              across his portrait, and the wheel of moons. The cones swap ends on a drop
59 Hamilton's Bridge        - the quaternion formula glowing in the stone of Broom Bridge, a wire globe changing
                              axis on every kick, Hamilton in chalk on a slate, four globes nested; a tesseract (a
                              four-dimensional cube) turning, its edges in the colours of i, j and k; a quaternion
                              Julia set melting as its slice drifts through four dimensions
66 Stamp Album              - all eight on definitive-style stamps: the sheet, one big stamp, a strip, a first-day
                              cover. A postmark lands with the kick; a drop cancels the lot

Celtic mist
60 Rave Away                - a moonlit lake and layered mist; a choir of moons; under the surface, shafts of
                              moonlight; the northern lights. No words. The mist parts into dawn on a drop
62 Harp Strings             - twenty-six strings, low ones on the kick band, middle on the mids, top on the highs;
                              the harp and harpist, a wall of strings, a wheel, a weave. A glissando on a drop

Early-90s telly
67 Errortext 888            - subtitles for the tune ([SNARE ROLL. BRACE.]) under a wholesome programme about a
                              puffin, a mink, a harpist and two teapots
68 Douze Points             - the song-contest scoreboard on teletext, voted on by the lads in the chipper. Twelve more
                              points for Ireland on every drop
80 Closedown                - the test card with colour bars that are the tune's spectrum; the station clock,
                              one tick per kick; WE APOLOGISE FOR THE BASS; and the vertical hold gone under
                              NORMAL SERVICE WILL NOT RESUME. A drop switches the set off and on again
83 Ident Ceili              - a station ident for KILKENNY ONE: a gold St Brigid's cross quarter-turning over clouds on each kick,
                              a wall of little crosses, the cross taken apart. Its arms fly out on a drop
84 Rewind                   - taped off the telly: video feedback under tracking bands, dropouts, PLAY and the
                              counter; one scene taped over the Errortext weather. REWIND on a drop

90s home, toys and machines
63 Fairy Lights             - the eight functions on the Christmas-lights box, one after another (eight scenes)
64 Spirograph               - three biros in a toothed wheel, really drawing; new wheel every eighth snare; black
                              paper and neon inks on a drop
65 Flying Teapots           - the flying-toasters screensaver with two real teapots on wings: diagonal flight, a
                              migrating V, straight at you, a wheel round one enormous teapot
69 Snake                    - the phone game playing itself; two snakes; the snake as a Celtic band; the phone
70 Defrag                   - the disk defragmenter tidying blocks in time; a drop scatters the disk again

Parish, party and place
72 Rain on the Window       - the town's lights behind wet glass; a message written in the mist with a finger;
                              the street inside one huge drop; a windscreen with the wiper keeping time
73 Fireworks over the Bog   - a shell on every kick, doubled in the bog pools; under one gold willow; KEEP 'ER LIT
                              as a set piece; the finale
76 Parish Hall Disco        - a real mirror ball throwing dots round the hall, bunting, the tea urn, and the box of
                              four lamps: red on the kick, yellow on the snare, green and blue on the hats
77 Forty Shades             - the patchwork of fields from the air, with sheep and cloud shadows; the same fields
                              in colours they never were; as a map; from much higher up
78 Greetings from the Bog   - the big-letter postcard (GREETINGS FROM KILKENNY), a different moving scene in every letter; inside the
                              letters; inside out; and the back of the card, written and stamped
79 Book of Kells Rave       - a page of the gospel book: vellum, knotwork border, a symbol in rings of colour, the
                              margin animals loose (peacock, bull, eagle, cat, the wolfhound after the hare, salmon,
                              cockerel, cut out of photographs and coloured like the book's margins), a page of
                              script, deep in the interlace. A drop turns the page to night: dark vellum and glowing
                              inks


Vol. 8: Thirty More (thirty more from the bench in "CONCEPTS.txt", same build as Vol. 7: four scenes each,
a new scene every dozen flashes or so and on every drop, and a surprise on the drop)

Screens and telly
85 Lotto Drum               - balls tumbling in the drum, one out per kick; the line of drawn balls; one ball
                              close up; IT COULD BE YOU and TAKE THE GAMBLE
88 Weather Chart            - isobars and fronts swirling in; the satellite swirl; the rainfall radar (RAIN.
                              THEN MORE RAIN.); the five-day forecast, which is rain (RAIN WITH A CHANCE OF TEA)
89 Breaking Beat            - news titles: the wire globe, the strap and ticker (LIVE FROM THE BROWN MOUNTAIN,
                              MORE TO FOLLOW AT 174), the countdown clock, a wall of BREAKING BEAT
90 Owl Cam                  - barn cam in night vision, real barn owls (from photographs): perched, close up,
                              in flight in thermal, and the four-camera split
91 Dial-Up                  - the modem handshake as a waterfall; CONNECTING AT 200 BPM; a page loading under
                              UNDER CONSTRUCTION; YOU'VE GOT POST
92 Bogamp                   - the skinned MP3 player, SPINAMP: the player, its bars full screen, the equaliser,
                              and the playlist of DJ Yer Man's four: Roll the Bass, Rolls Ahead, Oops I Dropped
                              the Bass, and Quit Playing Games With My Donk
93 Wake.exe                 - Wake.exe is not responding (and leaving copies of itself everywhere); the blue
                              screen; It is now safe to stick the heating on; the EIREOS start-up screen
94 Calculator Words         - the calculator typing a digit per kick, then turned upside down: 0.7734 reads hELLO.
                              The display close up, a wall of calculators, the keys

Home, toys and machines
101 Bog Paint               - the 90s paint program: the window, the canvas, zoomed in, three windows. The fill
                              bucket on the kick; Save changes to the afters? on the drop
102 Aran Hypercolour        - a real Aran jumper (from a photograph) in heat-sensitive dye, warm where the music
                              touches it; cables crossing over and under; the Fair Isle sheep; the label; the jumper
                              tumbling in the wash. Five dye pairs, a new one on every drop
104 The Copybook            - I must not rave in class and I must not drink tea in class, writing themselves; doodles in the margin; sums that all come
                              to 200; the times tables on the back. A gold star on the drop

Parish, place and nature
105 Lighthouse              - a real striped lighthouse at night, beams through the rain; inside the lamp room;
                              from a boat in the swell; the radar, MALIN HEAD: GALE 8
106 Wild Atlantic           - rollers with a rainbow in the spray; inside the tube; foam lace on the sand; sunset,
                              the sun glowing with slow rays and its path burning on the water
107 Jellyfish               - Galway Bay: real jellyfish, one, a bloom of nine, six from below against the
                              surface, the long-tentacled one. Neon on the drop
108 Constellations          - THE TEAPOT, THE MINK, THE HARP joined up in the stars; the turning sky; the star
                              atlas; a sky full of them
110 Neon Chipper            - CHIPPER and OPEN LATE (one letter failing) in the rain, a gull waiting; the tubes
                              close up; the menu priced in BPM; the sign in a puddle
111 Fingerpost              - the crossroads sign with too many arms (BALLYGOBACKWARDS 7, THE RAVE 200, AN LÁR);
                              one arm; a wood of signposts; the map. The arms spin free on the drop
112 The Merries             - the big wheel and its bulbs, the waltzer from above, the gallopers (two 1930s carousel
                              horses, the stag and the hare), ADMIT ONE
113 Ninety-Nine             - a real ninety-nine (cut from photographs, the Flake pushed in properly): the swirl
                              piped up the cone and the Flake going in; a conveyor of 99s, every Flake jumping on
                              the snare; the van (MIND THAT CHILD) with a 99 held out of the hatch; a gull face to
                              face with one; a kaleidoscope of 99s
114 Rainbow Road            - every band has its own part of the music and flares when it hits (red the kick, green
                              the snare, blue the hats...): a double rainbow; a tunnel of rainbow rings; the bands
                              as strings; END OF THE RAINBOW and the pot of gold; the bow as a level meter; a
                              rainbow mandala stomping round on the kick


The Causeway crosses (26 November 2026)
Giants Causeway Soundsystem bred with the others: the column tops as a neon LED wall with speakers pumping,
rings of light running out with the bass. Where there are words or pictures, each big basalt column is a panel
of small LED hexagons. They take the numbers left by the presets that were cut. Four scenes each, like Vol. 7.
11 Causeway Slogans         - the approved slogans as a marquee on the wall; flying low over the columns at sunset
                              (near columns on the kick, middle on the snare, far on the hats); the causeway rolled
                              into a tunnel with a speaker at the end; a turning kaleidoscope with a real court card
                              lit on the small LEDs of every slice
15 Causeway Errortext       - the teletext on the wall: the ERRORTEXT logo, the headlines panning past, the
                              weather map of Ireland with rain rings and lightning, the subtitles for the tune
109 Causeway Puca           - the animals cut out of photographs (now sixteen) on the LED wall, each with a bright
                              rim and a border of unlit LEDs so it reads against the causeway: one big animal
                              changing column by column; two running along the causeway; one at the far end of the
                              causeway tunnel; a heraldic pair face to face


Vol. 9: The Evening Review (26 November 2026: new presets in the numbers the cuts left, then 115 on.
Four scenes each, like Vols. 7 and 8)

More from the Causeway
12 Causeway Stampede        - the herd pouring out of the causeway tunnel at you, rings of five animals cut out of
                              photographs growing as they come; the herd galloping along the causeway in three lanes
                              under a band of LED chevrons racing the way they run; flying low over the columns at
                              sunset with a raven, a swan, an owl and an eagle crossing the sun; six animals running
                              round a pumping speaker, changing column by column every fourth snare
14 Causeway Chase           - the animals after each other on the LED wall, a new pair every fourth snare (the
                              wolfhound after the hare, the fox after the cockerel, the eagle after the salmon, the
                              cat after the raven): the chase across the causeway, the hunted one jinking on the
                              snare; a duel face to face; one animal huge, its outline running out across the wall
                              in rings of light; the chase round the mouth of the causeway tunnel

Marquees (Hex Marquee's family)
21 Suit Marquee             - Hex Marquee dealt from a deck: the LED wall's pixels are spades, hearts, diamonds and
                              clubs. The giant slogan in one suit; a giant suit beating like a heart with a slogan
                              cut through it; two lines going opposite ways, red over bone. New scenes turn the
                              board over card by card; a snare turns a scatter of cards right over
23 Flip-Dot Marquee         - the flip-dot sign on the front of the bus: discs turning over column by column to
                              spell the approved slogans; a big board scrolling; the departures wall, five boards
                              each changing in its own time. A drop sweeps a band of discs over and repaints them
58 Ribbon Marquee           - the LED ribbon boards round a stadium's tiers, each scrolling its own slogan its own
                              way, the crowd's phone lights between; one ribbon twisted into a helix; lying on the
                              pitch looking up, the tiers as rings round the night sky

Celtic geometry, again (designs traced from J. Romilly Allen's 1904 drawings)
61 Knotwork Deck            - Knotwork Wormhole lined with playing cards: Celtic card backs (knotwork, a triskele in
                              the oval) and faces, turning over in a wave down the tunnel on every flash; the tunnel
                              twisted into a spiral; unrolled into a wall of cards doing a card stunt; a
                              kaleidoscope. An Ace spins at the far end; a drop deals a new colour of backs
71 Kells Wormhole           - a writhing knotwork tunnel with friezes of real Celtic designs (the Newgrange triple
                              spiral, Book of Kells roundels, cross-shaft interlace) in neon; a tunnel that changes
                              shape every second flash; two wormholes orbiting each other; the knotwork as a
                              spinning ball
74 Metatron Pressure        - the flower of life drawing itself ring by ring like a compass; Metatron's cube
                              snapping flat on every flash and turning away into 3D; pressure waves running out
                              through the endless lattice; a tunnel of the lattice zooming in forever
75 Flower of Life Dancefloor - every petal of the flower of life a light-up disco tile: the floor from above, in
                              perspective under a mirror ball, cut into rings that click round like a lock, and the
                              tiles come loose and spin. Kick: the centre; snare: a ring of light runs out
81 HUD Kells                - HUD Ceili with real Celtic designs as the instruments: the Kells roundel as the
                              gunsight, interlace scrolling up the side panels, lock-on brackets jumping to a spiral
                              target on every flash; a radar sweep over the Newgrange slab; a vector scope drawing
                              one design at a time; the square tunnel framed in interlace
82 Celtic Hologram          - the traced designs as holograms: glass panels on a carousel round the Newgrange
                              spiral; a neon grid floor with the Kells roundel as a striped setting sun; one design
                              in six layers of colour that spread on the kick; shattered into hex shards
115 Hypercolour Sleeve      - the hypercolour Aran knitting as a tunnel: down the sleeve with warm rings flowing
                              away and a warm streak spiralling along the knit on the snare; the ribbed cuff end-on;
                              a knitting machine knitting one of the Celtic designs into a Fair Isle panel; a
                              kaleidoscope of cables

Errortext, a page each (the new page paints in over the old one from the top, the way a real set did it; the
header's page number and clock are live)
86 Errortext P100 Index     - the front page: a cursor works down the index a flash at a time, keying each page
                              number into the header; the ERRORTEXT logo huge, its blocks arriving one by one; the
                              whole service as a wall of nine pages; and the page search, the header counting
                              through the pages in green. On a drop every row takes a new colour
87 Errortext P101 News      - four stories, a subpage each (RAVE CONFIRMED FOR THE BROWN MOUNTAIN, IMMERSION ON IN
                              FRESHFORD SINCE 1997, MAN DROPS PENNY: SEARCH CONTINUES, SHEEP BLOCK ROAD OUTSIDE
                              INISTIOGE), each typing itself out, then its picture developing block by block; the
                              SIZE button; all four subpages at once; MIX. A drop boxes NEWSFLASH: SCENES AT THE
                              BROWN MOUNTAIN across the page
95 Errortext P160 Weather   - the map with the weather on it live: a rain band crossing the country with the bass,
                              sun over Kilkenny, lightning on the snare; the map huge with a low coming in from the
                              Atlantic; the towns typing in with wind bars that are the music's three bands; the
                              five-day outlook (sun, cloud, rain, thunder, a cup of tea). STATUS RED on a drop
96 Errortext P200 Sport     - the latest scores typing in like the old vidiprinter; racing from Gowran Park, six
                              runners named after the approved slogans galloping across the page; the Soundsystem
                              League table; and CALLAN v THOMASTOWN in giant blocks, a point every fourth snare.
                              GOAL!!! on a drop
97 Errortext P300 TV        - KILKENNY ONE with the NOW bar working down the evening; KILKENNY TWO and the radio
                              (SPIN 103, FM 10MORE...), each station's meter one of the music's bands; TOP OF THE
                              POTS, re-done every six flashes; and channel hopping, the picture rolling as the set
                              changes channel
98 Errortext P180 Travel    - ROADWATCH, a map of County Kilkenny with traffic moving with the bass and one road
                              jammed; DEPARTURES, the statuses flicking over (23:59 THE BROWN MOUNTAIN: TRAIN!!!);
                              LOST PROPERTY, and once the sheep is listed the sheep walks off across the page; and
                              SAIL N RAIL, the boat crossing towards a striped lighthouse
99 Errortext P190 Horoscopes - twelve signs over three pages, the sign in focus lit and its lucky BPM rolling like a
                              fruit machine; the wheel of fortune, faster in a roll and flying on a drop; one sign
                              in giant rainbow blocks; all twelve stepping up a row on every kick
100 Errortext P400 Tonight's Hand - the party's deck of cards on teletext: five cards dealt face down and turned one
                              per kick, the hand called (and for ten flashes after a drop a ROYAL FLUSH); one card
                              huge, flipping every second flash; the whist drive results from Callan parish hall
                              with the rules of Twenty-Five; the whole deck dealt face up

Telly, again
103 Fast Forward            - Rewind's worn tape with the remote in someone's hand: a nature programme, Wild
                              Kilkenny (the puca's animals, from photographs), in PLAY, FF with the search bars,
                              PAUSE juddering a frame on per kick, and SLOW. REWIND spirals it back on a drop
116 Pick a Card             - the Saturday night magic show, taped off the telly: the fan (PICK A CARD), the cascade
                              from hand to hand, IS THIS YOUR CARD? on a card the size of the screen, the ribbon
                              spread turning over. A drop rewinds the trick
117 Weather Board           - the forecast on the old magnetic board: County Kilkenny in its real outline with the
                              neighbouring counties pale round it, a symbol slapped on with each kick at eight
                              towns, each where it really is (Castlecomer, Urlingford, Kilkenny, Callan,
                              Graiguenamanagh, Thomastown, the Brown Mountain, Mooncoin), FIERCE MILD; the wind
                              round a low over Ireland (I'M SURE THE WIND HAD CUT THE BOLLOCKS OFF YOU); the
                              temperatures across the county; the town forecasts (RAIN WITH A CHANCE OF TEA). A
                              heatwave on the drop
118 Jet Stream              - the jet stream racing in the forecasters' colours; down the eye of the storm in
                              satellite infrared; the lightning map, a strike per snare; the barometer in the hall
                              (a real one, from a photograph) swinging to STORMY with the bass. STATUS RED on a drop
119 Newsroom                - the video wall (twelve stories, then one picture across all of them); the markets, a
                              live chart of the bass, mids and tops; BREAKING BEAT in chrome slamming in; four of
                              the animals interviewed down the line from four towns
120 The Count               - the count centre with the approved slogans standing: the swingometer, the race to the
                              quota (ELECTED), the map in hexagons with declarations sweeping it, the tally sheet. A
                              drop elects one, with confetti
121 Flash of Genius         - more Hamilton: the Hopf torus with its rainbow circles flowing, the gimbal (its middle
                              ring swings flat on the drop), a grid of cubes all turning in a wave on each flash,
                              his portrait as a field of turning arrows

Gabba Gaeilge, mutated
122 Gabba Engine            - Gabba Gaeilge as a machine: hazard-striped gears turning a tooth per kick round a
                              triskele hub; eight pistons, each slamming to its own part of the music; the press
                              stamping a row of Celtic symbols into a plate, red-hot, sparks on the snare
123 Gabba Cubes             - Gabba Gaeilge in 3D: cubes whose faces are its panels (triskele, hazard tape, a row of
                              Celtic symbols): one big cube tumbling; eight turning in a wave; inside the cube, the
                              room turning round you
124 Gabba Kaleidoscope      - Gabba Gaeilge through a kaleidoscope: folded six ways and stomping round; three ways
                              and twisted into a spiral pouring outward; mirrored into a wallpaper. A plate of
                              Celtic symbols in the middle

The deck of cards (the party's theme). Also dealt into Handbag Kaleidoscope, Causeway Slogans, Turbine Mandala,
Turbine Beasts, Suit Marquee, Knotwork Deck, Pick a Card and Errortext P400, with 52 pickup on the drop in Slogan
Stack, Slogan Wormhole and Murmuration Wordmarks. The cards are cut from an 1860s hand-coloured deck in the British
Museum
125 Solitaire Win           - the end of a game of patience on a 90s PC: real cards leave the four piles of kings on
                              the kick and bounce down the screen in the old jerky steps, each leaving a trail of
                              copies of itself; green baize, neon, four cascades mirrored, and the trails pouring
                              into a turning tunnel. Snare: every card in the air flips over. Drop: cards leave
                              twice as fast, trails go rainbow
126 House of Cards          - a house of real cards on the card table, five storeys, forty cards, going up a card at
                              a time on the kicks and snares through the breakdown; the drop brings it down and the
                              dealer starts again (if no drop comes, it stands about fifteen seconds and falls
                              anyway). The table under its lamp; neon with a reflection in black glass; four houses
                              point to point as a kaleidoscope; close on the top storeys


Not in this set
The folder "Not in this set" at the pack root holds presets taken out of the pack. In the 26 November review:
11 Crann Bethadh Breakdown and 15 Hiace Haute Couture (cut), and 109 Counting Sheep (kept for another night).
In the evening review: 12 Morrigan Fashion Week, 14 Ladies Day at Newgrange, 21 Iron Age Hair Gel, 23 Bog Finds,
58 Children of the Night, 61 The Hooded Raver, 71 Mixtape, 74 Showband Tinsel, 75 Ceili Formations, 81 The Bog
Den, 82 Bogbag, 86 Bingo Night, 87 The Sunday Pitch, 95 Lava Lamp, 96 Plasma Ball, 97 Magic Eye, 98 Pocket
Sheep, 99 Dot-Matrix Banner, 100 Slide Night and 103 Biscuit Tin. To use one, copy it into Bog Couture/presets.
(Some numbers are now taken by new presets, so a copied one may share its number with another.)


HOW IT LISTENS
--------------
Every preset, old and new, reacts to more than the kick:
- Kick: zoom punch, lurches, the main flash (as before).
- Snare: slices of the picture jump sideways for the length of the hit; in a roll they jump further.
  The Vol. 5 presets add their own snare move (ghost copies, white rings, stamped animals).
- Hats: foil flecks light up across the picture; in Vol. 5, seams, spokes and outlines glint.
- Breakdown and drop: when the tune strips back, the picture drops to about 70% brightness with muted
  colour. When it comes back (or a snare roll lets go) the picture lunges towards you and colour and
  brightness surge for a couple of seconds. Vol. 5 presets also reverse direction or change inks.
- Filter sweeps: colour follows how present the highs are.
- Rolls and risers: camera shake once the tension builds.
projectM can barely hear sub-bass (its "bass" band is everything under about 3.7 kHz), so a drop is
detected from the level jumping or a roll ending, not from the sub coming in.


THE HYPNOTIC LAYER
------------------
Three things are layered over the Vol. 4 presets, and over many of the earlier ones:
- Echo tunnel: each frame leaves a fading copy of itself that spirals away from, or into, the
  centre, so bright shapes drag trails. It lurches forward on every kick.
- Camera punch: the whole picture zooms in a few percent on each kick.
- Phrases: about every 8 seconds, on a beat, the preset changes mode: the tunnel reverses, the
  spin may flip, and the picture switches between normal, mirrored, four-way mirrored and a
  rotating six-fold kaleidoscope. So one preset never sits still for its 30 seconds.
To tune a preset, change its amp=dict(...) line in build_presets4.py (decay = trail length,
zoom = tunnel speed, spin, hue = rainbow drift in the trails, punch, modes). Pixel Riot, Slogan Towers,
Turbine Mandala and Liquid Mosh were rebuilt as scene presets in the evening review (build_presets9c.py) and no
longer use this layer.


HOW THE MELTING WORKS
---------------------
The Vol. 3 shapes are stored as distance fields: each pixel holds how far it is from the shape's
edge. Blending two of those melts one shape into the other. Edges stay sharp at any size, and the
outlines and glows come for free. Each morph costs two texture reads, which is why it's light
enough for a 7-hour night on the Air.


YOUR OWN IMAGES
---------------
Replace textures/user1.png to user4.png with your own picture (same file name). A square PNG
about 1024 x 1024 with the artwork on a transparent or black background works best.
The pack ships with four traced pictures in those files (a stag, a stiletto, a Testarossa and a hare, printed in
three inks); the old ring logos are in the backup folders and the git history.


IF SOMETHING LOOKS WRONG
------------------------
- Scenery but no symbols, animals or lettering? projectM can't find the textures. Check that
  projectM.texturePath points at "Bog Couture/textures" and that the folder hasn't moved.
- Images upside down (heels, text and models flipped)? Some projectM builds load images
  vertically flipped. Copy everything from "Spare - flipped textures" over the files in
  "Bog Couture/textures" (same names), then restart projectM. (Not needed on the Steam build,
  projectM 2.0.0: checked there and everything is the right way up.)
- The whole scene upside down, or a preset that's black or gets skipped? Note the preset name
  and tell Claude. It will be a small shader fix.


FLASHING
--------
Full-screen flashes, inversions and drop surges all go through one channel that cannot fire more
than twice a second, whatever the tempo. Kicks and drops use it, and snares do when the kicks are
sparse, so the pack flashes more often than it used to but never faster than that. A kick that
lands inside the half-second after a flash still punches, at about half strength. Snare, hat and
roll reactions are kept local (slices, flecks, outlines).
Measured, not just designed: with a real jungle track playing (breakdown, drop and 9 seconds of
groove), every one of the 114 presets the pack had then came in at 2 or fewer full-screen flashes in its busiest second,
counting any rise and fall of at least 10% of full white in the whole-screen brightness. The Vol. 7 and
Vol. 8 presets start in a random scene, so each of their 241 scenes was also measured on its own: all at 2
or fewer. (That second pass found scenes over the limit in five presets, which were then changed: Fairy
Lights, Stamp Album, Parish Hall Disco, Closedown and Bog Paint.)
After the 26 November review every new or changed preset was measured again: the three Causeway presets
scene by scene, Salmon of Knowledge, Puca Morph, Lotto Drum (scene by scene), Handbag Kaleidoscope and the
presets using the new photo sprites and lettering. All at 2 or fewer. The same again after the evening review:
every one of the 32 new presets and every reworked one, scene by scene where it has scenes (the 52 pickup and
the other drop effects measured across a drop). All at 2 or fewer; about a third of the scenes sit right at 2.
That is one section of one track (presets 01-84 measured on 25 November 2026, 85-114 on 26 November). To
repeat it on any track: "Source (for tinkering)/mactest/flash.sh" for whole presets and "modeflash.sh" for
single scenes.
There's still plenty of flashing, so put up a strobe notice if people you don't know are coming.


FOR TINKERING
-------------
"Source (for tinkering)" has the Python that generated everything:
  textures.py ... textures4.py              - drew the Vol. 1-4 textures and distance-field atlases (on Linux;
                                              some cells have since been redrawn on the Mac, see below)
  build_presets.py ... build_presets9k.py   - write the .milk files (5 = Vols 5 and 6, 6 = Vol. 7, 7a/7b/7c =
                                              Vol. 8, 8 = the Causeway crosses; the shared beat engine and the reaction layer every preset
                                              gets are in build_presets.py). Run one with part of a preset's name
                                              to rebuild just that preset:  python3 build_presets6.py Teapots
                                              The evening review's builders: 9b = 12, 14 (Causeway animals);
                                              9c = 21, 23, 58 and the reworked 29, 33, 34, 35; 9d = 61, 71, 74, 75,
                                              81, 82, 115; 9e = the Errortext pages (86, 87, 95-100); 9f = 103,
                                              116-121; 9g = 20, 26, 113, 114, 122-124; 9k = 125, 126. Each preset is
                                              made by exactly one builder.
  photo_tiles.py, places.py, photo_beasts.py, cards.py
                                            - shader helpers for the photo atlases (Good Room and tech; places,
                                              stones and saints; the sixteen animals; the deck of cards). Each one's
                                              docstring lists what is in every cell
  photo tools/                              - how the photographs were found on Wikimedia Commons and cut out
                                              (search, previews, download with the licence checked, crop, mask), and
                                              retouch.swift, which painted out the maker's names. photo_tools/ has
                                              the hand masks and the colour atlas tool used for the places
  make_cards.swift                          - cuts the playing cards out of the museum scans into bc_cards.png
  make_tvwords.swift                        - the telly variants' lettering and the Kilkenny towns (bc_tvwords,
                                              bc_tvtowns)
  landgrid.swift                            - cuts the land in a satellite picture into teletext blocks (the
                                              Errortext weather map)
  make_signs.swift                          - draws textures/bc_signs.png on the Mac (200 BPM speed sign,
                                              NO MINK sign, mink outline, NO MINK plate)
  make_bogtext.swift                        - draws textures/bc_ttx.png and bc_ttx2.png (the page-a-preset pages,
                                              86-100): the Errortext pages. Pages are written
                                              as plain lines of text with colour tags; edit the wording there,
                                              run it, and the presets pick up the new pages.
  SLOGANS.txt (pack root)                   - THE MASTER LIST: the approved slogans every slogan preset uses, the
                                              Neo-Rave Ceili placards, what is not allowed, and suggestions.
                                              The file says how to apply a change.
  make_words.swift                          - sets the lettering: bc_slogans.png from SLOGANS.txt, and the Vol. 7
                                              and 8 lines (bc_words5.png to bc_words14.png: telly captions, mist puns,
                                              viewers' letters, quotes). Edit the lists of lines at the top and run it.
  rebuild_slogans.py                        - rebuilds the slogan presets after the number of slogans changes
  make_sdf.swift                            - redraws cells of the distance-field atlases on the Mac (the placards,
                                              the outlines of the traced items, and bc_sdf_cards: the four suits, a
                                              blank card and A K Q J)
  make_glyphs.swift                         - draws textures/bc_glyphs.png: digits, letters and symbols one to a
                                              cell, for numbers that change while a preset runs (lotto balls,
                                              scoreboards, counters).
  trace.swift                               - cuts a face or an object out of a photograph into a texture cell
                                              (textures/bc_heads.png, bc_trace.png, bc_trace2.png, bc_puca.png; with
                                              'print', the photo items in bc_fashion.png). To add or swap a picture, use
                                              a public-domain or CC0 image and add it to "ARTWORK SOURCES.txt".
  render.py / glctx.py - the headless preview renderer used to test them (Linux + Mesa)
  mactest/             - test tools for the Mac, using the real projectM app: shader check with
                         screenshots, flash meter (whole preset, or one scene at a time), a picture of
                         every scene of a Vol. 7 preset, and a scope of what the beat engine hears
  launcher/            - builds the "Bog Couture" app copy with the faster preset loading
Shared per-frame variables every preset gets:
  q1 kick flash   q2 beat count   q3 smoothed bass   q4 bass-driven travel   q5 random per beat
  q6 treble       q7 beat this frame   q8 bass_att   q9 capped strobe (max 2/s)
  q10 capped-strobe count   q11 preset-local clock   q12 per-load random seed
  q19 snare hit   q20 snare count   q21 hat hit   q28 hat count   q27 random per snare
  q22 energy (low in a breakdown)   q29 tops (how present the highs are)   q25 rush (roll / riser tension)
  q23 drop surge   q24 drop count   q30 capped strobes since the last drop
Vol. 7 and 8 presets also get their scene: q14 the scene now, q15 the one before, q16 the dissolve between them
(0 to 1). Setting BOG_MODE=2 (say) when running build_presets6.py or 7a/7b/7c pins a preset to one scene.
