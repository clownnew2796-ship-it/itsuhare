"""V0.2 with experimental clockwise multiplayer draft. Strategies choose picks, plan IDs and allocation targets."""
import json
from dataclasses import dataclass, field
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'data'
RULES = json.loads((DATA / 'rules_v0.2.json').read_text())
RES = RULES['resource_order']
START = RULES['starter']['production']
HAND = RULES['hand_size']
ROUNDS = RULES['rounds']


@dataclass
class Board:
    conversion = RULES["surplus_per_wild"]
    joined: list = field(default_factory=list)
    pending: dict = field(default_factory=dict)
    discarded: list = field(default_factory=list)
    surplus: int = 0
    wild: int = 0
    wasted: int = 0

    def preview_round(self, hand, keep, choose):
        """Resolve one plan on an isolated board using read-only card definitions."""
        trial = type(self)(joined=self.joined.copy(), discarded=self.discarded.copy(),
                      pending={k:(c,n.copy()) for k,(c,n) in self.pending.items()},
                      surplus=self.surplus, wild=self.wild, wasted=self.wasted)
        trial.allocate(trial.plan(hand,keep),choose)
        produce([trial],[choose])
        return trial

    def ids(self):
        return [c['id'] for c in self.joined + self.discarded] + list(self.pending)

    def plan(self, picks, keep):
        ids = {c['id'] for c in picks}
        if len(ids) != len(picks) or ids.intersection(self.ids()) or not set(keep) <= ids:
            raise ValueError('Only new draft picks may be classified')
        for c in picks:
            if c['id'] in keep:
                self.pending[c['id']] = (c, c['cost'].copy())
        recycled = [c for c in picks if c['id'] not in keep]
        self.discarded.extend(recycled)
        return [c['recycle'] for c in recycled]

    def output(self, resource):
        return START[resource] + sum(c['production'].get(resource, 0) for c in self.joined)

    def score(self):
        return sum(c['fixed_vp'] + len(self.joined)*c['count_character'] for c in self.joined)

    def allocate(self, resources, choose):
        """Each choice is (card ID, slot resource) or None. None banks a wild."""
        for r in resources:
            if r not in RES:
                raise ValueError('Unknown resource')
            target = choose(self, r)
            if target is None:
                self.wasted += 1
                extra, self.surplus = divmod(self.surplus+1, self.conversion)
                self.wild += extra
            else:
                self._fill(target, r)
        while self.wild:
            target = choose(self, None)
            if target is None:
                break
            self._fill(target, None)
            self.wild -= 1

    def _fill(self, target, resource):
        cid, slot = target
        if cid not in self.pending or (resource is not None and resource != slot):
            raise ValueError('Invalid payment')
        card, needs = self.pending[cid]
        if not needs.get(slot):
            raise ValueError('Slot already paid or absent')
        needs[slot] -= 1
        if not any(needs.values()):
            del self.pending[cid]
            self.joined.append(card)


def draft(cards, pickers):
    seats = len(pickers)
    if not 2 <= seats <= 5 or len(cards) != HAND*seats or len({c['id'] for c in cards}) != len(cards):
        raise ValueError('Invalid deal')
    hands = [list(cards[j:j+HAND]) for j in range(0,len(cards),HAND)]
    picks = [[] for _ in hands]
    for _ in range(HAND):
        indices = [pickers[i](tuple(hands[i]), tuple(picks[i]), tuple(c for j,h in enumerate(picks) if j!=i for c in h))
                   for i in range(seats)]
        if any(type(j) is not int or not 0 <= j < len(hands[0]) for j in indices):
            raise ValueError('Invalid pick')
        for i, j in enumerate(indices):
            picks[i].append(hands[i].pop(j))
        hands = hands[-1:] + hands[:-1]
    return picks


def produce(boards, choosers, on_step=None):
    snapshots = []
    for r in RES:
        if on_step is not None:
            on_step(r)
        amounts = tuple(b.output(r) for b in boards)
        snapshots.append(amounts)
        for b, count, choose in zip(boards, amounts, choosers, strict=True):
            b.allocate([r]*count, choose)
    return snapshots


def winners(boards):
    scores = [b.score() for b in boards]
    return tuple(i for i, s in enumerate(scores) if s == max(scores))


def play(deck, bots):
    seats = len(bots)
    if (not 2 <= seats <= 5 or len(deck) not in (60,150,200)
            or len(deck) < seats*HAND*ROUNDS or len({c['id'] for c in deck}) != len(deck)):
        raise ValueError('Expected 2-5 seats and a unique supported deck')
    boards = [Board() for _ in bots]
    history = []
    for turn in range(1, ROUNDS+1):
        end = turn*seats*HAND
        picks = draft(deck[end-seats*HAND:end], [
            lambda hand, own, opp, i=i: bots[i].pick(boards[i], turn, hand, own, opp)
            for i in range(seats)])
        payments = [b.plan(hand, bot.keep(b, turn, hand))
                    for b, hand, bot in zip(boards, picks, bots)]
        for b, tokens, bot in zip(boards, payments, bots):
            b.allocate(tokens, bot.target)
        initial = [[b.output(r) for b in boards] for r in RES]
        steps = produce(boards, [bot.target for bot in bots])
        if sorted(cid for b in boards for cid in b.ids()) != sorted(c['id'] for c in deck[:end]):
            raise RuntimeError('Lost or duplicated card')
        history.append([dict(joined=len(b.joined), pending=len(b.pending), score=b.score(),
                             surplus=b.wasted, chain=sum(s[i]-a[i] for s,a in zip(steps,initial)),
                             picks=[c['id'] for c in picks[i]])
                        for i,b in enumerate(boards)])
    return boards, history, deck[end:]
