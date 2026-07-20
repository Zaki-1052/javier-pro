<!-- kit/real-split-checklist.md — mapping every bootcamp milestone onto the real analysis/tools split (M7 take-home) -->

# The real split — your checklist

Every move below is one you already made this weekend. Same order, same gates. Two differences
from the bootcamp: your split is **two real repos** (the bootcamp practiced the surgery
folder-level; the paperwork — new repo, remotes, submodule wiring — is listed where it lands),
and your upstream is **your fork**, not pyrosim.

## 0. Cockpit (bootcamp M0)
- [ ] `CLAUDE.md` (from `kit/CLAUDE-starter.md`) into the `analysis` repo root; audit every line.
- [ ] Permission mode `acceptEdits`; model + `/effort` checked; ladder seat noted.

## 1. Archaeology first (M1 — do NOT skip to the split)
- [ ] Read-only subagent maps `analysis`: living / dead / data flow. You verify.
- [ ] Hunt for undocumented drift: values in code that contradict the paper/README prose. Record them.
- [ ] Write the PRD (`PLAN.md`): goals, non-goals, target architecture (frozen `analysis` +
      reusable `tools`), milestones, verification. Critique it cold after a break.

## 2. Pin the paper (M2)
- [ ] Identify the published numbers the paper depends on; record them in one module.
- [ ] Tolerance-based regression suite against that module; green on the untouched repo;
      proved-failing once when perturbed.
- [ ] From here on: suite green + PR review = definition of done. No exceptions.

## 3. The split itself (M3)
- [ ] Bury dead code first (git keeps it; cite the commit).
- [ ] Kill hardcoded paths/cores *locations* now, values in M4 (the cores and thresholds live here).
- [ ] Plan-mode + `/effort max` plan of the split; marinate; execute with the suite green at
      every step.
- [ ] **Real-life paperwork (new vs bootcamp):** create the `tools` repo; move toolkit code;
      `analysis` gets pinned env + a note naming the `tools` commit it reproduces with; add your
      fork as a submodule of `tools` so AI tools can read upstream source.

## 4. Parametrize (M4: the missing flag, the cores, the thresholds)
- [ ] `--analyze` flag exists and runs the new method (the missing-flag bug dies).
- [ ] `--n-cores` argument, validated (the hardcoded core count dies; stays inert until step 6).
- [ ] Threshold arguments with the paper's values as documented defaults (the buried thresholds die; the drifted
      values from step 1 get written down here).
- [ ] Fail-fast everywhere; structured, versioned outputs.
- [ ] New-method numbers now reproducible on demand → extend the regression suite to pin them.

## 5. Wire in, don't script around (M5 — Monday's conversation)
- [ ] Find your fork's established extension surface (its `run_pipeline` equivalent — read its
      docs the way you read pyrosim's).
- [ ] Your shortest-path addition goes through that surface; the side-script plumbing dies.
- [ ] `tools` becomes installable: `pyproject.toml`, `pip install -e .`, entry point.

## 6. Profile, then parallelize (M6 — Zakir's standing offer starts here)
- [ ] cProfile the real pipeline; name the bottleneck + share, with evidence, before touching
      anything.
- [ ] `ProcessPoolExecutor` across sources; pool created once; results order-stable.
- [ ] Report measured speedup AND suite green in the same PR description.
- [ ] SLURM later: the array template in `docs/slurm/` is this exact shape.

## 7. Keep the trail (M7 — the habit that outlives the weekend)
- [ ] `logs/` + template into both repos; entry per working session, edited by you.
- [ ] Handoff doc (`CONTEXT.md`) whenever a session ends mid-thought.
- [ ] Spec first for anything bigger than a ticket. The trail — spec → plan → logs → PR
      descriptions — is the lab notebook. Chat history is not documentation.
