"""Zone policy and taint tracking (ROADMAP M3, guide: docs/guides/M3_zone_policy.md).

You write this. The rules to enforce:

    1. Every tool belongs to exactly one zone ("private" or "external"), taken from config.
    2. A session is bound to one zone when it starts and only ever sees that zone's tools.
    3. Taint: once a session has read private data it can never be given an external tool.
    4. Data may move external -> private only through an explicit, logged human transfer.

Make the policy a pure function (session state + proposed tool call -> allow/deny + reason)
so it is easy to unit-test exhaustively.
"""
