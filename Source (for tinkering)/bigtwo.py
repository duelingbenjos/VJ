"""Big Two, as they play it at the Brown Mountain: games played out here by four simple players, then baked into the
move table that the Mixer's "bigtwo" source (mixer_parts/cardroom.py) steps through, one play a beat, on a teletext
page. make_bigtwo.swift draws the page and writes the table into bc_bigtwo.png.

THE RULES
  Four players, NORTH, EAST, SOUTH, WEST, thirteen cards each. Ranks run 3 4 5 6 7 8 9 10 J Q K A 2 (3 low, 2 high);
  suits diamonds < clubs < hearts < spades, and a single card or a pair is beaten by rank first, then by suit.
  Whoever holds the 3 of diamonds leads, and the first play must include it.
  A play is a single, a pair, a triple or a five-card hand. Five-card hands rank straight < flush < full house <
  four of a kind (with any fifth card) < straight flush; two of a kind are compared by the top card of the straight,
  the top card of the flush, the triple of the full house, the four of the four. A 2 cannot sit in a straight.
  You must beat the last play with the same number of cards, or pass. A pass keeps you out until the table clears.
  When everyone else has passed, the table clears and whoever made the last play leads anything (if they have gone
  out, the next player still in leads). Play goes round N, E, S, W.
  First out is PRESIDENT, second out SECRETARY, the last one left holding cards is SCUM, and the one in between is
  nothing (the page shows a dash).

THE PLAYERS are simple and each has a temper, drawn per game: how keen it is to lead five-card hands, how readily it
breaks a pair to beat a single, and how often it holds back a 2 or an ace while the hands are still big. Each always
plays to block a player down to one or two cards.

THE TABLE (bc_bigtwo.png rows 352-511: one game a row, 4 texels a step; the step, not the player, keeps the time):
  texel 0  R player 0-3, G kind (0 pass, 1 single, 2 pair, 3 triple, 4 straight, 5 flush, 6 full house, 7 four,
           8 straight flush), B flags (1 the table was clear before this play, 2 the player went out with it,
           4 the game ended with it), A 255
  texel 1  R G B the first three cards (card + 1, 0 none; card = rank * 4 + suit, rank 0 = the 3, suit 0 = diamonds)
  texel 2  R G the last two cards, B the next player to act (4 = nobody: the game is over)
  texel 3  R cards left: NORTH * 16 + EAST, G SOUTH * 16 + WEST, B out so far: count + 4 * first + 16 * second
           + 64 * third
  The game's last texels (508-511) hold its header: R the number of steps, G the game's number on the page,
  B the slot it fills on the beat clock in steps of 16 beats (steps + the standings, rounded up)
Row 351 holds the running start of every game in 16-beat units: texel i, R + 256 * G = start of game i; texel 255,
the total (the loop).

Run:  python3 bigtwo.py                 prints a sample game and writes bigtwo_games.bin for make_bigtwo.swift
      python3 bigtwo.py --log N         prints game N's log only
"""
import os
import random
import struct
import sys

NAMES = ["NORTH", "EAST", "SOUTH", "WEST"]
RANKS = ["3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A", "2"]
SUITS = "DCHS"
KINDS = ["PASS", "SINGLE", "PAIR", "TRIPLE", "STRAIGHT", "FLUSH", "FULL HOUSE", "FOUR OF A KIND", "STRAIGHT FLUSH"]
NGAMES = 160           # rows of the table
MAXSTEP = 127          # steps a game may take (the header takes the 128th slot)
RESULT_BEATS = 24      # the standings page stays up at least this long


def rank(c):
    return c // 4


def suit(c):
    return c % 4


def name(c):
    return RANKS[rank(c)] + SUITS[suit(c)]


# ---------------------------------------------------------------- what a set of cards is, and its strength
def classify(cards):
    """(kind, key) for a legal play, None otherwise. Plays of one kind and size compare by key."""
    cs = sorted(cards)
    n = len(cs)
    rs = [rank(c) for c in cs]
    if n == 1:
        return 1, (cs[0],)
    if n in (2, 3):
        if len(set(rs)) == 1:
            return n, (cs[-1],)
        return None
    if n != 5:
        return None
    counts = sorted(((rs.count(r), r) for r in set(rs)), reverse=True)
    flush = len(set(suit(c) for c in cs)) == 1
    straight = len(set(rs)) == 5 and rs[-1] - rs[0] == 4 and 12 not in rs
    if straight and flush:
        return 8, (cs[-1],)
    if counts[0][0] == 4:
        return 7, (counts[0][1],)
    if counts[0][0] == 3 and counts[1][0] == 2:
        return 6, (counts[0][1],)
    if flush:
        return 5, (cs[-1],)
    if straight:
        return 4, (cs[-1],)
    return None


def beats(play, top):
    """Does play beat the play on the table (both legal, top may be None)?"""
    if top is None:
        return True
    if len(play) != len(top):
        return False
    a, b = classify(play), classify(top)
    if len(play) == 5 and a[0] != b[0]:
        return a[0] > b[0]
    return a[1] > b[1]


# ---------------------------------------------------------------- every play a hand can make
def plays_of(hand):
    hs = sorted(hand)
    by_rank = {}
    for c in hs:
        by_rank.setdefault(rank(c), []).append(c)
    out = [[c] for c in hs]
    for r, cs in by_rank.items():
        for i in range(len(cs)):
            for j in range(i + 1, len(cs)):
                out.append([cs[i], cs[j]])
        if len(cs) >= 3:
            for i in range(len(cs)):
                for j in range(i + 1, len(cs)):
                    for k in range(j + 1, len(cs)):
                        out.append([cs[i], cs[j], cs[k]])
    fives = []
    # straights (and straight flushes): the lowest card of each rank kept, plus the suited ones for flushes
    for lo in range(0, 8):
        if all(r in by_rank for r in range(lo, lo + 5)):
            fives.append([by_rank[r][0] for r in range(lo, lo + 5)])
            fives.append([by_rank[r][-1] for r in range(lo, lo + 5)])
            for s in range(4):
                sf = [c for r in range(lo, lo + 5) for c in by_rank[r] if suit(c) == s]
                if len(sf) == 5:
                    fives.append(sf)
    # flushes: the five lowest of a suit, and the four lowest with its top
    for s in range(4):
        cs = [c for c in hs if suit(c) == s]
        if len(cs) >= 5:
            fives.append(cs[:5])
            fives.append(cs[:4] + [cs[-1]])
    # full houses and fours, with the lowest spare cards
    for r, cs in by_rank.items():
        if len(cs) >= 3:
            for r2, cs2 in sorted(by_rank.items()):
                if r2 != r and len(cs2) >= 2:
                    fives.append(cs[:3] + cs2[:2])
        if len(cs) == 4:
            spare = [c for c in hs if rank(c) != r]
            if spare:
                fives.append(cs + [spare[0]])
    seen = set()
    for f in fives:
        t = tuple(sorted(f))
        if t not in seen and classify(t):
            seen.add(t)
            out.append(list(t))
    return out


def strength(play):
    k = classify(play)
    return (len(play), k[0], k[1])


# ---------------------------------------------------------------- the players
class Player:
    def __init__(self, rng):
        self.fives = rng.uniform(0.2, 1.0)     # keenness to lead five-card hands
        self.breaker = rng.uniform(0.0, 0.7)   # readiness to break a pair or triple to beat a single
        self.holder = rng.uniform(0.0, 0.6)    # holds back 2s and aces early
        self.rng = rng

    def waste(self, play, hand):
        """How much a play breaks up: cards that were in a pair or triple and are played alone, and high cards."""
        ranks = [rank(c) for c in hand]
        w = 0.0
        for c in play:
            same = ranks.count(rank(c))
            used = sum(1 for d in play if rank(d) == rank(c))
            if same > used:
                w += 1.0
        return w

    def choose(self, hand, top, lead_must, others_min):
        options = [p for p in plays_of(hand) if (lead_must is None or lead_must in p) and beats(p, top)]
        if not options:
            return None
        danger = others_min <= 2
        if top is None:
            # leading: shed the lowest card in the biggest group that holds it, by temper
            low = min(hand) if lead_must is None else lead_must
            withlow = [p for p in options if low in p]
            fives = [p for p in withlow if len(p) == 5]
            if fives and self.rng.random() < self.fives:
                return min(fives, key=strength)
            fives = [p for p in options if len(p) == 5]
            if fives and len(hand) > 6 and self.rng.random() < self.fives * 0.6:
                return min(fives, key=strength)
            multi = [p for p in withlow if len(p) in (2, 3)]
            if multi and self.rng.random() < 0.75:
                return max(multi, key=len)
            if danger:
                # do not hand the last player a cheap single: lead a pair, or the highest single
                pairs = [p for p in options if len(p) >= 2]
                if pairs:
                    return min(pairs, key=strength)
                return max(options, key=strength)
            singles = [p for p in withlow if len(p) == 1]
            return singles[0] if singles else min(withlow, key=strength)
        # following: the cheapest play that beats it, unless the temper says pass
        if danger:
            return max(options, key=strength) if others_min == 1 and len(top) == 1 else min(options, key=strength)
        clean = [p for p in options if self.waste(p, hand) == 0]
        pool = clean if clean else (options if self.rng.random() < self.breaker else [])
        if not pool:
            return None
        best = min(pool, key=strength)
        high = max(rank(c) for c in best)
        if high >= 11 and len(hand) > 8 and self.rng.random() < self.holder:
            return None
        return best


# ---------------------------------------------------------------- one game
def play_game(seed):
    rng = random.Random(seed)
    deck = list(range(52))
    rng.shuffle(deck)
    hands = [sorted(deck[i * 13:(i + 1) * 13]) for i in range(4)]
    players = [Player(random.Random(seed * 7 + i)) for i in range(4)]
    turn = next(i for i in range(4) if 0 in hands[i])
    steps = []
    out = []
    top, top_owner = None, None
    passed = set()
    first = True
    clear = True
    while len(out) < 3:
        if turn in out:
            turn = (turn + 1) % 4
            continue
        still = [i for i in range(4) if i not in out]
        others_min = min(len(hands[i]) for i in still if i != turn)
        if turn in passed:
            choice = None
        else:
            choice = players[turn].choose(hands[turn], top, 0 if first else None, others_min)
        if top is None and choice is None:
            raise RuntimeError("a lead with no play")
        flags = 1 if clear else 0
        if choice is None:
            passed.add(turn)
            kind = 0
        else:
            first = False
            for c in choice:
                hands[turn].remove(c)
            top, top_owner = choice, turn
            kind = classify(choice)[0]
            if not hands[turn]:
                out.append(turn)
                flags |= 2
        clear = False
        # who acts next, and does the table clear?
        nxt = (turn + 1) % 4
        while nxt in out and len(out) < 4:
            nxt = (nxt + 1) % 4
        still = [i for i in range(4) if i not in out]
        if len(out) == 3:
            flags |= 4
            nxt = 4
        else:
            waiting = [i for i in still if i != top_owner and i not in passed]
            if not waiting:
                # everyone else passed: the last player leads, or the next one still in
                lead = top_owner
                while lead in out:
                    lead = (lead + 1) % 4
                nxt = lead
                top, top_owner, passed, clear = None, None, set(), True
            else:
                while nxt in passed or nxt in out:
                    nxt = (nxt + 1) % 4
        steps.append(dict(player=turn, kind=kind, cards=sorted(choice) if choice else [], flags=flags, next=nxt,
                          counts=[len(h) for h in hands], out=list(out)))
        turn = nxt if nxt < 4 else turn
    last = next(i for i in range(4) if i not in out)
    return dict(seed=seed, steps=steps, order=out + [last], scum_held=len(hands[last]))


def log(g, num):
    lines = ["GAME %03d  (%d plays and passes)" % (num, len(g["steps"]))]
    for i, s in enumerate(g["steps"]):
        what = "PASS" if s["kind"] == 0 else "%-14s %s" % (KINDS[s["kind"]], " ".join(name(c) for c in s["cards"]))
        note = ""
        if s["flags"] & 1:
            note += "  (leads)"
        if s["flags"] & 2:
            note += "  OUT"
        if s["next"] < 4 and s["flags"] & 4 == 0 and i + 1 < len(g["steps"]) and g["steps"][i + 1]["flags"] & 1 and s["kind"] == 0:
            note += "  -- all pass, %s leads" % NAMES[s["next"]]
        lines.append("%3d  %-5s  %-32s cards %s%s" % (i + 1, NAMES[s["player"]], what, " ".join("%2d" % n for n in s["counts"]), note))
    titles = ["PRESIDENT", "SECRETARY", "-", "SCUM"]
    lines.append("RESULT: " + ", ".join("%s %s" % (NAMES[p], titles[i]) for i, p in enumerate(g["order"]))
                 + "  (%s held %d)" % (NAMES[g["order"][3]], g["scum_held"]))
    return "\n".join(lines)


def games():
    """NGAMES games that fit the table, from a fixed list of seeds (the same table every build)."""
    out, seed = [], 1
    while len(out) < NGAMES:
        g = play_game(seed)
        seed += 1
        if len(g["steps"]) <= MAXSTEP:
            out.append(g)
    return out


def table(gs):
    """The bytes of the table region (rows 351-511 of the sheet, 512 RGBA texels a row)."""
    W = 512
    rows = []
    starts, t = [], 0
    for g in gs:
        starts.append(t)
        slot = -(-(len(g["steps"]) + RESULT_BEATS) // 16)
        g["slot"] = slot
        t += slot
    head = bytearray(W * 4)
    for i, st in enumerate(starts):
        head[i * 4:i * 4 + 4] = bytes([st & 255, st >> 8, 0, 255])
    head[255 * 4:256 * 4] = bytes([t & 255, t >> 8, 0, 255])
    rows.append(bytes(head))
    for num, g in enumerate(gs):
        r = bytearray(W * 4)
        for i, s in enumerate(g["steps"]):
            cs = [c + 1 for c in s["cards"]] + [0] * (5 - len(s["cards"]))
            o = s["out"] + [0] * (3 - len(s["out"]))
            n = s["counts"]
            outb = len(s["out"]) + 4 * o[0] + 16 * o[1] + 64 * o[2]
            px = [s["player"], s["kind"], s["flags"], 255, cs[0], cs[1], cs[2], 255, cs[3], cs[4], s["next"], 255,
                  n[0] * 16 + n[1], n[2] * 16 + n[3], outb, 255]
            r[i * 16:i * 16 + 16] = bytes(px)
        r[508 * 4:512 * 4] = bytes([len(g["steps"]), num + 1, g["slot"], 255] * 4)
        rows.append(bytes(r))
    data = bytearray(b"".join(rows))      # alpha 255 everywhere (the engine loads colours as in the file)
    for i in range(3, len(data), 4):
        data[i] = 255
    return bytes(data), t


def main():
    gs = games()
    if "--log" in sys.argv:
        n = int(sys.argv[sys.argv.index("--log") + 1])
        print(log(gs[n - 1], n))
        return
    data, total = table(gs)
    here = os.path.dirname(os.path.abspath(__file__))
    open(os.path.join(here, "bigtwo_games.bin"), "wb").write(data)
    lens = sorted(len(g["steps"]) for g in gs)
    print("%d games, %d-%d steps (median %d), loop %d beats" % (len(gs), lens[0], lens[-1], lens[len(lens) // 2], total * 16))
    wins = [0] * 4
    for g in gs:
        wins[g["order"][0]] += 1
    print("presidents by seat:", dict(zip(NAMES, wins)))
    print()
    print(log(gs[0], 1))


if __name__ == "__main__":
    main()
