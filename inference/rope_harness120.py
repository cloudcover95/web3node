# SPDX-License-Identifier: MIT
"""rope_harness120 — the portal harness as a ROPE: braided
strands unifying the ambiguous MCE.

"MCE" names at least six different things in this ecosystem,
and the ambiguity is load-bearing — gates, rails, contracts
and MCP surfaces all answer to it. The rope harness gives
every referent one canonical strand, and routes every
injection through the braid, so a caller names a strand,
never the ambiguous whole:

  strand mce.rails      the 8 JuniorMCE rails (filters,
                        temporals, actives, packers,
                        converters, harness, pipelines,
                        receipts) + FieldCore x StoneField
  strand mce.contract   brain/mce_contract.evaluate_mce_
                        contract — the mesh/vault gate
  strand mce.mcp        JuniorMCE MCP stdio surface
                        (FieldCore/StoneField read-only,
                        write_tools=[])
  strand mce.gate       the Chronus MCE review gate
                        (Flagstaff 6-vote AND; formerly the
                        themis-mce-gate portal id)
  strand mce.node       web3node/mce_node.py — the Web3Node
                        MCE clone with chronus_veto checks
  strand mce.osai       ports/osai/mce.py — the OSAI-side
                        evaluator (write_ledger=False on
                        every call)

Rope construction: portal_harness120's hook pipeline
(guard -> select -> inject) is the core strand; each
injection is TWISTED through the strands it touches —
classify reads mce.osai policy, select consults mce.rails,
inject executes under mce.contract rules, the receipt is
mce.gate's. A strand a call does not touch is not claimed.
Tension rule: if two strands disagree (e.g. mcp says
read-only, a caller asks to write), the braid holds at the
STRICTEST strand — write requires mce.contract AND
mce.gate, and mce.mcp never writes.

This resolves the ambiguity by construction: the registry
below is the single place "MCE" is decomposed, and the
harness refuses unstranded MCE references.
"""
from __future__ import annotations
from portal_harness120 import PortalHarness, PORTALS, classify, select_portal

STRANDS = {
    "mce.rails":    {"surface": "JuniorMCE 8 rails + FieldCore x StoneField", "write": False},
    "mce.contract": {"surface": "brain/mce_contract.evaluate_mce_contract", "write": False},
    "mce.mcp":      {"surface": "JuniorMCE MCP stdio (FieldCore/StoneField)", "write": False},
    "mce.gate":     {"surface": "Chronus MCE review gate (Flagstaff 6-vote AND)", "write": False},
    "mce.node":     {"surface": "web3node/mce_node.py (chronus_veto checks)", "write": False},
    "mce.osai":     {"surface": "ports/osai/mce.py (write_ledger=False)", "write": False},
    "portal.core":  {"surface": "portal_harness120 guard/select/inject", "write": True},
}
AMBIGUOUS = "MCE"

def resolve(name):
    """A bare 'MCE' reference is refused; a strand resolves."""
    if name == AMBIGUOUS or name == "mce":
        return {"ok": False, "error": "ambiguous: name a strand",
                "strands": sorted(STRANDS)}
    if name in STRANDS:
        return {"ok": True, "strand": name, **STRANDS[name]}
    return {"ok": False, "error": "unknown strand", "strands": sorted(STRANDS)}

class RopeHarness(PortalHarness):
    """PortalHarness twisted through the MCE strands."""
    def inject(self, task, text):
        row = super().inject(task, text)
        strands = ["portal.core", "mce.osai"]           # guard policy read
        if row.get("ok"):
            strands += ["mce.rails", "mce.contract"]    # select + contract rules
            if row.get("track") == "C":
                strands.append("mce.gate")              # fallback is a gate decision
        row["rope"] = {"strands": sorted(set(strands)),
                       "tension": "strictest strand wins",
                       "write_strands": [s for s in set(strands) if STRANDS[s]["write"]]}
        return row

def mcp_tools():
    return [
        {"name": "rope_resolve", "write": False,
         "input": {"name": "string"}, "output": {"ok": "bool", "strand": "string"}},
        {"name": "rope_inject", "write": True, "local_only": True,
         "input": {"task": "string", "text": "string"},
         "output": {"ok": "bool", "portal": "string", "rope": "object", "close": "string"}},
    ]

def rope_harness120_status(prev="7d3188c2d017928f"):
    return {"slice": "rope_harness120", "prev_pack_close": prev,
            "strands": sorted(STRANDS), "ambiguous_term": AMBIGUOUS,
            "flags": {"model_pull": False, "fetch": False, "socket": False}}
