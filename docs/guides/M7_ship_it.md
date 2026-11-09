# M7 Guide: Ship It (Write-Up, Release, Resume)

**What you're building:** the parts people actually read. A README that sells the project in
30 seconds, a write-up that shows your thinking, a tagged release, and resume bullets backed
by real numbers.

---

## How others do it

### Anthropic engineering blog · [anthropic.com/engineering](https://www.anthropic.com/engineering)

**What they do:** posts structured as problem → approach → what worked and what didn't →
concrete guidance, with diagrams and numbers, and honest about limits.
**Apply to BobBot:** use this structure for your write-up: (1) the problem (lethal trifecta
in coding agents); (2) design (zones, policy); (3) evaluation (attack suite and results);
(4) what surprised you; (5) limitations and future work.

### Simon Willison's blog · [simonwillison.net](https://simonwillison.net/)

**What he does:** short, frequent, specific posts with working examples and links to prior
work.
**Apply to BobBot:** besides the main write-up, consider 2–3 short posts during the build
(e.g. "Docker internal networks for MCP isolation", "What happened when I attacked my own
agent"). They show momentum and give you links for the resume.

### Make a README · [makeareadme.com](https://www.makeareadme.com/)

**What they recommend:** name, description, visuals, installation, usage, support,
contributing, license, in that order.
**Apply to BobBot:** above the fold: one-sentence pitch, demo GIF, headline result ("attack
success X% → Y% across N cases"), then quick start. Details go in `docs/`.

### Threat Modeling Manifesto · [threatmodelingmanifesto.org](https://www.threatmodelingmanifesto.org/) · [STRIDE (Microsoft)](https://learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-threats)

**What they say:** four questions. What are we working on? What can go wrong? What are we
going to do about it? Did we do a good job?
**Apply to BobBot:** your `docs/threat-model.md` template already uses these. Make sure
section 4 links to the M4 results, which closes the loop most projects skip.

### Semantic Versioning and release notes · [semver.org](https://semver.org/) · [Keep a Changelog](https://keepachangelog.com/)

**Apply to BobBot:** tag `v1.0.0`, add a `CHANGELOG.md`, and write GitHub release notes
listing features, results and known limitations.

---

## Resume bullets: formula

**Action verb + what you built + how + measurable result.** Use your real numbers only.

- Built **BobBot**, a self-hosted AI coding assistant (Python, MCP, Ollama, Docker) that keeps source code inside the network through zone-isolated tool servers and egress-controlled networking.
- Designed an information-flow policy (session zone binding + taint tracking) that reduced prompt-injection attack success from **[X]%** to **[Y]%** across **[N]** adversarial cases while keeping **[Z]%** task utility.
- Benchmarked **[N]** open-weight models on **[N]** coding tasks: **[best model]** passed **[P]%** at **[T]** tokens/s and **$[C]** per task, versus **$[H]** on a hosted API.
- Hardened the supply chain: SHA-pinned CI actions, secret/SAST/dependency/workflow scanning, image scanning, and ADR-documented design decisions.

## Interview prep

- **2-minute version:** problem → key idea (zones + taint) → headline number → one surprise.
- **20-minute version:** walk the architecture diagram, the policy code and one attack trace end to end.
- **Expect:** "Why not just use a guard model?", "What can't it stop?", "How would it scale to 100 users?", "What would you do differently?" Your ADRs, threat model and reading pack file 06 answer these.
- **Pick 3 devlog stories:** a hard bug, a design reversal, a security finding.
