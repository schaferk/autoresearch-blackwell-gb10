# GB10 Blackwell Autoresearch Results Summary

## Overview
- **Total experiments:** 151
- **Kept (improved):** 26
- **Discarded:** 122
- **Crashes:** 3
- **Success rate:** 17%

## Best Result
- **Baseline val_bpb:** 1.463472
- **Best val_bpb:** 1.134565
- **Improvement:** 0.328907 (22.47%)
- **Best memory:** 6.1 GB
- **Description:** EMBEDDING_LR=1.6 re-test with x1 highway architecture

## All Experiments

| # | Commit | val_bpb | Memory (GB) | Status | Description |
|---|--------|---------|-------------|--------|-------------|
| 0 | `0d0ae7b` | 1.463472 | 44.0 | ++ | baseline (FA3->SDPA, cu130, GB10 FLOPS) |
| 1 | `68947e0` | 1.239976 | 43.8 | ++ | TOTAL_BATCH=2^18 batch=128 grad_accum=1: 169 steps |
| 2 | `498c438` | 1.185598 | 22.1 | ++ | TOTAL_BATCH=2^17 batch=64 grad_accum=1: 329 steps |
| 3 | `8c000a9` | 1.164009 | 11.3 | ++ | TOTAL_BATCH=2^16 batch=32 grad_accum=1: 628 steps |
| 4 | `d324222` | 1.167819 | 5.9 | -- | TOTAL_BATCH=2^15 batch=16: 1175 steps - too noisy |
| 5 | `fc525fc` | 0.000000 | 0.0 | XX | depth=12 dim=768: Triton PTX sm_121a unsupported |
| 6 | `8cef7d6` | 0.000000 | 0.0 | XX | dim=640 n_head=5: same Triton PTX sm_121a issue |
| 7 | `47086c0` | 1.249277 | 24.3 | -- | depth=12 with system ptxas: 251 steps - too few |
| 8 | `a992ba4` | 1.208302 | 17.1 | -- | depth=10 dim=640: 354 steps - too few vs depth=8 |
| 9 | `23fe900` | 1.170112 | 11.3 | -- | WARMDOWN_RATIO=0.25: slightly worse than 0.5 |
| 10 | `5148643` | 1.168377 | 11.3 | -- | MATRIX_LR=0.06: slightly worse than 0.04 |
| 11 | `3cafe91` | 1.161553 | 11.3 | ++ | WARMDOWN_RATIO=0.7: new best! longer annealing helps |
| 12 | `eef5cdb` | 1.162650 | 11.3 | -- | WARMDOWN_RATIO=0.9: slightly worse than 0.7 |
| 13 | `f3cbb85` | 1.161735 | 11.3 | -- | Muon momentum ramp 300->150 steps: negligible change |
| 14 | `775b973` | 1.161098 | 11.3 | ++ | EMBEDDING_LR=1.0: marginal improvement over 0.6 |
| 15 | `c587216` | 1.160296 | 11.3 | ++ | WINDOW_PATTERN=SSLL: 4 full-context layers |
| 16 | `25bbdd2` | 1.160160 | 11.3 | ++ | WINDOW_PATTERN=SLLL: 6 full-context layers best window |
| 17 | `081640a` | 1.160897 | 11.3 | -- | WINDOW_PATTERN=LLLL: slightly worse than SLLL |
| 18 | `7e599e8` | 1.173444 | 11.3 | XX | UNEMBEDDING_LR=0.008 doubled: training crashed |
| 19 | `f543d33` | 1.162548 | 11.0 | -- | SwiGLU activation (8/3x hidden, parameter parity with relu^2 4x) |
| 20 | `2c6471a` | 1.177779 | 11.3 | -- | HEAD_DIM=64 (8 heads instead of 4 for dim=512) |
| 21 | `cca83ac` | 1.160843 | 11.3 | -- | WEIGHT_DECAY=0.1 (half current 0.2) |
| 22 | `d2a5c6d` | 1.168110 | 10.3 | -- | Parallel attention+MLP (GPT-J style, single norm per layer) |
| 23 | `4ad9716` | 1.159502 | 10.1 | ++ | DEPTH=7 (one fewer layer, more steps at same batch) |
| 24 | `9051f2c` | 1.145167 | 6.8 | ++ | DEPTH=6 (dim=384 due to HEAD_DIM rounding, much smaller model, massive step count increase) |
| 25 | `c28d3be` | 1.148410 | 5.9 | -- | DEPTH=5 (5 layers, dim=384, even more steps) |
| 26 | `c148fe5` | 1.144633 | 4.9 | ++ | DEPTH=4, ASPECT_RATIO=96 (dim=384 same, fewer layers, 1594 steps) |
| 27 | `412ff65` | 1.147956 | 4.0 | -- | DEPTH=3, ASPECT_RATIO=128 (dim=384, 1952 steps) |
| 28 | `a226c96` | 1.151729 | 2.5 | -- | batch=16, total=2^15 (~3034 steps) for depth=4 small model |
| 29 | `0c4fcd0` | 1.144418 | 4.9 | ++ | WINDOW_PATTERN=LLLL for depth=4 (all full-context layers) |
| 30 | `d507c7a` | 1.145015 | 4.9 | -- | WARMDOWN_RATIO=0.8 for depth=4 model |
| 31 | `21d4243` | 1.143959 | 6.4 | ++ | MLP expansion 4x->8x for depth=4 model |
| 32 | `11b5c7e` | 1.154794 | 8.0 | -- | MLP expansion 12x for depth=4 |
| 33 | `54a13bd` | 1.149806 | 5.1 | -- | DEPTH=3, ASPECT_RATIO=128 (dim=384) with 8x MLP |
| 34 | `6cab365` | 1.161045 | 4.6 | -- | ASPECT_RATIO=64, dim=256 with depth=4 8x MLP |
| 35 | `058ff18` | 1.153877 | 6.4 | -- | MATRIX_LR=0.02 with depth=4 8x MLP |
| 36 | `1353913` | 1.145628 | 6.4 | -- | EMBEDDING_LR=0.7 for depth=4 8x MLP dim=384 |
| 37 | `b1f83e1` | 1.144249 | 6.4 | -- | WARMDOWN_RATIO=0.6 for depth=4 8x MLP |
| 38 | `c0507b2` | 1.147732 | 6.4 | -- | MATRIX_LR=0.06 for depth=4 8x MLP |
| 39 | `c125561` | 1.150836 | 7.2 | -- | MLP 10x (between 8x best and 12x worse) |
| 40 | `702175a` | 1.164424 | 6.3 | -- | Ablate value embeddings (no VEs) |
| 41 | `7fcca49` | 1.154845 | 6.6 | -- | All-layer value embeddings (every layer has VE) |
| 42 | `d068abc` | 1.150115 | 6.4 | -- | Cosine LR warmdown (replace linear with cosine decay) |
| 43 | `5ad6fc0` | 1.146822 | 6.4 | -- | SwiGLU compute-parity with relu^2 8x (hidden=16d/3=2048 for d=384) |
| 44 | `a58f6eb` | 1.146983 | 6.4 | -- | ADAM_BETAS=(0.9,0.99) for embedding/unembedding params |
| 45 | `0323fc6` | 1.142597 | 6.1 | ++ | MLP 7x (~1307 steps, fine-grained between 4x and 8x) |
| 46 | `2f1444b` | 1.143301 | 5.7 | -- | MLP 6x (searching below 7x best) |
| 47 | `19a4ab0` | 1.143016 | 6.1 | -- | WARMDOWN_RATIO=0.75 at 7x MLP (fine-grained search) |
| 48 | `6dced2c` | 1.143168 | 6.1 | -- | Muon NorMuon beta2=0.99 (slower variance adaptation) |
| 49 | `40cf1b7` | 1.225108 | 11.4 | -- | MQA n_kv_head=1 (save ~5M params in KV matrices + smaller VEs) |
| 50 | `daaeecc` | 1.150676 | 6.1 | -- | SCALAR_LR=1.0 (double from 0.5) |
| 51 | `3aa3d91` | 1.161521 | 6.1 | -- | Muon ns_steps=3 (fewer Newton-Schulz iterations) |
| 52 | `73fdccb` | 1.141695 | 6.1 | ++ | EMBEDDING_LR=1.5 (higher embedding LR) |
| 53 | `8751180` | 1.147362 | 6.1 | -- | EMBEDDING_LR=2.0 (testing even higher embedding LR) |
| 54 | `2d4274d` | 1.147466 | 6.1 | -- | WARMUP_RATIO=0.03 (short 3% warmup) |
| 55 | `689f29e` | 1.140832 | 6.1 | ++ | FINAL_LR_FRAC=0.05 (end at 5% of peak LR) |
| 56 | `cb08f3a` | 1.140978 | 6.1 | -- | WARMDOWN_RATIO=0.75 with FINAL_LR_FRAC=0.05 |
| 57 | `cb08f3a` | 1.140978 | 6.1 | -- | warmdown_ratio=0.75 (duplicate/already logged) |
| 58 | `f584c8e` | 1.149064 | 6.1 | -- | remove softcap (no logit capping) |
| 59 | `f04d541` | 1.146673 | 6.1 | -- | softcap=30 (double logit cap) |
| 60 | `ad78ed3` | 1.150190 | 6.1 | -- | constant weight decay (remove WD schedule) |
| 61 | `2efeddf` | 1.152342 | 6.1 | -- | norm(q) only, not norm(k) |
| 62 | `1931720` | 1.150816 | 6.1 | -- | remove x0_lambdas highway connections |
| 63 | `99e3de7` | 1.146045 | 6.1 | -- | ADAM_BETAS=(0.9,0.95) higher beta1 |
| 64 | `8f20e3a` | 1.142945 | 6.1 | -- | WEIGHT_DECAY=0.25 |
| 65 | `4390135` | 1.139184 | 6.1 | ++ | x0_lambdas init=0.0 (highway starts from zero) |
| 66 | `dc342d9` | 1.142850 | 6.1 | -- | x0_lambdas init=0.2 (larger initial highway) |
| 67 | `bdcc8ad` | 1.141573 | 6.1 | -- | SCALAR_LR=0.25: worse than 0.5 with x0_init=0.0 |
| 68 | `5ad1a06` | 1.140117 | 6.1 | -- | EMBEDDING_LR=1.7: slightly worse than 1.5 with x0_init=0.0 |
| 69 | `d8d64f0` | 1.154521 | 5.9 | -- | tied VE to wte: worse (1.154 vs 1.139) - VEs need separate representations |
| 70 | `1dcdaba` | 1.151295 | 6.1 | -- | RoPE base=1000: much worse (base=10000 optimal) |
| 71 | `d4bc809` | 1.140699 | 6.1 | -- | ve_gate_channels=64: slightly worse than 32 (simpler gate better) |
| 72 | `1f282be` | 1.271351 | 6.1 | -- | EMA decay=0.999 for evaluation weights |
| 73 | `f7d1df4` | 1.140913 | 6.1 | -- | MATRIX_LR=0.05 (was 0.04, testing higher Muon LR) |
| 74 | `2bd6a0c` | 1.142439 | 6.1 | -- | MATRIX_LR=0.03 (was 0.04, bracketing optimum) |
| 75 | `2aca0d4` | 1.145516 | 6.1 | -- | UNEMBEDDING_LR=0.008 (2x, testing higher lm_head LR) |
| 76 | `58dfd74` | 1.144028 | 6.1 | -- | UNEMBEDDING_LR=0.002 (0.5x, bracketing lm_head LR) |
| 77 | `eb50735` | 1.141574 | 6.1 | -- | SCALAR_LR=1.0 (was 0.5, higher x0/resid scalar LR) |
| 78 | `8ac32a2` | 1.138734 | 6.1 | ++ | Muon beta2=0.9 (was 0.95, faster NorMuon normalization) |
| 79 | `0d9bbb5` | 1.138795 | 6.1 | -- | Muon beta2=0.85 (continuing trend from 0.95->0.9) |
| 80 | `86349d7` | 1.139071 | 6.1 | -- | Muon beta2=0.8 (testing even faster NorMuon normalization) |
| 81 | `a0a0892` | 1.140004 | 6.1 | -- | ADAM_BETAS=(0.8,0.9) lower beta2 matching Muon finding |
| 82 | `bd633eb` | 1.137934 | 6.1 | ++ | WEIGHT_DECAY=0.15 (was 0.2, less regularization) |
| 83 | `cc000bc` | 1.137392 | 6.1 | ++ | WEIGHT_DECAY=0.1 (continuing lower WD trend) |
| 84 | `7a5af26` | 1.139342 | 6.1 | -- | WEIGHT_DECAY=0.05 (continuing lower WD trend) |
| 85 | `f1e2cab` | 1.138107 | 6.1 | -- | Muon final momentum=0.9 (was 0.95, aligning with beta2) |
| 86 | `c711787` | 1.138635 | 6.1 | -- | x0_lambdas betas=(0.8,0.95) matching main ADAM_BETAS |
| 87 | `717a88b` | 1.139134 | 6.1 | -- | EMBEDDING_LR=1.3 (re-tuning with WD=0.1 new baseline) |
| 88 | `be5d6d2` | 1.138004 | 6.1 | -- | EMBEDDING_LR=1.7 (confirming 1.5 optimal with WD=0.1) |
| 89 | `29332fe` | 1.137525 | 6.1 | -- | FINAL_LR_FRAC=0.03 (lower floor, was 0.05) |
| 90 | `eaf8541` | 1.136886 | 6.1 | ++ | softcap=12 (tighter logit cap, was 15) |
| 91 | `846c90d` | 1.139091 | 6.1 | -- | softcap=10 (even tighter, trend 30>15>12) |
| 92 | `d22dbb5` | 1.137134 | 6.1 | -- | WARMDOWN_RATIO=0.65 (less warmdown than 0.7) |
| 93 | `652ded8` | 1.139257 | 6.2 | -- | VE on all 4 layers (was alternating 2/4) |
| 94 | `884c7dc` | 1.137143 | 6.1 | -- | ve_gate_channels=16 (was 32, simpler gate) |
| 95 | `b333ebc` | 1.137851 | 6.1 | -- | MLP 8x expansion re-test with new best config |
| 96 | `56d2677` | 1.136403 | 6.1 | ++ | RoPE base=50000 (was 10000, larger frequency spread) |
| 97 | `352b8ef` | 1.137509 | 6.1 | -- | RoPE base=500000 (trend: higher base helps) |
| 98 | `fbc27b3` | 1.137945 | 6.1 | -- | RoPE base=100000 (bracketing 50000 and 500000) |
| 99 | `bec3c8f` | 1.146138 | 6.1 | -- | HEAD_DIM=64 (6 heads, was 128 with 3 heads for dim=384) |
| 100 | `1dbc95d` | 1.137412 | 6.1 | -- | resid_lambdas init=0.9 (was 1.0, slight residual compression) |
| 101 | `b16a86a` | 1.138475 | 6.1 | -- | cosine warmdown schedule (was linear) |
| 102 | `71ce380` | 1.138072 | 6.1 | -- | RoPE base=30000 (fine-tuning between 10k and 50k) |
| 103 | `565af4d` | 1.137458 | 6.1 | -- | resid_lambdas LR=scalar_lr*0.1 (was 0.01, 10x higher) |
| 104 | `6b923c7` | 1.136985 | 6.1 | -- | WEIGHT_DECAY=0.08 (fine-tuning around 0.1) |
| 105 | `0f2749d` | 1.136788 | 6.1 | -- | WEIGHT_DECAY=0.12 (fine-tuning other side) |
| 106 | `6c6a5e3` | 1.462637 | 6.1 | -- | label_smoothing=0.1 in cross-entropy loss |
| 107 | `c0f44db` | 1.137013 | 6.1 | -- | Muon beta2=0.92 (fine-tuning between 0.9 and 0.95) |
| 108 | `7df5bc3` | 1.136557 | 6.1 | -- | ADAM_BETAS=(0.75,0.95) lower beta1, testing trend from 0.9->0.8 |
| 109 | `8af8233` | 1.155938 | 6.1 | -- | DEPTH=5 ASPECT_RATIO=40 dim=256 2-head deeper narrower model |
| 110 | `e0f69ba` | 1.146310 | 6.1 | -- | SwiGLU MLP with hidden=1792 (param-parity to 7x squared-relu) |
| 111 | `43be64f` | 1.161546 | 6.1 | -- | Parallel transformer block: single shared norm for both attention and MLP |
| 112 | `d746dc8` | 1.141638 | 6.1 | -- | WARMUP_RATIO=0.01 (1% LR warmup, ~13 steps) |
| 113 | `c6311f4` | 1.137004 | 6.1 | -- | WD floor=0.02 (decay from 0.1 to 0.02, not to 0) |
| 114 | `4b6c957` | 1.137919 | 6.1 | -- | MLP 7.5x expansion (hidden=2880, between 7x optimal and 8x tested) |
| 115 | `4bc67fe` | 1.135924 | 6.1 | ++ | x1_lambdas: highway connections from layer-0 output to layers 1, 2, 3 |
| 116 | `cf7a195` | 1.137937 | 6.1 | -- | x2_lambdas: add highway from layer-1 output to layers 2, 3 (full dense connectivity) |
| 117 | `e2fb969` | 1.136863 | 6.1 | -- | x1_lambdas init=0.01 vs 0.0 (bootstrap highway from start) |
| 118 | `7ed3a12` | 1.135461 | 6.1 | ++ | x1_lambda: highway from layer-0 output to LAST layer only (not all subsequent) |
| 119 | `a0eebf2` | 1.135303 | 6.1 | ++ | x1_lambdas to last 2 layers (layers 2 and 3) |
| 120 | `8fef372` | 1.138328 | 6.1 | -- | norm(x1) injection: apply RMSNorm to x1 before highway injection |
| 121 | `1646d70` | 1.136488 | 6.1 | -- | x1_lambda to second-to-last layer only (layer 2, not layer 3) |
| 122 | `c04e355` | 1.137983 | 6.1 | -- | x1 (layer-0 out) to {2,3} + x2 (layer-1 out) to {3} |
| 123 | `2fb7ece` | 1.135556 | 6.1 | -- | WARMDOWN_RATIO=0.75 re-test with x1 highway arch |
| 124 | `406bcf4` | 1.153739 | 6.1 | -- | x1_scales (2, n_embd) per-channel scaling vs scalar x1_lambdas (2,) |
| 125 | `57e2506` | 1.135303 | 6.1 | -- | EMBEDDING_LR=1.4 re-test on x1 highway baseline |
| 126 | `be5f307` | 1.141348 | 6.1 | -- | DEPTH=5 ASPECT_RATIO=64 dim=384 (5 layers same dim as depth=4 baseline) |
| 127 | `be95256` | 1.138882 | 6.1 | -- | x0_lambdas restricted to last 2 layers (like x1 pattern) |
| 128 | `73e254e` | 1.134565 | 6.1 | ++ | EMBEDDING_LR=1.6 re-test with x1 highway architecture |
| 129 | `b00d973` | 1.135425 | 6.1 | -- | EMBEDDING_LR=1.7 (continuing trend from 1.5 to 1.6) |
| 130 | `6c45777` | 1.134949 | 6.1 | -- | Muon beta2=0.88 (re-test with x1+EMBEDDING_LR=1.6 baseline) |
| 131 | `083de07` | 1.135843 | 6.1 | -- | ADAM_BETAS beta1=0.85 (was 0.8, re-test with x1+EMBEDDING_LR=1.6 baseline) |
| 132 | `b03b288` | 1.136893 | 6.1 | -- | ADAM_BETAS beta1=0.75 (testing lower from 0.8) |
| 133 | `440bce8` | 1.135392 | 6.1 | -- | FINAL_LR_FRAC=0.1 (was 0.05, test ending at 10% peak LR) |
| 134 | `b1fc9e3` | 1.140409 | 6.1 | -- | x0_lambdas restricted to first 2 layers only (complementary split with x1 on last 2) |
| 135 | `19842c2` | 1.139362 | 6.1 | -- | UNEMBEDDING_LR=0.006 (was 0.004, test higher lm_head Adam LR) |
| 136 | `44fba4f` | 1.140323 | 6.1 | -- | UNEMBEDDING_LR=0.002 (was 0.004, test lower direction) |
| 137 | `524d617` | 1.136697 | 6.1 | -- | ve_gate_channels=64 (was 32, more expressive VE gate) |
| 138 | `020e00e` | 1.134982 | 6.1 | -- | softcap=11 (fine-tuning between 10-worse and 12-best) |
| 139 | `adc3a96` | 1.134923 | 6.1 | -- | softcap=13 (testing above 12 to confirm softcap=12 is the peak) |
| 140 | `32e154f` | 1.138568 | 5.7 | -- | MLP expansion 6x (was 7x, test narrower MLP) |
| 141 | `29b4915` | 1.138431 | 6.4 | -- | MLP expansion 8x (test wider MLP than optimal 7x) |
| 142 | `6f2c81a` | 1.220716 | 11.4 | -- | GQA n_kv_head=1 (MQA: 3 query heads, 1 KV head) |
| 143 | `98bd82c` | 1.142438 | 6.2 | -- | VE on all 4 layers (was alternating layers 1,3 only) |
| 144 | `df8d758` | 1.153117 | 6.3 | -- | QKV-Norm: add V normalization alongside existing QK-Norm |
| 145 | `7c5aeca` | 1.142435 | 6.1 | -- | x0/x1_lambdas init=0.05 (start with small highway from step 0) |
| 146 | `fd10815` | 1.136256 | 6.1 | -- | x1 source from layer-1 output to last layer only (more processed signal) |
| 147 | `c521f75` | 1.137372 | 6.1 | -- | x0/x1 optimizer beta1=0.9 (was 0.96, test faster adaptation) |
| 148 | `c78e258` | 1.135239 | 6.1 | -- | x0/x1 optimizer beta1=0.99 (very slow adaptation, bracketing 0.96) |
| 149 | `bcb240f` | 1.135392 | 6.1 | -- | x0/x1 optimizer beta1=0.97 (fine-tuning between 0.96 and 0.99) |
| 150 | `7fdafb8` | 1.135804 | 6.1 | -- | HEAD_DIM=96 (4 attention heads instead of 3 with HEAD_DIM=128) |
