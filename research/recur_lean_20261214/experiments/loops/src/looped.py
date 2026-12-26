"""Small causal recurrent networks. Designed controls, independent of FERN source."""
import math
from functools import lru_cache
import torch
from torch import nn
from torch.nn import functional as F

ARMS = ('plain', 'carry', 'anchor', 'frozen', 'dual', 'duplicate')
HEADS = 4


@lru_cache(maxsize=48)
def masks(length, window=0, correct=True):
    """ALiBi-style bias. Overlap is counted on both copies of a key."""
    pos = torch.arange(length)
    age = pos[:, None] - pos[None, :]
    slopes = torch.tensor([1., 1/4, 1/16, 1/64])[:, None, None]
    causal = age >= 0
    bias = (-age * slopes).masked_fill(~causal, -torch.inf)
    if window:
        overlap = causal & (age < window)
        if correct:
            bias = bias - math.log(2.) * overlap
        local = bias.masked_fill(~overlap, -torch.inf)
        bias = torch.cat((bias, local), -1)
    return bias[None, ...]


def rms(x):
    return (x.square().mean(dim=-1, keepdim=True) + 1e-6).sqrt()


class Block(nn.Module):
    """One pre-normalized causal attention block."""
    def __init__(self, width):
        super().__init__()
        self.n1 = nn.RMSNorm(width, eps=1e-6)
        self.q = nn.Linear(width, width, bias=False)
        self.kv = nn.Linear(width, width * 2, bias=False)
        self.out = nn.Linear(width, width, bias=False)
        self.n2 = nn.RMSNorm(width, eps=1e-6)
        self.ff = nn.Sequential(nn.Linear(width, 3 * width, bias=False),
                                nn.GELU(),
                                nn.Linear(3 * width, width, bias=False))

    @staticmethod
    def heads(x):
        b, l, d = x.shape
        return x.view(b, l, HEADS, d // HEADS).transpose(1, 2)

    def evidence(self, x):
        return tuple(self.heads(t) for t in self.kv(self.n1(x)).chunk(2, dim=-1))

    def forward(self, x, fixed=None, window=0, correct=True):
        b, l, d = x.shape
        inp = self.n1(x)
        q = self.heads(self.q(inp))
        if fixed is None or window:
            k, v = (self.heads(t) for t in self.kv(inp).chunk(2, dim=-1))
            if fixed is not None:
                k, v = torch.cat((fixed[0], k), -2), torch.cat((fixed[1], v), -2)
        else:
            k, v = fixed
        y = F.scaled_dot_product_attention(q, k, v, attn_mask=masks(l, window, correct))
        x = x + self.out(y.transpose(1, 2).reshape(b, l, d))
        return x + self.ff(self.n2(x))


class Looped(nn.Module):
    """The same weights are used for each depth. No iteration ID enters the core."""
    def __init__(self, spec, arm):
        super().__init__()
        assert arm in ARMS
        self.arm = arm
        self.window = spec.window if arm in ('dual', 'duplicate') else 0
        d = spec.width
        self.emb = nn.Embedding(spec.tokens, d)
        self.pre = Block(d)
        self.core = Block(d)
        self.head = nn.Sequential(nn.RMSNorm(d, eps=1e-6), nn.Linear(d, spec.classes, bias=False))
        self.mix = None
        if arm != 'plain':
            self.mix = nn.Linear(d, d, bias=False)
            with torch.no_grad():
                self.mix.weight.copy_(torch.eye(d) * .25)

    def steps(self, x, depth):
        initial = self.pre(self.emb(x))
        fixed = self.core.evidence(initial) if (self.arm == 'frozen' or self.window) else None
        scale = rms(initial).detach() if self.mix is not None else None
        h = initial
        for i in range(depth):
            if i and self.mix is not None:
                skip = h if self.arm == 'carry' else initial
                h = skip + scale * self.mix(h/rms(h))
            h = self.core(h, fixed, self.window, self.arm != 'duplicate')
            yield h

    def forward(self, x, depth):
        assert depth >= 1
        for h in self.steps(x, depth):
            pass
        return self.head(h)
