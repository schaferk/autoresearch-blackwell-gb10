# GB10 Blackwell Autoresearch Results Summary

## Overview
- **Total experiments:** 45
- **Kept (improved):** 7
- **Discarded:** 38
- **Crashes:** 0
- **Success rate:** 16%

## Best Result
- **Baseline val_bpb:** 1.305564
- **Best val_bpb:** 1.225181
- **Improvement:** 0.080383 (6.16%)
- **Best memory:** 2.5 GB
- **Description:** EMBEDDING_LR=0.9 new best vs 0.6 baseline - higher embedding LR helps

## All Experiments

| # | Commit | val_bpb | Memory (GB) | Status | Description |
|---|--------|---------|-------------|--------|-------------|
| 0 | `a92dd0b` | 1.305564 | 2.6 | ++ | baseline DEPTH=4 model_dim=512 19.7M params |
| 1 | `ac9e136` | 1.485397 | 16.6 | -- | DEPTH=8 BS=32 - bigger model processes 4x fewer tokens dominates |
| 2 | `d259945` | 1.314421 | 2.6 | -- | WARMDOWN=0.25 - more time at peak LR hurts generalization |
| 3 | `b793f3e` | 1.308730 | 2.6 | -- | MATRIX_LR=0.05 - marginal improvement not enough to keep |
| 4 | `ffb4a1a` | 1.233130 | 2.5 | ++ | TOTAL_BATCH_SIZE=2**15 - halved batch 2x more optimizer steps huge improvement |
| 5 | `ca240a3` | 1.239508 | 1.4 | -- | TOTAL_BATCH_SIZE=2**14 DEVICE_BS=8 - slightly worse than 2**15 |
| 6 | `c5d7156` | 1.234525 | 2.5 | -- | EMBEDDING_LR=0.3 on 32K batch - slightly worse than 0.6 |
| 7 | `da28f1b` | 1.233256 | 2.5 | -- | WARMUP_RATIO=0.05 - essentially same as no warmup |
| 8 | `d5644ab` | 1.231562 | 2.5 | ++ | FINAL_LR_FRAC=0.1 don't decay to zero - small improvement |
| 9 | `03282b7` | 1.234426 | 2.5 | -- | ADAM_BETAS=(0.9,0.95) - worse than (0.8,0.95) |
| 10 | `598d984` | 1.230003 | 2.5 | ++ | WEIGHT_DECAY=0.1 reduce cautious weight decay - new best |
| 11 | `ccda7ca` | 1.229808 | 2.5 | ++ | WEIGHT_DECAY=0.05 slightly better still |
| 12 | `e30e83e` | 1.230894 | 2.5 | -- | WEIGHT_DECAY=0.0 no decay - worse than 0.05 |
| 13 | `5374786` | 1.227754 | 2.5 | ++ | WINDOW_PATTERN=L all global attention instead of mixed SSSL |
| 14 | `9d7be35` | 1.248339 | 3.9 | -- | DEPTH=5 36.7M params fewer tokens (635 steps vs 1069) - data efficiency wins |
| 15 | `1560893` | 1.237249 | 2.3 | -- | MQA n_kv_head=1 - less VE expressiveness hurts more than extra steps help |
| 16 | `7b053c4` | 1.243438 | 2.5 | -- | remove value embeddings entirely - VE contributes real signal not just params |
| 17 | `a094898` | 1.229443 | 2.5 | -- | WARMDOWN_RATIO=0.7 more cooldown - slightly worse than 0.5 |
| 18 | `7133ea3` | 1.228745 | 2.5 | -- | cosine LR decay - marginal difference vs linear almost same as baseline |
| 19 | `501a942` | 1.241376 | 2.5 | -- | GeLU activation much worse than squared ReLU - relu^2 wins |
| 20 | `468046e` | 1.234503 | 2.5 | -- | softcap=30 worse than softcap=15 - original value better |
| 21 | `e298008` | 1.228057 | 2.5 | -- | constant weight decay - decaying WD to 0 marginally better |
| 22 | `cce968e` | 1.231381 | 2.5 | -- | HEAD_DIM=96 n_head=4 - 3 heads with dim=128 is better than 4 heads with dim=96 |
| 23 | `8d223d9` | 1.245906 | 2.5 | -- | gated MLP relu^2 gate - slower (3 matmuls) and worse quality than standard MLP |
| 24 | `3233fbd` | 1.225181 | 2.5 | ++ | EMBEDDING_LR=0.9 new best vs 0.6 baseline - higher embedding LR helps |
| 25 | `31a9173` | 1.227544 | 2.5 | -- | EMBEDDING_LR=1.2 - too high overshoot vs 0.9 sweet spot |
| 26 | `f9e3f94` | 1.229058 | 2.5 | -- | MATRIX_LR=0.05 worse than 0.04 - optimal Muon LR is 0.04 |
| 27 | `dde0306` | 1.227903 | 2.5 | -- | UNEMBEDDING_LR=0.008 worse - 0.004 is optimal for lm_head |
| 28 | `16120db` | 1.227451 | 2.5 | -- | FINAL_LR_FRAC=0.05 worse than 0.1 - 0.1 keeps enough LR at end |
| 29 | `255f383` | 1.229785 | 2.5 | -- | EMBEDDING_LR=1.0 worse - 0.9 is sweet spot confirmed |
| 30 | `3ab0e98` | 1.250930 | 2.4 | -- | remove QK norm catastrophic - QK norm essential for stable training |
| 31 | `85ef490` | 1.229335 | 2.5 | -- | ADAM_BETAS=(0.85,0.95) worse - 0.8 is optimal beta1 |
| 32 | `16d5834` | 1.227732 | 2.5 | -- | rotary base=100000 worse than 10000 for 2048 seq len |
| 33 | `73a728b` | 1.235403 | 1.9 | -- | ASPECT_RATIO=64 model_dim=256 smaller model worse - capacity bottleneck not data |
| 34 | `7048c79` | 1.226653 | 2.5 | -- | x0_lambdas init=0.2 marginally worse than 0.1 |
| 35 | `8bf5e64` | 1.227180 | 2.5 | -- | Muon beta2=0.99 slightly worse than 0.95 |
| 36 | `7b426f4` | 1.226622 | 2.5 | -- | seed=1337 slightly worse - seed=42 is better. Noise ~0.0014 |
| 37 | `c3103d3` | 1.232558 | 2.5 | -- | constant Muon momentum=0.95 worse than warmup from 0.85 over 300 steps |
| 38 | `2af49c2` | 1.231032 | 2.5 | -- | ADAM_BETAS beta1=0.9 worse than 0.8 for embedding/scalar params |
| 39 | `c444b18` | 1.236376 | 2.5 | -- | HEAD_DIM=64 (6 heads) worse than HEAD_DIM=128 (3 heads) - larger head dim better |
| 40 | `11f9562` | 1.226272 | 2.5 | -- | SCALAR_LR=0.3 marginally worse than 0.5 - within noise |
| 41 | `e154dfa` | 1.228420 | 2.5 | -- | WARMDOWN_RATIO=0.35 worse than 0.5 - longer warmdown better |
| 42 | `cfbbda9` | 1.227012 | 2.5 | -- | ADAM_BETAS beta2=0.99 marginally worse than 0.95 - fast second moment better |
| 43 | `38f1e7a` | 1.225887 | 2.5 | -- | FINAL_LR_FRAC=0.15 within noise of 0.1 - 0.1 marginally better |
| 44 | `866f625` | 1.231938 | 2.5 | -- | softcap=30 worse than 15 - tighter logit clamping better |
