"""The app route: public `herdr-app` and `hc` commands only, and the choice of route."""

import json
import subprocess
import sys
import time

from .base import PLACEHOLDER, WAIT_SECONDS, Fail, sh, sh_json
from .doc import doc_get
from .ids import qualify, split_id
from .tree import beside, find_space, find_tab, locate, terminal_of, walk, weight

STEP_TRIES = 3
UNKNOWN_SECONDS = 3


def app(command, **kw):
    args = {k: v for k, v in kw.items() if v is not None}
    return sh_json(["herdr-app", "do", command, json.dumps(args)])


def app_available():
    try:
        p = subprocess.run(["herdr-app", "status"], capture_output=True, text=True, timeout=10)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False
    return p.returncode == 0 and p.stdout.strip().startswith("{")


def route(a):
    if a.via == "app" and not app_available():
        raise Fail("--via app: `herdr-app status` cannot reach a Herdr app here")
    if a.via:
        return a.via
    return "app" if app_available() else "doc"


def app_panes():
    out = {}
    for sp in sh_json(["herdr-app", "ls"])["spaces"]:
        for tb in sp["tabs"]:
            for t in tb["terminals"]:
                out[t["terminal"]] = {"pane": t["pane"], "tab": tb["id"], "space": sp["id"]}
    return out


def in_step(doc, machine, tab_local):
    """Whether the app and the document show the same panes in the same order in this tab."""
    tab = next((tb for sp in doc["spaces"] for tb in sp["tabs"] if tb["id"] == tab_local), None)
    if not tab:
        return False
    recorded = [(qualify(machine, terminal_of(n)), qualify(machine, n["id"]))
                for n, *_ in walk(tab["root"]) if terminal_of(n)]
    shown = [(t, at["pane"]) for t, at in app_panes().items()
             if t and at["tab"] == qualify(machine, tab_local)]
    return recorded == shown


def confirm(machine, tab_local, look):
    """`look(doc)` once it is truthy and the app and the document agree on the tab.

    The app answers a command before the document shows it, and can take the change back after
    answering `ok` (measured; probably when another Herdr client wrote the document first). So
    neither the answer nor one early read settles anything. None means the change did not happen:
    the two kept agreeing without it. Never agreeing is a failure."""
    deadline = time.time() + WAIT_SECONDS
    agreed = 0
    while time.time() < deadline:
        doc = doc_get(machine)
        if in_step(doc, machine, tab_local):
            found = look(doc)
            if found:
                return found
            agreed += 1
            if agreed == 4:
                return None
        else:
            agreed = 0
        time.sleep(0.2)
    raise Fail(f"the app and the layout document did not agree on tab "
               f"{qualify(machine, tab_local)} within {WAIT_SECONDS}s")


def doc_with(r, machine, *idents):
    """The layout document, waiting for `idents` while the app route may still be recording them.
    Right after a new tab the document can lack it, and for a moment the app too (measured), so
    ids neither shows get a short grace."""
    start = time.time()
    while True:
        doc = doc_get(machine)
        missing = [i for i in idents if not (find_space(doc, i) or find_tab(doc, i)[1])]
        if not missing or r != "app":
            return doc
        shown = {i for t, at in app_panes().items() for i in (t, *at.values())}
        known = all(qualify(machine, i) in shown for i in missing)
        if time.time() - start >= (WAIT_SECONDS if known else UNKNOWN_SECONDS):
            return doc
        time.sleep(0.2)


def locate_settled(r, machine, ident):
    """`locate`, once the app and the document agree on the tab: until then the app can know a
    pane by another id than the document."""
    hit = locate(doc_with(r, machine, ident), ident)
    if not hit or r != "app":
        return hit
    return confirm(machine, hit["tab"]["id"], lambda doc: locate(doc, ident))


def wait_for_pane(terminal, tab=None):
    deadline = time.time() + WAIT_SECONDS
    while time.time() < deadline:
        hit = app_panes().get(terminal)
        if hit and (tab is None or hit["tab"] == tab):
            return hit
        time.sleep(0.3)
    raise Fail(f"{terminal} did not appear in tab {tab} within {WAIT_SECONDS}s")


def wait_gone(terminal):
    """Gone from the document too: its old place there could pass for the new one."""
    machine, local = split_id(terminal)
    deadline = time.time() + WAIT_SECONDS
    while time.time() < deadline:
        if terminal not in app_panes() and not locate(doc_get(machine), local):
            return
        time.sleep(0.3)
    raise Fail(f"{terminal} still has a pane after parking")


def drop_placeholder(ph_terminal):
    """Close, end and remove one placeholder this run made. Gone already counts as done."""
    hit = app_panes().get(ph_terminal)
    if hit:
        try:
            app("pane.close", pane=hit["pane"])
        except Fail:
            pass  # `hc kill` below also takes the pane away (measured)
    if sh(["hc", "get", ph_terminal, "--json"], check=False).returncode != 0:
        return
    # `pane.close` normally ends it (measured); `hc kill` makes sure, and is a no-op on a
    # finished terminal (measured). Both name this terminal only.
    sh(["hc", "kill", ph_terminal], check=False)
    sh(["hc", "rm", ph_terminal], check=False)
    if sh(["hc", "get", ph_terminal, "--json"], check=False).returncode == 0:
        raise Fail(f"placeholder {ph_terminal} could not be removed; `hc kill` and `hc rm` it")


class Placeholders:
    """The placeholders one command makes. Leaving the `with` block drops every one still
    standing, whether the command succeeded or failed, so none outlives the command."""

    def __init__(self):
        self.made = []

    def __enter__(self):
        return self

    def add(self, ph_terminal):
        self.made.append(ph_terminal)

    def split(self, machine, tab_local, anchor, direction):
        """A placeholder to the right of or below `anchor` (a pane or terminal); its terminal."""
        for _ in range(STEP_TRIES):
            hit = confirm(machine, tab_local, lambda doc: locate(doc, anchor))
            if not hit:
                break
            r = app("pane.split", direction=direction, pane=qualify(machine, hit["node"]["id"]),
                    argv=PLACEHOLDER)
            self.add(r["terminal"])
            ph_local = split_id(r["terminal"])[1]
            if confirm(machine, tab_local, lambda doc: beside(doc, ph_local, anchor, direction)):
                return r["terminal"]
            self.drop(r["terminal"])
        raise Fail(f"the app did not keep a split beside {anchor}")

    def drop(self, ph_terminal):
        drop_placeholder(ph_terminal)
        self.made.remove(ph_terminal)

    def __exit__(self, exc_type, exc, tb):
        left = []
        for ph_terminal in self.made:
            try:
                drop_placeholder(ph_terminal)
            except Fail:
                left.append(ph_terminal)
        self.made = []
        if left:
            msg = f"placeholders {', '.join(left)} could not be removed; `hc kill` and `hc rm` them"
            if exc_type is None:
                raise Fail(msg)
            print(f"hc-layout: {msg}", file=sys.stderr)
        return False


def swap_panes(machine, tab_local, first, second):
    """Swap two panes (pane or terminal ids), again when the app took the swap back."""
    def slots(doc):
        hits = [locate(doc, i) for i in (first, second)]
        return all(hits) and [(h["parent"]["id"], h["index"]) for h in hits]

    before = confirm(machine, tab_local, slots)
    if not before:
        raise Fail(f"{first} and {second} are not both in tab {tab_local}")
    for _ in range(STEP_TRIES):
        pane, target = (qualify(machine, locate(doc_get(machine), i)["node"]["id"])
                        for i in (first, second))
        app("pane.swap", pane=pane, target=target)
        if confirm(machine, tab_local, lambda doc: slots(doc) == before[::-1]):
            return
    raise Fail(f"the app did not keep the swap of {first} and {second}")


def bring_into(terminal, machine, space_local, tab_local, placeholders, ph_terminal):
    """App route: put `terminal` where the placeholder is, then drop the placeholder."""
    _, term_local = split_id(terminal)
    if app_panes().get(terminal):
        app("terminal.park", terminal=terminal)
        wait_gone(terminal)
    sh(["hc", "label", terminal, f"herdr.space={space_local}", f"herdr.tab={tab_local}"])
    wait_for_pane(terminal, qualify(machine, tab_local))
    swap_panes(machine, tab_local, term_local, split_id(ph_terminal)[1])
    placeholders.drop(ph_terminal)


def set_weights_app(machine, nodes, weights):
    """Set the weights, again when the app took them back; True once the document shows them."""
    def look(doc):
        hits = [locate(doc, node["id"]) for node in nodes]
        return all(h and weight(h["node"]) is not None and abs(weight(h["node"]) - w) < 1e-3
                   for h, w in zip(hits, weights))

    for _ in range(STEP_TRIES):
        for node, w in zip(nodes, weights):
            app("layout.resize", id=qualify(machine, node["id"]), weight=w)
        deadline = time.time() + WAIT_SECONDS / STEP_TRIES
        while time.time() < deadline:
            if look(doc_get(machine)):
                return True
            time.sleep(0.1)
    return False
