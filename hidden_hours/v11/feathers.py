"""Build the moving layered plumage after the adult male's body."""
from types import SimpleNamespace

from . import groom, wing


def build(ctx):
    if ctx.bird is None:
        raise ValueError("Build the great tit before fitting its plumage")
    coat = groom.grow(ctx)
    arms, tail = wing.make(ctx)
    return SimpleNamespace(coat=coat, wings=arms, tail=tail)
