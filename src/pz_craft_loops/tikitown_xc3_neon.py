"""Stub. The generator for the withdrawn emblem neon signs is not part of the public repo (it names two
game factions). ENABLED False means it builds nothing, which is what the shipped build does too."""
ENABLED = False
SIGNS = ()
SIGN_NAME = {}


def tile_defs():
    return [], []


def sprite(sign, face):
    raise KeyError(sign)
