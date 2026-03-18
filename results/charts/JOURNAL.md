# GB10 Blackwell Autoresearch: Agent Journal

**Experiments:** 44 | **Kept:** 7 | **Discarded:** 37 | **Crashed:** 0

---
### Experiment 0: Baseline run. DEPTH=4, ASPECT_RATIO=96, HEAD_DIM=128, model_dim=512, n_head=4. MFU extremely low at 4.68% — model is far too small for GB10 GPU. Only 2.6 GB VRAM used. Primary issue: matrix ops too small for efficient Blackwell execution. Next: scale up model size (DEPTH=8) and batch size.
**Decision:** [+] keep << NEW BEST

**Hypothesis:** Model is far too small for the GB10. Need to scale up to improve MFU and eventually val_bpb.

**Results:** val_bpb=1.305564 | mem=2.6 GB | MFU=4.7% | steps=548

---
### Experiment 1: Increased DEPTH=8 and DEVICE_BATCH_SIZE=32. Model 4.8x larger but only 4.4x slower per step. Token throughput collapsed from 35.9M to 8.2M. val_bpb WORSE: 1.485 vs 1.305 baseline. The GB10 is in a regime where more tokens > bigger model for 5-min budget.
**Decision:** [x] discard

**Results:** val_bpb=1.485397 | mem=16.6 GB | MFU=5.5% | steps=125

**Reasoning:** On GB10 at 5-min budget, token throughput is critical. Bigger model = fewer tokens = worse val_bpb. Keep model small (DEPTH=4). Focus on hyperparameter tuning to get better quality per token.

---
### Experiment 2: Reduced WARMDOWN_RATIO from 0.5 to 0.25. Same model as baseline. val_bpb WORSE: 1.314 vs 1.305. The long cooldown is important for generalization — the final 50% of training at decaying LR is doing useful work.
**Decision:** [x] discard

**Results:** val_bpb=1.314421 | mem=2.6 GB | MFU=4.7% | steps=546

**Reasoning:** WARMDOWN_RATIO=0.5 is good. The aggressive LR decay helps the model converge. Don't reduce warmdown.

---
### Experiment 3: Increased MATRIX_LR from 0.04 to 0.05. val_bpb slightly worse: 1.308730 vs 1.305564 baseline. Marginal degradation — the default Muon LR of 0.04 appears well-tuned.
**Decision:** [x] discard

**Results:** val_bpb=1.308730 | mem=2.6 GB | MFU=4.7% | steps=546

**Reasoning:** MATRIX_LR=0.04 is optimal or near-optimal. Don't push Muon LR higher.

---
### Experiment 4: TOTAL_BATCH_SIZE=2**15 (32768): halved batch size doubles optimizer steps. val_bpb improved massively from 1.305564 to 1.233130 - a huge win!
**Decision:** [+] keep << NEW BEST

**Results:** val_bpb=1.233130 | mem=2.5 GB | MFU=4.6% | steps=1063

**Reasoning:** More optimizer steps per token budget is extremely beneficial. Smaller batch = more gradient updates = much better generalization in fixed-time budget. Try even smaller batch next.

---
### Experiment 5: TOTAL_BATCH_SIZE=2**14 (16384) with DEVICE_BATCH_SIZE=8: 4x more optimizer steps vs baseline. val_bpb=1.239508, slightly worse than exp_004 (1.233130).
**Decision:** [x] discard

**Results:** val_bpb=1.239508 | mem=1.4 GB | MFU=4.4% | steps=2045

**Reasoning:** There's an optimal batch size. 2**15=32768 is better than 2**14=16384. The sweet spot is at 32K tokens per step. Too small batches hurt too.

---
### Experiment 6: EMBEDDING_LR=0.3 on top of exp_004 (32K batch). val_bpb=1.234525 slightly worse than 1.233130.
**Decision:** [x] discard

**Results:** val_bpb=1.234525 | mem=2.5 GB | MFU=4.6% | steps=1060

**Reasoning:** EMBEDDING_LR=0.6 is better than 0.3 on this model size. Higher embedding LR seems to work well with the dmodel scaling.

---
### Experiment 7: WARMUP_RATIO=0.05 on 32K batch baseline. val_bpb=1.233256 vs 1.233130 - essentially identical, no benefit.
**Decision:** [x] discard

**Results:** val_bpb=1.233256 | mem=2.5 GB | MFU=4.6% | steps=1061

**Reasoning:** Warmup doesn't help with the short training regime. The model learns well from step 0.

---
### Experiment 8: FINAL_LR_FRAC=0.1: keep 10% of LR at end of warmdown. val_bpb=1.231562 slightly better than 1.233130.
**Decision:** [+] keep << NEW BEST

**Results:** val_bpb=1.231562 | mem=2.5 GB | MFU=4.6% | steps=1062

**Reasoning:** Keeping 10% of LR at end of training slightly helps. The model benefits from not decaying fully to zero.

---
### Experiment 9: ADAM_BETAS=(0.9,0.95): higher beta1 for more stable momentum. val_bpb=1.234426 worse than exp_008 1.231562.
**Decision:** [x] discard

**Results:** val_bpb=1.234426 | mem=2.5 GB | MFU=4.6% | steps=1061

**Reasoning:** ADAM_BETAS=(0.8, 0.95) is better than (0.9, 0.95). Lower beta1 reacts faster to gradient changes.

---
### Experiment 10: WEIGHT_DECAY=0.1 on top of exp_008 settings (32K batch, FINAL_LR_FRAC=0.1). val_bpb=1.230003 new best!
**Decision:** [+] keep << NEW BEST

**Results:** val_bpb=1.230003 | mem=2.5 GB | MFU=4.6% | steps=1063

**Reasoning:** Less regularization (0.1 vs 0.2) helps in this short-training regime. The model underfits, so less regularization is better.

---
### Experiment 11: WEIGHT_DECAY=0.05 on top of exp_010 stack. val_bpb=1.229808 very slightly better than 1.230003.
**Decision:** [+] keep << NEW BEST

**Results:** val_bpb=1.229808 | mem=2.5 GB | MFU=4.6% | steps=1060

**Reasoning:** Less weight decay continues to help marginally. Try 0.0 next to see if trend continues.

---
### Experiment 12: WEIGHT_DECAY=0.0: no weight decay. val_bpb=1.230894 worse than 0.05 (1.229808). Sweet spot is 0.05.
**Decision:** [x] discard

**Results:** val_bpb=1.230894 | mem=2.5 GB | MFU=4.6% | steps=1060

**Reasoning:** WEIGHT_DECAY=0.05 is the sweet spot. Some regularization is needed (0.0 is too little, 0.2 is too much).

---
### Experiment 13: WINDOW_PATTERN=L: all global attention instead of mixed SSSL. val_bpb=1.227754 vs prev best 1.229808. Improvement of 0.002054.
**Decision:** [+] keep << NEW BEST

**Results:** val_bpb=1.227754 | mem=2.5 GB | MFU=5.4% | steps=1069

**Reasoning:** Global attention (L) is better than mixed SSSL for this small model. Simpler pattern wins. New best: 1.227754.

---
### Experiment 14: DEPTH=5 (model_dim=512, n_head=4, 36.7M params). val_bpb=1.248339 vs baseline 1.227754. Much worse - only 635 steps vs 1069.
**Decision:** [x] discard

**Results:** val_bpb=1.248339 | mem=3.9 GB | MFU=5.8% | steps=635

**Reasoning:** For this 5-min budget on GB10, data efficiency beats model capacity. More depth => fewer tokens processed => worse val_bpb. Keep DEPTH=4.

---
### Experiment 15: MQA: n_kv_head=1. Reduces VE from 6.3M to 2.1M params, 1130 steps vs 1069. val_bpb=1.237249 worse than 1.227754.
**Decision:** [x] discard

**Results:** val_bpb=1.237249 | mem=2.3 GB | MFU=5.4% | steps=1130

**Reasoning:** Full MHA (n_kv_head=n_head) beats MQA for this task. VE quality matters more than extra training steps from smaller KV.

---
### Experiment 16: Removed value embeddings entirely. Expected 47% more steps but only got 2.2% (1093 vs 1069). VE lookup is fast but contributes real signal. val_bpb=1.243438 vs 1.227754.
**Decision:** [x] discard

**Results:** val_bpb=1.243438 | mem=2.5 GB | MFU=5.5% | steps=1093

**Reasoning:** VE lookup is nearly free in compute time. Removing VE saves params but hurts val_bpb by 0.016. Keep VE.

---
### Experiment 17: WARMDOWN_RATIO=0.7 (70% of training in cooldown). val_bpb=1.229443 vs 1.227754. Slightly worse.
**Decision:** [x] discard

**Results:** val_bpb=1.229443 | mem=2.5 GB | MFU=5.3% | steps=1062

**Reasoning:** WARMDOWN_RATIO=0.5 seems near-optimal. 0.25 worse, 0.5 best, 0.7 slightly worse. Don't go beyond 0.5 for warmdown.

---
### Experiment 18: Cosine LR decay instead of linear warmdown. val_bpb=1.228745 vs 1.227754. Almost no difference.
**Decision:** [x] discard

**Results:** val_bpb=1.228745 | mem=2.5 GB | MFU=5.4% | steps=1065

**Reasoning:** Linear LR decay slightly better than cosine at WARMDOWN_RATIO=0.5. Stick with linear for simplicity.

---
### Experiment 19: GeLU activation instead of squared ReLU. val_bpb=1.241376 vs 1.227754. Much worse (-0.013).
**Decision:** [x] discard

**Results:** val_bpb=1.241376 | mem=2.5 GB | MFU=5.3% | steps=1063

**Reasoning:** Squared ReLU (relu^2) significantly outperforms GeLU for this task. The sparsity properties of relu^2 are beneficial. Do not change activation.

---
### Experiment 20: softcap=30 instead of 15. val_bpb=1.234503 vs 1.227754. Worse.
**Decision:** [x] discard

**Results:** val_bpb=1.234503 | mem=2.5 GB | MFU=5.4% | steps=1067

**Reasoning:** softcap=15 is better than 30. The tighter logit capping helps training stability or generalization.

---
### Experiment 21: Constant weight decay WEIGHT_DECAY=0.05 throughout training instead of decaying to 0. val_bpb=1.228057 vs 1.227754.
**Decision:** [x] discard

**Results:** val_bpb=1.228057 | mem=2.5 GB | MFU=5.4% | steps=1067

**Reasoning:** Decaying weight decay to 0 is marginally better than constant. Keep the original get_weight_decay schedule.

---
### Experiment 22: HEAD_DIM=96 (n_head=4 vs 3, same model_dim=384, same params). val_bpb=1.231381 vs 1.227754.
**Decision:** [x] discard

**Results:** val_bpb=1.231381 | mem=2.5 GB | MFU=5.4% | steps=1067

**Reasoning:** HEAD_DIM=128 (n_head=3) outperforms HEAD_DIM=96 (n_head=4). Larger head dimension is better for this model size.

---
### Experiment 23: Gated MLP: relu²(gate)*value with same param count. val_bpb=1.245906 vs 1.227754. Much worse + 3 matmuls = fewer steps.
**Decision:** [x] discard

**Results:** val_bpb=1.245906 | mem=2.5 GB | MFU=5.2% | steps=1027

**Reasoning:** Standard 4x MLP with relu² is better than gated variant. Direct activation is better than gating for this task.

---
### Experiment 24: EMBEDDING_LR=0.9 (up from 0.6). val_bpb=1.225181 vs 1.227754. NEW BEST! Improvement of 0.002573.
**Decision:** [+] keep << NEW BEST

**Results:** val_bpb=1.225181 | mem=2.5 GB | MFU=5.4% | steps=1068

**Reasoning:** Higher embedding LR helps. Previous low-end search (0.3 was worse) missed the high end. Try pushing higher (1.2, 1.5).

---
### Experiment 25: EMBEDDING_LR=1.2. val_bpb=1.227544 vs new best 1.225181 (EMBEDDING_LR=0.9). Too high.
**Decision:** [x] discard

**Results:** val_bpb=1.227544 | mem=2.5 GB | MFU=5.4% | steps=1066

**Reasoning:** EMBEDDING_LR sweet spot is around 0.9. 1.2 is too high, 0.6 was too low. Stay at 0.9.

---
### Experiment 26: MATRIX_LR=0.05 with EMBEDDING_LR=0.9. val_bpb=1.229058 vs 1.225181. Worse.
**Decision:** [x] discard

**Results:** val_bpb=1.229058 | mem=2.5 GB | MFU=5.4% | steps=1068

**Reasoning:** MATRIX_LR=0.04 is optimal for Muon. 0.05 is too high. Don't change Muon LR.

---
### Experiment 27: UNEMBEDDING_LR=0.008 (2x). val_bpb=1.227903 vs 1.225181. Worse.
**Decision:** [x] discard

**Results:** val_bpb=1.227903 | mem=2.5 GB | MFU=5.4% | steps=1067

**Reasoning:** UNEMBEDDING_LR=0.004 is optimal. Higher (0.008) hurts. LM head prefers slow, stable learning.

---
### Experiment 28: FINAL_LR_FRAC=0.05 with EMBEDDING_LR=0.9. val_bpb=1.227451 vs 1.225181. Worse.
**Decision:** [x] discard

**Results:** val_bpb=1.227451 | mem=2.5 GB | MFU=5.4% | steps=1066

**Reasoning:** FINAL_LR_FRAC=0.1 is optimal. 0.05 decays too aggressively. Keep at 0.1.

---
### Experiment 29: EMBEDDING_LR=1.0. val_bpb=1.229785 vs 1.225181. Worse. LR sweep: 0.3<0.6<0.9(best)>1.0>1.2.
**Decision:** [x] discard

**Results:** val_bpb=1.229785 | mem=2.5 GB | MFU=5.4% | steps=1066

**Reasoning:** EMBEDDING_LR=0.9 is the optimal value. Don't change it.

---
### Experiment 30: Removed QK normalization (q,k = norm(q),norm(k)). val_bpb=1.250930 vs 1.225181. Catastrophic.
**Decision:** [x] discard

**Results:** val_bpb=1.250930 | mem=2.4 GB | MFU=5.4% | steps=1074

**Reasoning:** QK normalization is ESSENTIAL for training quality. Never remove it. The norm on queries and keys is critical for attention stability and convergence.

---
### Experiment 31: ADAM_BETAS=(0.85, 0.95). val_bpb=1.229335 vs 1.225181. Worse.
**Decision:** [x] discard

**Results:** val_bpb=1.229335 | mem=2.5 GB | MFU=5.4% | steps=1067

**Reasoning:** ADAM_BETAS=(0.8, 0.95) is optimal. beta1=0.80 < 0.85 < 0.90 all worse than 0.80.

---
### Experiment 32: RoPE base=100000 (vs 10000). val_bpb=1.227732 vs 1.225181. Worse.
**Decision:** [x] discard

**Results:** val_bpb=1.227732 | mem=2.5 GB | MFU=5.4% | steps=1068

**Reasoning:** RoPE base=10000 is optimal for MAX_SEQ_LEN=2048. Higher base=100000 slightly hurts.

---
### Experiment 33: ASPECT_RATIO=64: model_dim=256, n_head=2, 11.5M params, 1533 steps, 50.2M tokens. val_bpb=1.235403 vs 1.225181.
**Decision:** [x] discard

**Results:** val_bpb=1.235403 | mem=1.9 GB | MFU=4.4% | steps=1533

**Reasoning:** Smaller model (11.5M) with more data (50M tokens) is worse than current (19.7M, 35M tokens). Model capacity is the bottleneck, not data quantity. Don't shrink model.

---
### Experiment 34: x0_lambdas init=0.2 (vs 0.1). val_bpb=1.226653 vs 1.225181. Marginally worse.
**Decision:** [x] discard

**Results:** val_bpb=1.226653 | mem=2.5 GB | MFU=5.4% | steps=1067

**Reasoning:** x0_lambdas init=0.1 is marginally better than 0.2. Weak initial x0 connection is better.

---
### Experiment 35: Muon beta2=0.99 (NorMuon second moment). val_bpb=1.227180 vs 1.225181. Slightly worse.
**Decision:** [x] discard

**Results:** val_bpb=1.227180 | mem=2.5 GB | MFU=5.4% | steps=1068

**Reasoning:** Muon beta2=0.95 is better than 0.99. Faster second moment update helps Muon optimizer.

---
### Experiment 37: Constant Muon momentum=0.95 (skip warmup from 0.85 over 300 steps). val_bpb=1.232558 vs 1.225181. Much worse.
**Decision:** [x] discard

**Results:** val_bpb=1.232558 | mem=2.5 GB | MFU=5.4% | steps=1069

**Reasoning:** Muon momentum warmup from 0.85→0.95 over 300 steps is important. Starting at constant 0.95 hurts significantly (-0.007 bpb). The gradual momentum increase helps stabilize early training.

---
### Experiment 38: ADAM_BETAS beta1=0.9 (vs 0.8). val_bpb=1.231032 vs 1.225181. Worse.
**Decision:** [x] discard

**Results:** val_bpb=1.231032 | mem=2.5 GB | MFU=5.4% | steps=1068

**Reasoning:** AdamW beta1=0.8 is better than the standard 0.9 for embedding/scalar params. More aggressive momentum helps.

---
### Experiment 39: HEAD_DIM=64 (6 heads) vs HEAD_DIM=128 (3 heads). Same model_dim=384, same 19.7M params. val_bpb=1.236376 vs 1.225181. Much worse.
**Decision:** [x] discard

**Results:** val_bpb=1.236376 | mem=2.5 GB | MFU=5.4% | steps=1065

**Reasoning:** HEAD_DIM=128 (3 heads) is significantly better than HEAD_DIM=64 (6 heads) for this model size. Larger head dimension is preferable.

---
### Experiment 40: SCALAR_LR=0.3 (vs 0.5). val_bpb=1.226272 vs 1.225181. Within noise, marginally worse.
**Decision:** [x] discard

**Results:** val_bpb=1.226272 | mem=2.5 GB | MFU=5.4% | steps=1069

**Reasoning:** SCALAR_LR=0.5 is marginally better than 0.3. Scalar param LR is well-tuned at 0.5.

---
### Experiment 41: WARMDOWN_RATIO=0.35 (vs 0.5). val_bpb=1.228420 vs 1.225181. Worse.
**Decision:** [x] discard

**Results:** val_bpb=1.228420 | mem=2.5 GB | MFU=5.4% | steps=1068

**Reasoning:** WARMDOWN_RATIO=0.5 is better than 0.35. Longer warmdown phase (50% of training) helps convergence.

---
### Experiment 42: ADAM_BETAS beta2=0.99 (vs 0.95). val_bpb=1.227012 vs 1.225181. Marginally worse.
**Decision:** [x] discard

**Results:** val_bpb=1.227012 | mem=2.5 GB | MFU=5.4% | steps=1068

**Reasoning:** ADAM_BETAS=(0.8, 0.95) is better than (0.8, 0.99). Fast second moment update (beta2=0.95) is optimal for AdamW on embeddings/scalars.

---
### Experiment 43: FINAL_LR_FRAC=0.15 (vs 0.1). val_bpb=1.225887 vs 1.225181. Within noise.
**Decision:** [x] discard

**Results:** val_bpb=1.225887 | mem=2.5 GB | MFU=5.4% | steps=1068

**Reasoning:** FINAL_LR_FRAC=0.1 marginally better than 0.15. Small LR tail at end of training helps convergence but not too much.

---
### Experiment 44: softcap=30 (vs 15). val_bpb=1.231938 vs 1.225181. Worse.
**Decision:** [x] discard

**Results:** val_bpb=1.231938 | mem=2.5 GB | MFU=5.4% | steps=1068

**Reasoning:** softcap=15 is better than 30. Tighter logit clamping helps training stability at this scale.

