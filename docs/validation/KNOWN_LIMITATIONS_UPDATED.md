# KNOWN_LIMITATIONS_UPDATED.md

**Mission:** EC-VALIDATION-01 certification snapshot  
**Supersedes narrative in:** `docs/KNOWN_LIMITATIONS.md` (keep both; this is cert-era view)

## Closed / certified OK

- Execution-bound identity; forged runtime path rejected
- Artifact sandbox, size, duplicate names
- Budget meters (token/context) + proposal cap + phase-boundary time
- Lifecycle persist / dissolve / destroy
- MEK_COMPLETE binding; no force_complete
- Structured Boss Check preferred
- Mock full-pipeline certification 6/6
- Security attack set 7/7 rejected
- Stability 20/20 mocks
- Live OpenCode multi-crew Job COMPLETED

## Still limited (Alpha must accept)

1. **Provider coverage:** OpenRouter, OpenAI, Claude, Cursor, Ollama not live-certified this host (health/credentials).
2. **opencode-ollama:** health may be true; historical productive success poor — do not treat as Alpha-supported without re-canary.
3. **Text verdict fallback:** spoof residual if structured verdict omitted.
4. **Time budget:** phase-boundary only; no mid-adapter preempt.
5. **No queue / parallelism** (ADR-DEFER-01).
6. **No OS sandbox** — contract allow-lists only.
7. **No auto-replan on REVISE.**
8. **Session retention:** dirs unbounded.
9. **Token metrics:** UTF-8 byte proxy (estimate), not provider tokenizer.
10. **Live soak:** one multi-crew live Job this mission — expand before broad Alpha marketing.

## Intentionally out of scope

Architecture redesign, new providers, PC/XC/semantic/hardening changes during certification.
