Closes #4503

## Problem

A checkpoint saved mid gradient accumulation window restores `accelerator.step` but not the accumulated parameter gradients: they live in `param.grad`, which is part of **no** state dict (`model.state_dict()` carries weights, `optimizer.state_dict()` carries optimizer state only). The resumed run continues from a missing partial sum, so its next optimizer update — and every weight after it — diverges from the uninterrupted run. On the issue's six-micro-batch example (`gradient_accumulation_steps=3`, save after 4): final weight `9.6e-05` resumed vs `1.6e-03` uninterrupted.

## Fix

- `Accelerator.save_state` captures per-model `{parameter name: gradient}` dicts alongside the model states (only parameters with a non-`None` grad).
- `save_accelerator_state` writes them as `gradients_{i}.bin` (mirroring the optimizer file pattern, including the per-rank `save_on_each_node` semantics). The file is written **only when a gradient exists**, so window-boundary checkpoints and every checkpoint written by older versions produce no file and load unchanged.
- `load_accelerator_state` restores the gradients by parameter name (with a warning for unknown names) right after the model weights.

FSDP / DeepSpeed / Megatron paths are untouched: they checkpoint through their own engines and never reach the new code.

## Verification

- The issue's exact reproduction script (CPU, single process, `gradient_accumulation_steps=3`, save after 4 of 6 micro-batches, resume with fresh objects):
  - pre-fix: `uninterrupted: 0.0016263043507933617` / `resumed: 9.566498920321465e-05`, and `model.weight.grad` is `None` right after load;
  - post-fix: both runs return **`0.0016263043507933617`** (bit-identical) and the partial gradient is restored (`grad tensor([[-0.0153]])`).
- Regression test `tests/test_state_checkpointing.py::test_can_resume_training_mid_gradient_accumulation` (parameterized over safetensors on/off): **2 failed on unpatched code (verified via `git checkout origin/main --` A/B), full file 18 passed / 2 skipped (GPU-only skips) with the fix.**
- `ruff check`: finding counts on the touched files unchanged vs `main` for `accelerator.py` (22 → 22) and reduced for `checkpointing.py` (8 → 6, the restructured save block drops two pre-existing hits); `ruff format --check` clean.

## Not run / limitations

- Verified CPU/single-process (matching the issue's environment); multi-rank DDP writes gradients from the main process only (grads are identical across DDP ranks), and FSDP/DeepSpeed/Megatron keep using their own checkpoint engines. XLA and the other exotic paths follow the same save helper but were not exercised here.
- Deliberately **not** persisted: `gradient_state.sync_gradients` (derived from the restored step) and optimizer scalars — both already round-trip.

---

Prepared with the assistance of an AI coding agent (an automated pipeline working on behalf of the account owner); the account owner submits and stands behind this PR.


## Review follow-up (4a81e1b)

All three review points addressed: per-process gradient files (each rank writes and restores its own `gradients_{i}_{rank}.pt` via a direct `torch.save`, mirroring the RNG-state pattern), stale gradients files removed on re-save, and payloads embed the model name with a name-scan fallback so a hook that removes a model can't shift gradients onto the next one.

Two reviewer regression tests added: both fail on the previous commit and pass here; the full `test_state_checkpointing.py` file is 22 passed / 2 skipped (GPU-only). ruff check/format clean on all touched files.

Not verified locally: the exact divergence numbers of the reviewer's two-process script (my symmetric-data two-rank harness keeps local gradients identical across ranks, so both schemes coincide there); the per-process files address the mechanism structurally, and CI runs the full matrix remotely.
