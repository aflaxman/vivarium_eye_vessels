"""The forms of a picture, by name. This is the one place that knows what a form is.

A form is a way the renderer weights the capillaries of a network. The renderer has two of its own:

    "all"   every capillary at full signal
    "loss"  after its stand-in loss (the device's rule and number)

A further form is added HERE and nowhere else: put a function into WEIGHTS that gives one number from 0
to 1 per row of the segments table (the signal that the form leaves a segment; arteries and veins 1),
and pass the name with --forms. The renderer takes such weights as they are
(octa_render.build_scene(net, device, weights={name: array})); set names, records, labels, the queue
and the checks take the name from the command line. If a later version of the renderer carries the new
form itself, list its name in BUILT_IN instead.

    def my_form(net, device) -> np.ndarray: ...
    WEIGHTS["continuity"] = my_form
    run_queue.py --forms continuity          # only the new form is rendered; the networks are built again
"""

from __future__ import annotations

from typing import Callable

import numpy as np

BUILT_IN = ("all", "loss")  # forms that every scene of the renderer has
WEIGHTS: dict[str, Callable] = {}  # name -> function(net: octa_render.Network, device: octa_render.Device) -> weight per segment


def scene_for(R, net, device_name: str, forms: tuple[str, ...]):
    """One scene that serves all the forms asked for (geometry, speckle and floor of a seed are shared).

    The renderer's build_scene makes "all" and "loss" by itself; when weights are handed over they take
    the place of "loss". So if "loss" is wanted beside a form of WEIGHTS, the weights of "loss" are
    computed with the renderer's own functions (strands, strand_hash, its loss rule and the device's
    number) and handed over with the others: the picture of "loss" is then the same, pixel for pixel
    (render_sets.py test checks it)."""
    unknown = [f for f in forms if f not in BUILT_IN and f not in WEIGHTS]
    if unknown:
        raise ValueError(f"unknown form {unknown}; the renderer has {BUILT_IN}, forms.WEIGHTS has {tuple(WEIGHTS)}")
    custom = [f for f in forms if f not in BUILT_IN]
    if not custom:
        return R.build_scene(net, device_name)
    dev = R.device(device_name)
    weights: dict[str, np.ndarray] = {}
    if "loss" in forms:  # first, so that the renderer's labels of kept and lost capillaries refer to it as usual
        weights["loss"] = loss_weights(R, net, dev)
    for name in custom:
        weights[name] = np.asarray(WEIGHTS[name](net, dev), dtype=float)
    return R.build_scene(net, dev, weights=weights)


def loss_weights(R, net, dev) -> np.ndarray:
    """The weights of the renderer's own form "loss", as build_scene computes them."""
    strand = R.strands(net.segments, len(net.nodes))
    u = R.strand_hash(net.nodes, net.segments, strand)
    if dev.loss_number <= 0:
        return np.ones(len(net.segments))
    return R.LOSS_RULES[dev.loss_rule](u, dev.loss_number)
