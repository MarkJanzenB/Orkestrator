# MVP_TAG.md

**Intended tag:** `v0.1.0-MVP`  
**Mission:** RELEASE-MVP-01  
**Meaning:** Repository state that closes the AgentOS **MVP milestone**

---

## Freeze declaration

This document records the **release baseline** for MVP. It is the checklist of what the `v0.1.0-MVP` tag denotes.

### Included in the freeze

| Layer | State |
|-------|--------|
| Architecture / Constitution / Philosophy | Frozen principles |
| Role Contracts + ACP types | Frozen without ADR |
| Semantic validation | In freeze |
| Runtime hardening | In freeze |
| Release docs | `docs/releases/*`, `CHANGELOG.md` |

### Explicitly not claimed by this tag

- Universal live provider readiness
- Enterprise features
- Post-MVP roadmap items

### Certification stamp

- **Alpha readiness:** READY FOR ALPHA WITH LIMITATIONS  
- **pytest baseline:** 48 passed (certification era)  
- **Supported live pair (limitation):** OpenCode + OpenCode-alt

### Tagging procedure

Git is initialized (ALPHA-001). Annotated tag **`v0.1.0-MVP`** records the MVP freeze baseline (runtime unchanged by repo-foundation docs).

```text
git tag -a v0.1.0-MVP -m "AgentOS MVP freeze — certified READY FOR ALPHA WITH LIMITATIONS"
```

(Already applied on the foundation baseline commit; do not retag/move without CTO.)

Do **not** begin the next Alpha product mission (ALPHA-002) before CTO approval of ALPHA-001 closeout.

### Integrity note

No new runtime functionality was added in RELEASE-MVP-01 or ALPHA-001. Tag + this file document intent and history anchors.
