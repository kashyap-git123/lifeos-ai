# Transformer and attention fundamentals

## 1. From text to tokens
A tokenizer converts text into token IDs. Tokens may be whole words, word fragments or punctuation. The embedding table maps each token ID to a learned vector. Token count, not character count, determines context-window usage.

## 2. Position information
Self-attention alone does not encode token order. Positional embeddings or rotary positional embeddings (RoPE) provide position information so the model can distinguish sequences with the same words in different orders.

## 3. Scaled dot-product self-attention
For hidden states X, learned matrices produce Q = XWq, K = XWk and V = XWv. Attention is softmax(QKᵀ / √dₖ)V. Queries select relevant keys; the resulting weights combine value vectors. Scaling helps keep dot products in a numerically useful range.

## 4. Multi-head attention
Several attention heads operate in parallel with different learned projections. Their outputs are concatenated and projected, allowing the network to represent different token relationships at once.

## 5. Causal masking and decoder-only LLMs
A causal mask prevents a position from attending to future positions. Decoder-only models predict the next token autoregressively. During inference, generated tokens are appended to the context and become input to subsequent steps.

## 6. Transformer block
A typical decoder block includes normalization, masked multi-head attention, residual connections, a feed-forward network (often with a gated activation), and another residual connection. Residual paths help gradients flow through deep networks.

## 7. Training objectives
Pretraining commonly minimizes next-token cross-entropy. Instruction tuning trains on instruction/response examples. Fine-tuning data must be representative, clean, non-duplicated and split into training/validation/test sets before training.

## 8. LoRA
Low-Rank Adaptation freezes the original weight matrix W and learns a low-rank update ΔW = B A, commonly scaled by alpha/r. Only the small adapter matrices are trained. LoRA reduces trainable parameter count and optimizer state, but model weights, activations and inference still consume memory.

## 9. Evaluation
Compare a base model and adapter on exactly the same held-out prompts. Use task-specific exact match/F1 or rubric-based quality, plus latency, tokens/sec, peak RAM/VRAM and failure rate. Training loss alone does not prove better answers. Keep the test set out of training.

## 10. LifeOS implementation
The Phase 13 LoRA script uses a tiny GPT-2 checkpoint by default as a pipeline smoke test. For meaningful experiments, use a compatible small instruction model within the workstation memory budget, curate more examples, and record a separate held-out baseline/adapter report. Do not treat synthetic starter examples as production training data.
