BOG COUTURE: projectM / MilkDrop preset pack (114 presets)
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
   projectM.displayDuration = 30        (seconds per preset; 114 presets = ~57 min loop)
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
Vol. 1: Bog Couture
01 Knotwork Wormhole        - two-colour tunnel of Celtic interlace that spins with the kick; mirror phrases
02 Flower of Life Pressure  - sacred-geometry linework with trails, colour walks round the wheel
03 Fairy Fort Fractal       - fractal sky over a dolmen and standing stones, lightning on kicks
04 High Cross Gabber Strobe - bone-white Celtic symbols on emerald knotwork, red ghosts thrown out on kicks
05 Triskele Heel Vortex     - a triskele that turns into a pink stiletto, kick-stamped ghosts, spiral ground
06 Runway at Newgrange      - catwalk model strutting on the beat, paparazzi sparkles
07 Heel Storm               - raining heels, handbags and cars, slogans slam in
08 Maison du Bog            - fashion-ad cards changing colour and item, glitch on treble
09 Handbag Kaleidoscope     - two-ring kaleidoscope of fashion items and triquetras on a mandala
   (05-09: since the 26 November review the heel, handbag, car, sunglasses, lipstick and perfume are cut out
    of photographs, printed in three tones; the car is a front three-quarter view)
10 Bring Your Own Logo      - your images (user1-4.png) on two-ink wallpaper, pink copies thrown out on kicks

Vol. 2: Collisions
12 Morrigan Fashion Week    - a raven in pink stilettos struts the runway, crows overhead
13 Silage Bale Monogram     - silage bales as quilted luxury handbags on a monogram canvas
14 Ladies Day at Newgrange  - solstice beam into the passage tomb, hats and champagne floating up
16 Puca Morph               - the puca's shapes, cut out of photographs: hare, stag, raven, swan, owl, ram, black
                              horse and wild goat, shapeshifting one into the next, each printed in its own ink
17 Giants Causeway Soundsystem - basalt hexagons as a neon LED wall, pumping like speaker cones
18 Murmuration Wordmarks    - starlings swarm into the approved slogans over the bog at sunset
19 Salmon of Knowledge      - the striped sun setting into the water; the approved slogans turn round it like a
                              kaleidoscope, rain down onto the water and leap out of it, reflected below
20 Gabba Gaeilge            - TÁ SÉ 200 BPM: hazard tape, giant triskele, slogans slam
21 Iron Age Hair Gel        - slow perfume-ad breakdown (yes, bog bodies really used hair gel)

Vol. 3: The Raid (shapes melt into each other)
22 The Good Room            - teapot, spud, sliced pan, immersion switch... on a doily
23 Bog Finds                - torc, lunula, bog butter, dugout canoe, ogham stone in museum gold
24 Landmarks in Weather     - Poolbeg, round tower, lighthouse, Skellig... through rain, sun and rainbow,
                              and storm with lightning; FIERCE MILD and the wind that cut the bollocks off you
25 Y2K Industrial Meltdown  - CRTs, floppies, pagers melting into cogs and hazard signs, system-message bar
26 Neo-Rave Ceili           - acid smileys, inflatables and placards (CUP OF SCALD, AMEN, LADS, ANY CRAIC?...) on
                              op-art checks
27 Everything Melts         - six tiles, each melting through home, landmark and tech shapes

Vol. 4: Neo-Rave Bog (UV haze, lasers and screen visuals)
28 Saint of the Bog         - rainbow sunburst halo and double neon hexagon; inside, Celtic symbols
                              and the animals melt into each other with neon contour rings
29 Pixel Riot               - rainbow pixel blocks fly in from a new direction every few seconds
                              and snap into slogans, Celtic symbols or Y2K tech
30 HUD Ceili                - neon square tunnel, sliding brackets, dashed rings, LED chase and
                              Celtic key boxes; the whole palette rotates on the beat
31 Mirror Beasts            - mirrored neon creatures melting into each other, reticle, lens flares
32 Slogan Stack             - slanted, scrolling stacks of the approved slogans in rotating neon colours
33 Slogan Towers            - three giant glass towers of the approved slogans rotating in 3D, rows
                              scrolling in opposite directions, spin flips on the beat
34 Turbine Mandala          - black, red and white turbine rings spinning around a red triskele
35 Liquid Mosh              - red and cyan liquid glitch collage, shapes melting through, glitch panels

Vol. 5: Cross-Pollination (the strongest ideas bred with each other)
36 Slogan Wormhole          - a tunnel whose rings alternate between slogans and knotwork, spinning against
                              each other, with a triskele in the portal; a drop reverses the flight
37 Turbine Beasts           - the black, red and bone turbine as a full tunnel of rings, animals shapeshifting
                              in the hub; a drop flips the whole print to its negative
38 Hazard Halo              - sunburst of hazard-yellow wedges with chevrons racing outward, tape band, one
                              enormous slogan slammed on it; snares throw red and cyan ghost copies
39 Slogan Meltdown          - three rows of slogans printed crisp, one row per flash, melting as liquid in
                              between; snares stamp animals and symbols that melt with them
40 Stack Canyon             - a corridor in perspective: slogan stacks for walls (readable on both sides),
                              op-art floor, knotwork ceiling, light at the end; a drop sends you backwards
41 Puca Stampede            - rings of five neon animals flying out of an op-art tunnel, shapeshifting
                              as they come; mirror and kaleidoscope phrases
42 Hex Marquee              - an LED wall of hexagon pixels with a giant slogan scrolling across it; a drop
                              lights the whole wall
43 Tile Riot                - a sheet of tiles, each melting between a Good Room object and Y2K tech; a drop
                              re-cuts the sheet into more or fewer tiles

Vol. 6: New Concepts
44 N17 Night Drive          - outrun night road with yellow dashed edge lines, cat's-eyes, poles and wires,
                              landmarks on the horizon and 200 BPM speed signs coming up at the roadside
45 Ogham Matrix             - digital rain in ogham script; a slogan three screens wide drifts through it
46 Errortext P303           - a teletext page: slogans in chunky mosaic blocks, a live three-band level
                              meter, a page number that goes up on every drop
47 Tractor Beam             - a flying saucer over the bog taking shapeshifting animals up its beam,
                              dolmens on the horizon; it darts somewhere new on a drop
48 No Mink                  - the NO MINK sign on its pole, lanes of mink running past behind it, a red X
                              landing on them with the kick; the sign spins on a drop
49 Spud Slots               - three-reel slot machine of Good Room objects; a drop pays out three spuds
50 Stained Glass Ceili      - a rose window of jewel panes in black leading round a gold Celtic medallion
51 Bodhran Chladni          - the patterns sand makes on a vibrating drum skin; each snare retunes the drum
52 Screensaver at Newgrange - the bouncing-logo screensaver with a triskele, new colour off every wall,
                              trails behind it; three more logos join in a snare roll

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
58 Children of the Night    - Stoker: the castle under a huge moon, bats crossing; his face in the moon; a vortex
                              of bats; the line in blackletter. The sky goes blood red on a drop
59 Hamilton's Bridge        - the quaternion formula glowing in the stone of Broom Bridge, a wire globe changing
                              axis on every kick, Hamilton in chalk on a slate, four globes nested
66 Stamp Album              - all eight on definitive-style stamps: the sheet, one big stamp, a strip, a first-day
                              cover. A postmark lands with the kick; a drop cancels the lot

Celtic mist
60 Rave Away                - a moonlit lake and layered mist with calligraphy drifting through; a choir of moons;
                              under the surface; the northern lights. The mist parts into dawn on a drop
61 The Hooded Raver         - a foggy wood with shafts of light and hooded figures with glowsticks; a ring of
                              them in a clearing; one close up; the title in uncial. Ultraviolet on a drop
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
81 The Bog Den              - after-school telly, THE TURF DEN: a zigzag set and two turf-sod puppets, Sod and Clod. Sod talks on
                              the kick, Clod on the snare. Titles, COMPETITION TIME, and GUNGE! on the drop
82 Bogbag                   - the letters programme, POSTBAG: envelopes flying out of the postbag, a letter of complaint
                              open on the desk, the sorting wall, rubber stamps. RETURN TO SENDER on the snare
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
71 Mixtape                  - taped off the telly (do not tape over), each label one of Muppet Christmas Carol,
                              Captain Pugwash, Zig and Zag or Rave Mashup: the cassette, its reels, a rack of six,
                              the tape pulled out in loops. Fast-forward on a drop

Parish, party and place
72 Rain on the Window       - the town's lights behind wet glass; a message written in the mist with a finger;
                              the street inside one huge drop; a windscreen with the wiper keeping time
73 Fireworks over the Bog   - a shell on every kick, doubled in the bog pools; under one gold willow; KEEP 'ER LIT
                              as a set piece; the finale
74 Showband Tinsel          - the glitter curtain, two spots, footlights and the bass drum; a sunburst; a wall of
                              sequins; rainbow bands. The curtain flies open on a drop
75 Ceili Formations         - sixteen dancers from the rafters: lines advancing and retiring, a ring, fours passing
                              through, couples swinging. Everyone claps on the snare and leaps on a drop
76 Parish Hall Disco        - a real mirror ball throwing dots round the hall, bunting, the tea urn, and the box of
                              four lamps: red on the kick, yellow on the snare, green and blue on the hats
77 Forty Shades             - the patchwork of fields from the air, with sheep and cloud shadows; the same fields
                              in colours they never were; as a map; from much higher up
78 Greetings from the Bog   - the big-letter postcard (GREETINGS FROM KILKENNY), a different moving scene in every letter; inside the
                              letters; inside out; and the back of the card, written and stamped
79 Book of Kells Rave       - a page of the gospel book: vellum, knotwork border, a symbol in rings of colour,
                              the margin animals loose, a page of script, deep in the interlace. A drop turns the
                              page to night: dark vellum and glowing inks


Vol. 8: Thirty More (thirty more from the bench in "CONCEPTS.txt", same build as Vol. 7: four scenes each,
a new scene every dozen flashes or so and on every drop, and a surprise on the drop)

Screens and telly
85 Lotto Drum               - balls tumbling in the drum, one out per kick; the line of drawn balls; one ball
                              close up; IT COULD BE YOU and TAKE THE GAMBLE
86 Bingo Night              - the card and the dabber; the number called (EYES DOWN); the board of called
                              numbers; a wall of cards. FULL HOUSE! on the drop
87 The Sunday Pitch         - a GAA pitch from above with the players running plays; the scoreboard; the ball
                              going over the bar; UP THE PARISH on the terrace flags
88 Weather Chart            - isobars and fronts swirling in; the satellite swirl; the rainfall radar (RAIN.
                              THEN MORE RAIN.); the five-day forecast, which is rain (RAIN WITH A CHANCE OF TEA)
89 Breaking Beat            - news titles: the wire globe, the strap and ticker (LIVE FROM THE BROWN MOUNTAIN,
                              MORE TO FOLLOW AT 174), the countdown clock, a wall of BREAKING BEAT
90 Owl Cam                  - barn cam in night vision, real barn owls (from photographs): perched, close up,
                              in flight in thermal, and the four-camera split
91 Dial-Up                  - the modem handshake as a waterfall; CONNECTING AT 200 BPM; a page loading under
                              UNDER CONSTRUCTION; YOU'VE GOT POST
92 Bogamp                   - the skinned MP3 player, SPINAMP, playing DJ Yer Man - Immersion On (Callan Mix): the player, its
                              bars full screen, the equaliser, the playlist
93 Wake.exe                 - Wake.exe is not responding (and leaving copies of itself everywhere); the blue
                              screen; It is now safe to stick the heating on; the EIREOS start-up screen
94 Calculator Words         - the calculator typing a digit per kick, then turned upside down: 0.7734 reads hELLO.
                              The display close up, a wall of calculators, the keys

Home, toys and machines
95 Lava Lamp                - bog butter, slowly: one lamp, three in a row, inside the lamp, GROOVY. The calm one
96 Plasma Ball              - tendrils to the glass, a fingertip that moves on the kick, close up, from inside:
                              DO NOT TOUCH THE GLASS
97 Magic Eye                - real random-dot stereograms hiding the teapot, the mink, a triskele and KILKENNY
                              (cross your eyes on the two dots). The drop shows the hidden shape plainly
98 Pocket Sheep             - the egg-shaped pixel pet, but a sheep (from a photograph): the egg, the screen,
                              FEED ME SPUDS, the status screen. Sheep disco on the drop
99 Dot-Matrix Banner        - HAPPY BIRTHDAY MAMMY printing on tractor-feed paper; the print head; the mink in
                              dots; the banner up with balloons. PAPER JAM on the drop
100 Slide Night             - holiday slides from real photographs (TRAMORE '91, Bundoran, raining): on the
                              screen, the projector beam, one slide in its mount, the light box. One is in upside down
101 Bog Paint               - the 90s paint program: the window, the canvas, zoomed in, three windows. The fill
                              bucket on the kick; Save changes to the afters? on the drop
102 Aran Hypercolour        - a knitted jumper in heat-sensitive dye, warm patches where the music touches it:
                              the front, the cable, the Fair Isle sheep, the label
103 Biscuit Tin             - the lid, the first layer, THE SECOND LAYER, one biscuit close up. On the drop:
                              IT'S A SEWING KIT
104 The Copybook            - I must not rave in class and I must not drink tea in class, writing themselves; doodles in the margin; sums that all come
                              to 200; the times tables on the back. A gold star on the drop

Parish, place and nature
105 Lighthouse              - a real striped lighthouse at night, beams through the rain; inside the lamp room;
                              from a boat in the swell; the radar, MALIN HEAD: GALE 8
106 Wild Atlantic           - rollers with a rainbow in the spray; inside the tube; foam lace on the sand; sunset,
                              with the brown WILD ATLANTIC RAVE sign
107 Jellyfish               - Galway Bay: real jellyfish, one, a bloom of nine, six from below against the
                              surface, the long-tentacled one. Neon on the drop
108 Constellations          - THE TEAPOT, THE MINK, THE HARP joined up in the stars; the turning sky; the star
                              atlas; a sky full of them
110 Neon Chipper            - CHIPPER and OPEN LATE (one letter failing) in the rain, a gull waiting; the tubes
                              close up; the menu priced in BPM; the sign in a puddle
111 Fingerpost              - the crossroads sign with too many arms (BALLYGOBACKWARDS 7, THE RAVE 200, AN LÁR);
                              one arm; a wood of signposts; the map. The arms spin free on the drop
112 The Merries             - the big wheel and its bulbs, the waltzer from above, the gallopers, ADMIT ONE
113 Ninety-Nine             - the swirl being piped, a wall of real cones, the van (MIND THAT CHILD), and a gull
                              face to face with a cone
114 Rainbow Road            - a double rainbow, one band per band of the music; a tunnel of rainbow rings; the
                              bands as strings; END OF THE RAINBOW and the pot of gold


The Causeway crosses (26 November 2026)
Giants Causeway Soundsystem bred with the others: the column tops as a neon LED wall with speakers pumping,
rings of light running out with the bass. Where there are words or pictures, each big basalt column is a panel
of small LED hexagons. They take the numbers left by the presets that were cut. Four scenes each, like Vol. 7.
11 Causeway Slogans         - the approved slogans as a marquee on the wall; flying low over the columns at
                              sunset (near columns on the kick, middle on the snare, far on the hats); the
                              causeway rolled into a tunnel with a speaker at the end; a turning kaleidoscope
15 Causeway Errortext       - the teletext on the wall: the ERRORTEXT logo, the headlines panning past, the
                              weather map of Ireland with rain rings and lightning, the subtitles for the tune
109 Causeway Puca           - the puca's animals on the wall, turning into the next column by column; three of
                              them running across; one at the end of the tunnel; a kaleidoscope of them


Not in this set
The folder "Not in this set" at the pack root holds presets taken out in the 26 November review: 11 Crann
Bethadh Breakdown and 15 Hiace Haute Couture (cut), and 109 Counting Sheep (kept for another night). To use
one, copy it into Bog Couture/presets.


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
Slogan Towers and Turbine Mandala keep their trails short or off so text and edges stay crisp.
To tune a preset, change its amp=dict(...) line in build_presets4.py (decay = trail length,
zoom = tunnel speed, spin, hue = rainbow drift in the trails, punch, modes).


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
groove), every one of the 114 presets came in at 2 or fewer full-screen flashes in its busiest second,
counting any rise and fall of at least 10% of full white in the whole-screen brightness. The Vol. 7 and
Vol. 8 presets start in a random scene, so each of their 241 scenes was also measured on its own: all at 2
or fewer. (That second pass found scenes over the limit in five presets, which were then changed: Fairy
Lights, Stamp Album, Parish Hall Disco, Closedown and Bog Paint.)
After the 26 November review every new or changed preset was measured again: the three Causeway presets
scene by scene, Salmon of Knowledge, Puca Morph, Lotto Drum (scene by scene), Handbag Kaleidoscope and the
presets using the new photo sprites and lettering. All at 2 or fewer.
That is one section of one track (presets 01-84 measured on 25 November 2026, 85-114 on 26 November). To
repeat it on any track: "Source (for tinkering)/mactest/flash.sh" for whole presets and "modeflash.sh" for
single scenes.
There's still plenty of flashing, so put up a strobe notice if people you don't know are coming.


FOR TINKERING
-------------
"Source (for tinkering)" has the Python that generated everything:
  textures.py ... textures4.py              - drew the Vol. 1-4 textures and distance-field atlases (on Linux;
                                              some cells have since been redrawn on the Mac, see below)
  build_presets.py ... build_presets8.py    - write the .milk files (5 = Vols 5 and 6, 6 = Vol. 7, 7a/7b/7c =
                                              Vol. 8, 8 = the Causeway crosses; the shared beat engine and the reaction layer every preset
                                              gets are in build_presets.py). Run one with part of a preset's name
                                              to rebuild just that preset:  python3 build_presets6.py Teapots
  make_signs.swift                          - draws textures/bc_signs.png on the Mac (200 BPM speed sign,
                                              NO MINK sign, mink outline, NO MINK plate)
  make_bogtext.swift                        - draws textures/bc_ttx.png: the Errortext pages. Pages are written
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
                                              and the outlines of the traced fashion items)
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
