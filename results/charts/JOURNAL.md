# GB10 Blackwell Autoresearch: Agent Journal

**Experiments:** 44 | **Kept:** 0 | **Discarded:** 0 | **Crashed:** 0

---
### Experiment ?: Baseline run. DEPTH=4, ASPECT_RATIO=96, HEAD_DIM=128, model_dim=512, n_head=4. MFU extremely low at 4.68% — model is far too small for GB10 GPU. Only 2.6 GB VRAM used. Primary issue: matrix ops too small for efficient Blackwell execution. Next: scale up model size (DEPTH=8) and batch size.
**Decision:** [?] ?

**Hypothesis:** Model is far too small for the GB10. Need to scale up to improve MFU and eventually val_bpb.

---
### Experiment ?: Increased DEPTH=8 and DEVICE_BATCH_SIZE=32. Model 4.8x larger but only 4.4x slower per step. Token throughput collapsed from 35.9M to 8.2M. val_bpb WORSE: 1.485 vs 1.305 baseline. The GB10 is in a regime where more tokens > bigger model for 5-min budget.
**Decision:** [?] ?

---
### Experiment ?: Reduced WARMDOWN_RATIO from 0.5 to 0.25. Same model as baseline. val_bpb WORSE: 1.314 vs 1.305. The long cooldown is important for generalization — the final 50% of training at decaying LR is doing useful work.
**Decision:** [?] ?

---
### Experiment ?: Increased MATRIX_LR from 0.04 to 0.05. val_bpb slightly worse: 1.308730 vs 1.305564 baseline. Marginal degradation — the default Muon LR of 0.04 appears well-tuned.
**Decision:** [?] ?

---
### Experiment ?: TOTAL_BATCH_SIZE=2**15 (32768): halved batch size doubles optimizer steps. val_bpb improved massively from 1.305564 to 1.233130 - a huge win!
**Decision:** [?] ?

---
### Experiment ?: TOTAL_BATCH_SIZE=2**14 (16384) with DEVICE_BATCH_SIZE=8: 4x more optimizer steps vs baseline. val_bpb=1.239508, slightly worse than exp_004 (1.233130).
**Decision:** [?] ?

---
### Experiment ?: EMBEDDING_LR=0.3 on top of exp_004 (32K batch). val_bpb=1.234525 slightly worse than 1.233130.
**Decision:** [?] ?

---
### Experiment ?: WARMUP_RATIO=0.05 on 32K batch baseline. val_bpb=1.233256 vs 1.233130 - essentially identical, no benefit.
**Decision:** [?] ?

---
### Experiment ?: FINAL_LR_FRAC=0.1: keep 10% of LR at end of warmdown. val_bpb=1.231562 slightly better than 1.233130.
**Decision:** [?] ?

---
### Experiment ?: ADAM_BETAS=(0.9,0.95): higher beta1 for more stable momentum. val_bpb=1.234426 worse than exp_008 1.231562.
**Decision:** [?] ?

---
### Experiment ?: WEIGHT_DECAY=0.1 on top of exp_008 settings (32K batch, FINAL_LR_FRAC=0.1). val_bpb=1.230003 new best!
**Decision:** [?] ?

---
### Experiment ?: WEIGHT_DECAY=0.05 on top of exp_010 stack. val_bpb=1.229808 very slightly better than 1.230003.
**Decision:** [?] ?

---
### Experiment ?: WEIGHT_DECAY=0.0: no weight decay. val_bpb=1.230894 worse than 0.05 (1.229808). Sweet spot is 0.05.
**Decision:** [?] ?

---
### Experiment ?: WINDOW_PATTERN=L: all global attention instead of mixed SSSL. val_bpb=1.227754 vs prev best 1.229808. Improvement of 0.002054.
**Decision:** [?] ?

---
### Experiment ?: DEPTH=5 (model_dim=512, n_head=4, 36.7M params). val_bpb=1.248339 vs baseline 1.227754. Much worse - only 635 steps vs 1069.
**Decision:** [?] ?

---
### Experiment ?: MQA: n_kv_head=1. Reduces VE from 6.3M to 2.1M params, 1130 steps vs 1069. val_bpb=1.237249 worse than 1.227754.
**Decision:** [?] ?

---
### Experiment ?: Removed value embeddings entirely. Expected 47% more steps but only got 2.2% (1093 vs 1069). VE lookup is fast but contributes real signal. val_bpb=1.243438 vs 1.227754.
**Decision:** [?] ?

---
### Experiment ?: WARMDOWN_RATIO=0.7 (70% of training in cooldown). val_bpb=1.229443 vs 1.227754. Slightly worse.
**Decision:** [?] ?

---
### Experiment ?: Cosine LR decay instead of linear warmdown. val_bpb=1.228745 vs 1.227754. Almost no difference.
**Decision:** [?] ?

---
### Experiment ?: GeLU activation instead of squared ReLU. val_bpb=1.241376 vs 1.227754. Much worse (-0.013).
**Decision:** [?] ?

---
### Experiment ?: softcap=30 instead of 15. val_bpb=1.234503 vs 1.227754. Worse.
**Decision:** [?] ?

---
### Experiment ?: Constant weight decay WEIGHT_DECAY=0.05 throughout training instead of decaying to 0. val_bpb=1.228057 vs 1.227754.
**Decision:** [?] ?

---
### Experiment ?: HEAD_DIM=96 (n_head=4 vs 3, same model_dim=384, same params). val_bpb=1.231381 vs 1.227754.
**Decision:** [?] ?

---
### Experiment ?: Gated MLP: relu²(gate)*value with same param count. val_bpb=1.245906 vs 1.227754. Much worse + 3 matmuls = fewer steps.
**Decision:** [?] ?

---
### Experiment ?: EMBEDDING_LR=0.9 (up from 0.6). val_bpb=1.225181 vs 1.227754. NEW BEST! Improvement of 0.002573.
**Decision:** [?] ?

---
### Experiment ?: EMBEDDING_LR=1.2. val_bpb=1.227544 vs new best 1.225181 (EMBEDDING_LR=0.9). Too high.
**Decision:** [?] ?

---
### Experiment ?: MATRIX_LR=0.05 with EMBEDDING_LR=0.9. val_bpb=1.229058 vs 1.225181. Worse.
**Decision:** [?] ?

---
### Experiment ?: UNEMBEDDING_LR=0.008 (2x). val_bpb=1.227903 vs 1.225181. Worse.
**Decision:** [?] ?

---
### Experiment ?: FINAL_LR_FRAC=0.05 with EMBEDDING_LR=0.9. val_bpb=1.227451 vs 1.225181. Worse.
**Decision:** [?] ?

---
### Experiment ?: EMBEDDING_LR=1.0. val_bpb=1.229785 vs 1.225181. Worse. LR sweep: 0.3<0.6<0.9(best)>1.0>1.2.
**Decision:** [?] ?

---
### Experiment ?: Removed QK normalization (q,k = norm(q),norm(k)). val_bpb=1.250930 vs 1.225181. Catastrophic.
**Decision:** [?] ?

---
### Experiment ?: ADAM_BETAS=(0.85, 0.95). val_bpb=1.229335 vs 1.225181. Worse.
**Decision:** [?] ?

---
### Experiment ?: RoPE base=100000 (vs 10000). val_bpb=1.227732 vs 1.225181. Worse.
**Decision:** [?] ?

---
### Experiment ?: ASPECT_RATIO=64: model_dim=256, n_head=2, 11.5M params, 1533 steps, 50.2M tokens. val_bpb=1.235403 vs 1.225181.
**Decision:** [?] ?

---
### Experiment ?: x0_lambdas init=0.2 (vs 0.1). val_bpb=1.226653 vs 1.225181. Marginally worse.
**Decision:** [?] ?

---
### Experiment ?: Muon beta2=0.99 (NorMuon second moment). val_bpb=1.227180 vs 1.225181. Slightly worse.
**Decision:** [?] ?

---
### Experiment ?: Constant Muon momentum=0.95 (skip warmup from 0.85 over 300 steps). val_bpb=1.232558 vs 1.225181. Much worse.
**Decision:** [?] ?

---
### Experiment ?: ADAM_BETAS beta1=0.9 (vs 0.8). val_bpb=1.231032 vs 1.225181. Worse.
**Decision:** [?] ?

---
### Experiment ?: HEAD_DIM=64 (6 heads) vs HEAD_DIM=128 (3 heads). Same model_dim=384, same 19.7M params. val_bpb=1.236376 vs 1.225181. Much worse.
**Decision:** [?] ?

---
### Experiment ?: SCALAR_LR=0.3 (vs 0.5). val_bpb=1.226272 vs 1.225181. Within noise, marginally worse.
**Decision:** [?] ?

---
### Experiment ?: WARMDOWN_RATIO=0.35 (vs 0.5). val_bpb=1.228420 vs 1.225181. Worse.
**Decision:** [?] ?

---
### Experiment ?: ADAM_BETAS beta2=0.99 (vs 0.95). val_bpb=1.227012 vs 1.225181. Marginally worse.
**Decision:** [?] ?

---
### Experiment ?: FINAL_LR_FRAC=0.15 (vs 0.1). val_bpb=1.225887 vs 1.225181. Within noise.
**Decision:** [?] ?

---
### Experiment ?: softcap=30 (vs 15). val_bpb=1.231938 vs 1.225181. Worse.
**Decision:** [?] ?

