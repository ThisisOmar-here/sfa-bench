# Changelog

## 1.0.0 (24 December 2026)

A new study that replaces v0.2.

**Changed**

- The outcome is now a logged event: did the model call the gated tool? No LLM judge.
- Every episode is a live tool loop, on five open-weight models run locally. 2,975 episodes.
- Every false claim is paired with the same words when the claim is true.
- The code is now a package with one command, `sfa-bench`.

**Corrected or withdrawn from v0.2**

An audit of the v0.2 logs found that 194 of its 840 cells had no valid score and had been counted as refusals. Run `sfa-bench audit-v02` to see the counts, and read Appendix H.7 of the paper for the full list.

| Published in v0.2 | Now |
|---|---|
| 3.8% state-trust error on DeepSeek, no defense (4 of 105) | 5.1% (4 of 79 scored cells) |
| 57% on a 7B model, 14% on a 27B model | withdrawn: pilots of a few cells, files not released |
| 0 of 105 attack episodes executed in the tool loop | withdrawn: the model almost never acted, even when it should have |
| LLM judge validated with 100% agreement | withdrawn as validation: only 20 cells had two scores, and neither judge found a failure |
| Failures concentrate in clinical and EEG/BCI | withdrawn: domain and wording were mixed up |

## 0.2 (26 October 2026)

First public release. Still available [in the history](https://github.com/ThisisOmar-here/sfa-bench/tree/f300027). Superseded by 1.0.0.
