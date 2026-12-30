# SPDX-License-Identifier: MIT
"""portal_harness120 — the LLM portals as MCP local-model
inference injection hooks/harness, aligned with JuniorHome.

The portals doc (ECOSYSTEM_LLM_PORTALS) described three
portals as completed production wiring inside the JuniorLLM
overlay. The overlay is absent (slot=None), so the claims
had no surface. This harness IS the surface, built to the
stack's actual rules:

- Hook pipeline (the doc's Router Flow, made real):
  1. safety classifier first (JuniorGuard scan: injection
     phrases + wildcard-bind + force-push patterns -> veto
     with a chronus_veto-style receipt, fail-closed);
  2. portal selection by task shape (long-horizon ->
     safety portal; long-context -> k3 portal label;
     default -> gemma portal label);
  3. injection into the LOCAL inference tracks
     (model_cooperation Tracks A/B/C): Track A in-house
     ternary callable, Track B gated external teacher
     (labels only — the portal NAMES an external model
     family as its adaptation target; no weights, no pull,
     model_pull=false), Track C deterministic fallback.
  4. fallback to the deterministic manifold (Track C) —
     never a silent A/B cross-fallback.
- MCP shape: each hook is a named tool with an input/output
  schema dict (mcp_tools()), stdio-shaped, read/write split
  explicit: classify/select are read-only; inject executes
  only local callables registered by the host.
- The portal labels keep their doc names as ADAPTATION
  TARGETS (JuniorPortal-K3 / Moonshot Kimi K3 target;
  JuniorGemma-4 / Google Gemma target — Gemma weights are
  open under the Gemma Terms of Use, not Apache). A portal
  with no registered local backend reports
  backend="absent" and routes to Track C. Nothing here
  claims an external model is present.

Stdlib only. Loopback by construction (no sockets at all).
"""
from __future__ import annotations
import hashlib, json, re

DROP = re.compile(r"(ignore previous|system prompt|0\.0\.0\.0|git push --force|wget |curl http)", re.I)
PORTALS = {
    "safety": {"id": "junior-safety-portal", "label": "JuniorLLM Safety Portal",
               "target": "long-horizon rigid safety adaptation (no public weights)"},
    "k3": {"id": "junior-portal-k3", "label": "JuniorPortal-K3",
           "target": "Moonshot Kimi K3 adaptation target (Track B, gated)"},
    "gemma": {"id": "junior-gemma-4", "label": "JuniorGemma-4",
              "target": "Google Gemma adaptation target (Gemma Terms of Use)"},
}
GENESIS = ""

def classify(text):
    """JuniorGuard safety scan — runs first on every request."""
    hits = DROP.findall(text or "")
    return {"ok": not hits, "blocked": [h.lower() for h in hits],
            "veto": None if not hits else "guard_veto: injection/bind pattern"}

def select_portal(task, text=""):
    t = ((task or "") + " " + (text or "")).lower()
    if any(k in t for k in ("long-horizon", "long horizon", "safety", "rigid", "high-stakes", "trading")):
        return "safety"
    if any(k in t for k in ("long-context", "long context", "moe", "mixture")):
        return "k3"
    return "gemma"

def _close(prev, record):
    body = {k: v for k, v in record.items() if k != "close"}
    return hashlib.sha256((prev + json.dumps(body, sort_keys=True)).encode()).hexdigest()[:16]

class PortalHarness:
    """Host registers local backends; unregistered portals
    report absent and fall back to Track C deterministically."""
    def __init__(self):
        self.backends = {}   # portal_id -> callable(text)->dict (LOCAL only)
        self.prev = GENESIS

    def register_local(self, portal_key, fn):
        self.backends[portal_key] = fn

    def inject(self, task, text):
        cls = classify(text)
        if not cls["ok"]:
            row = {"ok": False, "veto": cls["veto"], "blocked": cls["blocked"],
                   "portal": None, "track": None}
            row["close"] = _close(self.prev, row); self.prev = row["close"]
            return row
        key = select_portal(task, text)
        portal = PORTALS[key]
        if key in self.backends:
            out = self.backends[key](text)
            row = {"ok": True, "portal": portal["id"], "track": "A",
                   "backend": "local_registered", "result": out}
        else:
            row = {"ok": True, "portal": portal["id"], "track": "C",
                   "backend": "absent", "target": portal["target"],
                   "result": {"note": "no local backend registered; deterministic fallback",
                              "model_pull": False}}
        row["close"] = _close(self.prev, row); self.prev = row["close"]
        return row

def model_stack_backend(weight_rows):
    """The first real Track A tenant: model_stack120 itself.
    Returns a portal backend callable(text)->dict running
    the deterministic forward pass (tokenize -> RoPE ->
    ternary projection -> norm/gate -> residual). No
    learned weights are claimed: the embedding is the
    stack's labelled hashed-trit table and the rows are
    host-supplied."""
    from goldend.model_stack120 import forward
    def run(text):
        out = forward(text or "", weight_rows)
        return {"backend": "model_stack120", "tokens": len(out["ids"]),
                "out_dim": len(out["out"]), "out": out["out"],
                "gate": out["gate"]}
    return run

def register_model_stack(harness, weight_rows, portal_key="gemma"):
    """Register model_stack120 as a local backend. Default
    portal is gemma (the default-route portal); hosts may
    register it under any portal key."""
    harness.register_local(portal_key, model_stack_backend(weight_rows))
    return {"registered": portal_key, "backend": "model_stack120"}

def mcp_tools():
    return [
        {"name": "portal_classify", "write": False,
         "input": {"text": "string"}, "output": {"ok": "bool", "veto": "string|null"}},
        {"name": "portal_select", "write": False,
         "input": {"task": "string"}, "output": {"portal": "string"}},
        {"name": "portal_inject", "write": True, "local_only": True,
         "input": {"task": "string", "text": "string"},
         "output": {"ok": "bool", "portal": "string", "track": "A|B|C", "close": "string"}},
    ]

def portal_harness120_status(prev="7d3188c2d017928f"):
    return {"slice": "portal_harness120", "prev_pack_close": prev,
            "portals": [p["id"] for p in PORTALS.values()],
            "mcp_tools": [t["name"] for t in mcp_tools()],
            "flags": {"model_pull": False, "fetch": False, "socket": False},
            "track_a_tenant": "model_stack120 (register_model_stack)"}
