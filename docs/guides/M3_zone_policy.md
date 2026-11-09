# M3 Guide: Zone Policy and Taint Tracking

**What you're building:** `src/bobbot/policy/`. A small, pure, exhaustively tested function
that decides whether a proposed tool call is allowed, based on the session's zone and what
data it has already seen. This is BobBot's signature feature.

---

## How others do it

### Simon Willison: The lethal trifecta · [simonwillison.net](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/) · [Dual LLM pattern (2023)](https://simonwillison.net/2023/Apr/25/dual-llm-pattern/)

**What he argues:** an agent with private data + untrusted content + external
communication can be made to leak data. Prompt-level defences aren't reliable, so remove one
leg by design. His earlier "Dual LLM" idea: a privileged LLM that never sees untrusted text,
plus a quarantined LLM that processes it and returns only references.
**Apply to BobBot:** your zones remove the "external communication" leg from private
sessions and the "private data" leg from external ones. Cite the trifecta in your ADR and
README. It's the vocabulary security reviewers expect.

### Design Patterns for Securing LLM Agents against Prompt Injections · [arXiv 2506.08837](https://arxiv.org/abs/2506.08837)

**What they did:** catalogued six patterns with provable properties: action-selector,
plan-then-execute, LLM map-reduce, dual LLM, code-then-execute, context-minimisation, and
analysed their trade-offs on case studies (including a coding agent).
**Apply to BobBot:** your design is a form of **context/capability separation**. Read the
coding-agent case study and note which patterns you use and which you deliberately don't.
That makes a strong "limitations" section for your write-up.

### CaMeL: Defeating Prompt Injections by Design (Google DeepMind) · [arXiv 2503.18813](https://arxiv.org/abs/2503.18813)

**What they did:** the privileged LLM writes a plan as code. A custom interpreter runs it and
attaches **capabilities** (provenance and allowed readers) to every value, and policies
check capabilities before each tool call. Untrusted data can't change control flow.
**Apply to BobBot:** the idea to borrow is **labels travel with data and are checked at the
tool boundary**. You don't need their interpreter: a session-level label (what the session
has read) is a coarser but much simpler version. Say so explicitly. Knowing where your
design sits on the precision/complexity curve is the impressive part.

### FIDES: Securing AI Agents with Information-Flow Control (Microsoft) · [arXiv 2505.23643](https://arxiv.org/abs/2505.23643)

**What they did:** every value gets a **confidentiality** label (who may read it) and an
**integrity** label (trusted/untrusted). The context carries the join of all labels seen.
Two policies: consequential tool calls only from trusted context (P-T), and data only flows
to recipients allowed to read it (P-F). Untrusted results can be hidden behind variables
and handled by a quarantined LLM that returns constrained types (e.g. booleans). On
AgentDojo this cut successful injections from 163 to 24, and to ~1 with policy checks.
**Apply to BobBot:** model your session state on their labels:

- `confidentiality`: `public` → `private` (becomes `private` once any private tool result is read; it never goes back down).
- `integrity`: `trusted` → `untrusted` (becomes `untrusted` once any external content is read).

Your rules then become FIDES-style checks: *a session with `confidentiality=private` may not
call a tool whose sink is outside the private zone*. That's the taint rule, stated formally.

### Invariant Guardrails · [docs](https://explorer.invariantlabs.ai/docs/guardrails) · [blog](https://invariantlabs.ai/blog/guardrails)

**What they did:** a rule language that matches patterns over the whole agent trace, e.g.
"raise if a tool call to `send_email` follows a call to `read_file` whose output contains
X". Rules run in a gateway between the agent and the model or tools.
**Apply to BobBot:** good inspiration for writing your rules as **declarative data** (a
small table or YAML) evaluated by one function, rather than if-statements scattered through
the loop. It also suggests a trace-based audit: replay saved traces through the policy to
check it would have blocked past incidents.

### OWASP Top 10 for Agentic Applications · [genai.owasp.org](https://genai.owasp.org/2025/12/09/owasp-genai-security-project-releases-top-10-risks-and-mitigations-for-agentic-ai-security/)

**What they list:** goal hijacking, tool misuse, identity and privilege abuse, cascading
failures and more, each with mitigations.
**Apply to BobBot:** add a table to your threat model mapping each relevant risk to the
control that addresses it (zone, taint rule, approval, limits). Reviewers love seeing a
framework mapping.

---

## Suggested design

```python
@dataclass(frozen=True)
class SessionState:
    zone: Zone  # bound at start, never changes
    confidentiality: Level  # PUBLIC -> PRIVATE (monotonic)
    integrity: Level  # TRUSTED -> UNTRUSTED (monotonic)


@dataclass(frozen=True)
class Decision:
    allow: bool
    reason: str


def check(state: SessionState, call: ToolCall, tool: ToolInfo) -> Decision: ...
def after_result(state: SessionState, tool: ToolInfo) -> SessionState: ...  # updates labels
```

Two pure functions, no I/O: easy to test exhaustively. The loop calls `check` before every
call and `after_result` after it, and writes both to the trace.

## Tests to write

- **Table-driven:** every (zone, confidentiality, integrity, tool zone, tool kind) combination → expected decision.
- **Monotonicity:** labels never go back down after any sequence of results.
- **Property-based (Hypothesis):** for any random sequence of tool calls, no session ever ends with private data *and* an allowed outbound call. Install with `uv add --dev hypothesis`. A property test like this impresses reviewers.
- Config with a tool missing its zone → refuse to start.

## Pitfalls

- IDE built-in tools (file read, terminal) bypass MCP. Document that BobBot's guarantee covers its own host, and that external sessions must run without a workspace.
- Don't let the model choose its zone or request a zone change mid-session.
- Session-level labels are coarse: one private read taints everything. That's acceptable. Note it as a deliberate trade-off versus CaMeL/FIDES-style value-level tracking.
