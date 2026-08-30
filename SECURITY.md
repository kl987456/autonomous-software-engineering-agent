# Security model

ForgeGuard is **analysis-only by default**. It does not invoke a shell, run tests, clone repositories, apply diffs, push branches, or create pull requests. Human approval only changes workflow state.

Local analysis is confined to a configured mount root. Resolved paths must remain beneath that root; traversal and symlink escapes are rejected. Inventory uses an extension allow-list and file ceiling. The API container runs non-root with a read-only filesystem, dropped capabilities, and `no-new-privileges`.

Any future executor must be a separate disposable worker with no host socket, credentials, or network by default; CPU, memory, time, and PID limits; read-only source; and throwaway output. Treat issues, source, tool output, model output, and diffs as untrusted. Never pass model output to a shell. Require typed command allow-lists and a second human gate for writes or external effects.

The bootstrap user is local-demo-only. Production requires OIDC, tenant authorization, encrypted persistence, append-only audit events, secret rotation, rate limits, dependency scanning, and diff scanning.

