# PORTAL_ROPE120 — portals as MCP injection hooks, MCE as a rope
portal_harness120.py: the three LLM portals (Safety Portal,
JuniorPortal-K3, JuniorGemma-4) as MCP-shaped local
inference injection hooks — JuniorGuard classify first
(fail-closed), portal select by task shape, inject into
registered LOCAL backends (Track A), gated external labels
(Track B, names only, model_pull=false), deterministic
Track C fallback when no backend is registered (backend
reported "absent", never faked). Portal names are
ADAPTATION TARGETS: Kimi K3 (Moonshot) and Gemma (Google;
weights open under the Gemma Terms of Use, not Apache).
rope_harness120.py: "MCE" decomposed into 7 strands
(mce.rails / mce.contract / mce.mcp / mce.gate / mce.node /
mce.osai / portal.core). Bare "MCE" references are refused;
injections carry the strands they touched; tension rule =
strictest strand wins (mce.mcp never writes). Goldend
canonical: portal_harness120 + rope_harness120,
ecosystem 121, suite 521/521.
