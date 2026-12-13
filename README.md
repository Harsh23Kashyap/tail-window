# Tail Window

[Inspect the review desk](https://harsh23kashyap.github.io/tail-window/)

A calibration companion to [Beyond Prediction: Tail-Aware Scheduling for LLM Inference](https://proceedings.mlr.press/v306/li26n.html), by Li and colleagues, including Udit Gupta.

Does rejecting weak tail fits improve prediction? On120authored latency windows, the guarded fit improves over always fitting, barely changes the paper's two-quantile estimate, and loses overall to empirical training survival. [FINDINGS.md](FINDINGS.md) keeps every control and negative result visible. No serving-speed or released-code correction claim.

The desk shows all saved windows, training support, held-out survival, exact control comparisons and notes. Paste your own latency values for a separate local-only diagnosis. Input is not uploaded or saved; it never changes the frozen study. Export a receipt containing the result, source pin and review note.

## Run locally

Python3.10+ and Node18+; no model, GPU, package install or backend:

```sh
python3 verify_release.py
python3 -m http.server 8000 --directory website
```

Reproduce into a new directory:

```sh
python3 collect.py /tmp/tail-window-new-run
python3 check_portable.py /tmp/tail-window-new-run
```

The collector refuses to overwrite output. Original first and fresh collections are preserved and byte-identical. The independent checker imports no collector code and verifies375,360saved observations,120fits/windows, scores, unit conversions and12priority-pair illustrations. The browser math is compared with all120saved diagnostics and2,400predictions.

## Scope

Authored scalar calibration data, not production traces or a SGLang/GPU serving reproduction. The full16-page publisher paper was read; selected upstream code boundaries are in [PAPER_READ_LEDGER.md](PAPER_READ_LEDGER.md). The main equation and appendix pseudocode differ, while the pinned actual implementation uses a different documented ratio controller. [SOURCE_INTERPRETATION.md](SOURCE_INTERPRETATION.md) separates them. Standard regression and empirical survival are established methods.

No original source PDFs or author code are redistributed. Independent project by Harsh Kashyap; no affiliation or endorsement implied. Native checks and explicit remaining manual gaps: [QA.md](QA.md). Public deployment status must be established from its release evidence; a local build alone is not a hosted verification.

Linux/macOS math-library rounding can differ in the last bits of inverse-transform samples. The sealed original checker is retained; the release also validates a strictly derived portable checker with2e-15sample-regeneration tolerance. Saved first/fresh files must still match exactly. See QA.md for the preserved first CI failure.
