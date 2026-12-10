"""English pair features, a one-hidden-layer network and matched logistic regression."""

import math
import random
import re
from functools import lru_cache


NEG = set("no not nobody nothing neither never without nor none nowhere".split())
NUMBER = set("one two three four five six seven eight nine ten several many both".split())
LINK = set(("in at on into onto by near beside above below under over behind between "
            "with from to through across along around inside outside against off up down "
            "out of for next towards toward front back").split())
STOP = NEG | LINK | set(("a an the there this that these those some any and or as who which "
                          "is are was were be been being has have had do does did it its his "
                          "her their they he she him them while also very").split())


def _stem(w):
    # Conflate simple inflections, including silent e and doubled consonants.
    if w in ("men", "women", "children", "feet", "mice", "teeth"):
        w = dict(men="man", women="woman", children="child", feet="foot",
                 mice="mouse", teeth="tooth")[w]
    if len(w) > 4 and w.endswith("ies"):
        w = w[:-3] + "y"
    elif w.endswith(("ches", "shes", "sses", "xes")):
        w = w[:-2]
    elif len(w) > 3 and w.endswith("s") and not w.endswith(("ss", "us")):
        w = w[:-1]
    if len(w) > 4 and w.endswith("ing"):
        w = w[:-3]
    elif len(w) > 4 and w.endswith("ed"):
        w = w[:-2]
    if len(w) > 2 and w.endswith("e"):
        w = w[:-1]
    if len(w) > 2 and w[-1] == w[-2] and w[-1] in "bdgmnprt":
        w = w[:-1]
    return w


# Small, fallible lexical priors for ordinary English descriptions.
_GROUPS = """
person people someone somebody human individual
man guy gentleman
woman lady
child kid youngster
baby infant
dog canine doggy doggie
cat feline kitty
bike bicycle
motorcycle motorbike
car automobile
airplane plane aircraft
sofa couch
road street
sea ocean
outdoors outdoor outside
indoors indoor inside
big large huge
little small tiny
fast quick
beautiful pretty
two pair couple
group crowd bunch
photo picture photograph
garment clothing clothes
food meal
cut slice chop
prepare make
jump leap hop
run jog
walk stroll
look watch stare gaze
talk speak chat
smile grin
shout yell
hold carry grasp
grab take
throw toss
hit strike
wash clean
eat consume
ride mounted
play perform
put place
pull tug
push shove
wear dressed
rest relax
swim swum swam
drink drunk drank
sing sung sang
blow blown blew
break broken broke
build built
drive driven drove
fly flown flew
fall fallen fell
mix stir
path trail
close nearby
gray grey
hat cap
phone telephone
glasses spectacles
shirt tshirt
stone rock
field meadow
grass grassy
sand sandy
snow snowy
wood wooden
mud muddy
hair haired
sit sat
stand stood
lie lying lay
ride ridden rode
eat eaten ate
throw thrown threw
take taken took
give given gave
run ran
write written wrote
draw drawn drew
see seen saw
hold held
wear worn wore
catch caught
"""
_ALIAS = {}
for _line in _GROUPS.strip().splitlines():
    _words = [_stem(w) for w in _line.split()]
    for _w in _words:
        _ALIAS[_w] = _ALIAS.get(_words[0], _words[0])


def _norm(w):
    s = _stem(w)
    return _ALIAS.get(s, s)


_BROADER = {}
for _line in """
person man woman boy girl child baby adult player athlete musician dancer runner skier rider chef cook worker soldier
child boy girl baby
dog puppy pup
cat kitten
animal dog puppy cat kitten horse cow sheep goat pig bird duck chicken fish monkey rabbit elephant bear lion tiger
vehicle car truck van bus bike motorcycle train boat airplane
instrument guitar violin piano drum flute trumpet saxophone cello keyboard accordion
sport soccer football basketball volleyball tennis baseball hockey rugby golf
food fruit vegetable meat bread egg potato tomato onion carrot chicken fish apple banana cake pizza pasta rice
vegetable tomato onion potato carrot cucumber pepper eggplant broccoli lettuce squash
fruit apple banana orange melon
garment shirt jacket pants coat dress skirt sweater suit
water river lake pool stream pond sea
dark black
light white
furniture chair desk table sofa cabinet bed
outdoor beach field forest mountain street park yard
climb climber
ride rider
run runner
swim swimmer
dance dancer
ski skier
play player
music instrument guitar piano violin drum flute
container box jar bottle pot bowl cup pan
piece slice chunk bit
travel drive ride fly
move walk run jump ride swim dance drive fly
play strum
""".strip().splitlines():
    _parent, *_children = map(_norm, _line.split())
    for _child in _children:
        _BROADER.setdefault(_child, set()).add(_parent)


_CATEGORIES = [set(map(_norm, line.split())) for line in """
white black brown gray red orange yellow green blue purple pink beige tan
man woman boy girl
dog cat horse cow sheep goat pig bird fish monkey rabbit elephant bear lion tiger
guitar violin piano drum flute trumpet saxophone cello keyboard accordion
car truck van bus bike motorcycle train boat airplane
big little
young old
open close
empty full
sit stand lie
enter leave
put remove
""".strip().splitlines()]


@lru_cache(maxsize=16384)
def _sentence(text):
    words = re.findall(r"[a-z]+|[0-9]+", text.lower().replace("’", "'").replace("n't", " not"))
    vocab = set(words)
    content = [w for w in words if w not in STOP]
    seq = [_norm(w) for w in content]
    concepts = set(seq)
    broad = concepts.union(*(_BROADER.get(w, ()) for w in concepts))
    trigrams = {w[i:i+3] for w in content for i in range(len(w)-2)}
    return (words, vocab, set(content), seq, concepts, broad, trigrams,
            {_norm(w) for w in content if w.endswith("ing")},
            {w for w in vocab if w in NUMBER or w.isdigit()})


def _cover(source, target):
    return len(source & target) / len(target) if target else 1.0


def _lcs(a, b):
    row = [0] * (len(b) + 1)
    for u in a:
        prev = row
        row = [0]
        for i, v in enumerate(b):
            row.append(prev[i] + 1 if u == v else max(row[-1], prev[i+1]))
    return row[-1]


NAMES = """
p_length h_length length_delta p_neg h_neg neg_difference p_by h_by p_being h_being
new_number dropped_number new_link dropped_link
word_recall word_precision content_recall content_precision char_recall char_precision
concept_recall concept_precision broad_recall broad_precision
new_concepts dropped_concepts unsupported_h unsupported_p
h_subset p_subset h_supported p_supported
progressive_recall progressive_precision new_progressive dropped_progressive
same_first same_last adjacent_recall adjacent_precision ordered_recall ordered_precision
order_loss same_bag_changed_order
category_conflict new_color new_adverb dropped_adverb related_spelling
""".split()


def features(p, h):
    pw, pv, pc, ps, a, aa, pt, pg, pn = _sentence(p)
    hw, hv, hc, hs, b, bb, ht, hg, hn = _sentence(h)
    neg_p, neg_h = bool(pv & NEG), bool(hv & NEG)
    pa, ha = set(zip(ps, ps[1:])), set(zip(hs, hs[1:]))
    common = _lcs(ps, hs)
    ordered_types = _lcs(list(dict.fromkeys(ps)), list(dict.fromkeys(hs)))
    # A weak derivational/compound cue when an uncovered stem shares a root.
    related = sum(len(t) >= 4 and any(len(s) >= 4 and
                  (t in s or s in t or s[:5] == t[:5]) for s in a) for t in b-aa)
    x = [
        len(pw)/12, len(hw)/12, (len(pw)-len(hw))/5, neg_p, neg_h, neg_p != neg_h,
        "by" in pv, "by" in hv, "being" in pv, "being" in hv,
        bool(hn-pn), bool(pn-hn), bool((hv-pv) & LINK), bool((pv-hv) & LINK),
        _cover(pv, hv), _cover(hv, pv), _cover(pc, hc), _cover(hc, pc),
        _cover(pt, ht), _cover(ht, pt), _cover(a, b), _cover(b, a),
        _cover(aa, b), _cover(bb, a),
        len(b-a)/3, len(a-b)/3, len(b-aa)/3, len(a-bb)/3,
        b <= a, a <= b, b <= aa, a <= bb,
        _cover(a, hg), _cover(b, pg), bool(hg-a), bool(pg-b),
        ps[:1] == hs[:1], ps[-1:] == hs[-1:], _cover(pa, ha), _cover(ha, pa),
        common/max(1, len(hs)), common/max(1, len(ps)),
        len(a & b)-ordered_types, sorted(ps) == sorted(hs) and ps != hs,
        any((a-b) & group and (b-a) & group for group in _CATEGORIES),
        bool((b-a) & _CATEGORIES[0]),
        any(w.endswith("ly") for w in hc-pc), any(w.endswith("ly") for w in pc-hc),
        related/max(1, len(b-aa)),
    ]
    assert len(x) == len(NAMES)
    return list(map(float, x))


def _sigmoid(z):
    return 0.5 + 0.5 * math.tanh(z/2)


def _adam(params, grads, moments, step, size, rate):
    scale = rate * math.sqrt(1 - 0.999**step) / (1 - 0.9**step)
    for w, g, (m, v) in zip(params, grads, moments):
        for i, total in enumerate(g):
            d = total/size + (0.0005*w[i] if i < len(w)-1 else 0)
            m[i] = 0.9*m[i] + 0.1*d
            v[i] = 0.999*v[i] + 0.001*d*d
            w[i] -= scale*m[i]/(math.sqrt(v[i]) + 1e-8)


def _train(data, seed, width):
    rng = random.Random(seed)
    dim = len(data[0][0])-1
    bound = math.sqrt(6/(dim+width))
    layers = [[rng.uniform(-bound, bound) for _ in range(dim)] + [0.0]
              for _ in range(width)]
    out = ([rng.uniform(-0.5, 0.5) for _ in layers] if layers else [0.0]*dim) + [0.0]
    params = layers + [out]
    moments = [([0.0]*len(w), [0.0]*len(w)) for w in params]
    order = list(data)
    step = 0
    epochs = 18 if width else 40
    for epoch in range(epochs):
        rng.shuffle(order)
        rate = (0.009 if width else 0.025) * (1 - 0.9*epoch/epochs)
        for start in range(0, len(order), 64):
            batch = order[start:start+64]
            grads = [[0.0]*len(w) for w in params]
            go = grads[-1]
            for x, y in batch:
                z = [math.tanh(math.sumprod(w, x)) for w in layers] + [1.0] if width else x
                err = _sigmoid(math.sumprod(out, z)) - y
                for j, value in enumerate(z):
                    go[j] += err*value
                for j in range(width):
                    delta = err*out[j]*(1-z[j]*z[j])
                    g = grads[j]
                    for i, value in enumerate(x):
                        g[i] += delta*value
            step += 1
            _adam(params, grads, moments, step, len(batch), rate)
    return layers, out


def _input(model, x):
    return [(v-m)/s for v, m, s in zip(x, model["mean"], model["scale"], strict=True)] + [1.0]


def fit(rows, seed):
    pairs = [(features(p, h), y) for p, h, y in rows]
    if not pairs or any(y not in (0, 1) for _, y in pairs):
        raise ValueError("Expected nonempty binary training data")
    mean, scale = [], []
    for col in zip(*(x for x, _ in pairs)):
        m = math.fsum(col)/len(col)
        mean.append(m)
        scale.append(max(0.15, math.sqrt(math.fsum((v-m)**2 for v in col)/len(col))))
    model = dict(mean=mean, scale=scale)
    data = [(_input(model, x), y) for x, y in pairs]
    model["units"], model["out"] = _train(data, seed, 12)
    _, model["linear"] = _train(data, 0, 0)
    return model


def hidden(model, x):
    u = _input(model, x)
    return [math.tanh(math.sumprod(w, u)) for w in model["units"]]


def head(model):
    return model["out"][:-1], model["out"][-1]


def score(model, x):
    w, b = head(model)
    return math.sumprod(w, hidden(model, x)) + b


def baseline(model, x):
    return math.sumprod(model["linear"], _input(model, x))
