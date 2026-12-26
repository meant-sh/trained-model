"""A faster way for mlx-lm to train Qwen3.5's recurrent layer (the "gated delta net").

mlx-lm 0.32.2 has two ways to compute this layer. Its Metal kernel is fast
but has no gradient, so it is only used to generate text. For training it
falls back to gated_delta_ops, a Python loop with one step per token. Each
step makes a new copy of the layer's state, which is 2 MB per row (32 heads
of 128 x 128 float32), and all copies are kept for the backward pass. A row
of 450 tokens through the 24 recurrent layers of Qwen3.5-4B therefore holds
tens of GB, and gradient checkpointing only lowers that by doing the forward
pass twice.

This file computes the same result in chunks of 64 tokens. It is a port of
torch_chunk_gated_delta_rule in transformers (models/qwen3_5/modeling_qwen3_5.py),
which follows the flash-linear-attention library. Inside a chunk everything
is a few batched matrix products. Only one state per chunk is kept, so a row
of 450 tokens keeps 8 states where the loop keeps 450.

Call install() before training. It replaces the function that
mlx_lm.models.qwen3_5 calls. Text generation and any call with a padding mask
still go to mlx-lm's own code.
"""

import mlx.core as mx
import mlx.nn as nn
from mlx_lm.models import gated_delta, qwen3_5

CHUNK_SIZE = 64
"""Tokens per chunk. transformers uses the same number."""


def invert_unit_lower(system):
    """Invert matrices of the form I + L, where L is strictly lower triangular.

    `system` has shape [..., n, n] with n a power of two, and only its part
    below the diagonal is read. MLX has no triangular solver that runs on the
    GPU and has a gradient, so this builds the inverse from blocks:

        inverse of [[A, 0], [C, D]]  is  [[A', 0], [-D' C A', D']]

    where A' and D' are the inverses of A and D. It starts from 1 x 1 blocks,
    whose inverse is 1, and doubles the block size until one block is left.
    For n = 64 that is 6 rounds of batched matrix products.
    """
    size = system.shape[-1]
    lead = system.shape[:-2]
    # inverses[..., b, :, :] is the inverse of diagonal block b at the current block size.
    inverses = mx.ones((*lead, size, 1, 1), dtype=system.dtype)
    block = 1
    while block < size:
        pairs = size // (2 * block)
        # Cut the matrix into 2*block squares along the diagonal and take each one's lower left quarter.
        squares = system.reshape(*lead, pairs, 2 * block, pairs, 2 * block)
        lower_left = mx.stack(
            [squares[..., pair, block:, pair, :block] for pair in range(pairs)], axis=-3
        )
        paired = inverses.reshape(*lead, pairs, 2, block, block)
        top, bottom = paired[..., 0, :, :], paired[..., 1, :, :]
        corner = -(bottom @ lower_left @ top)
        zeros = mx.zeros_like(top)
        inverses = mx.concatenate(
            [mx.concatenate([top, zeros], axis=-1), mx.concatenate([corner, bottom], axis=-1)],
            axis=-2,
        )
        block *= 2
    return inverses[..., 0, :, :]


def chunked_gated_delta(q, k, v, log_decay, beta):
    """Gated delta rule over whole sequences, starting from an empty state.

    Shapes: q and k are [B, T, Hk, Dk], already normalized by normalize_qk.
    v is [B, T, Hv, Dv]. log_decay and beta are [B, T, Hv]. Returns the
    output [B, T, Hv, Dv] and the final state [B, Hv, Dv, Dk].
    """
    batch, length, key_heads, key_dim = k.shape
    value_heads, value_dim = v.shape[-2:]
    out_type = q.dtype
    if value_heads != key_heads:
        # Each key head serves several value heads.
        q = mx.repeat(q, value_heads // key_heads, axis=2)
        k = mx.repeat(k, value_heads // key_heads, axis=2)

    # Work in float32 with the heads before the tokens: [B, H, T, ...].
    q, k, v = (x.astype(mx.float32).transpose(0, 2, 1, 3) for x in (q, k, v))
    beta, log_decay = (x.astype(mx.float32).transpose(0, 2, 1) for x in (beta, log_decay))

    # Pad with zeros to a whole number of chunks. A zero key, value and decay
    # of exp(0) = 1 leave the state unchanged.
    padding = (-length) % CHUNK_SIZE
    if padding:
        q, k, v = (mx.pad(x, [(0, 0), (0, 0), (0, padding), (0, 0)]) for x in (q, k, v))
        beta, log_decay = (mx.pad(x, [(0, 0), (0, 0), (0, padding)]) for x in (beta, log_decay))
    chunks = (length + padding) // CHUNK_SIZE

    v_beta = v * beta[..., None]
    k_beta = k * beta[..., None]
    # Add a chunk axis: [B, H, chunks, CHUNK_SIZE, D].
    q, k, k_beta, v_beta = (
        x.reshape(batch, value_heads, chunks, CHUNK_SIZE, x.shape[-1]) for x in (q, k, k_beta, v_beta)
    )
    log_decay = log_decay.reshape(batch, value_heads, chunks, CHUNK_SIZE)

    # cumulative[..., t] is the log of the total decay from the start of the chunk to token t.
    cumulative = mx.cumsum(log_decay, axis=-1)
    # between[..., i, j] is the decay from token j to token i, for j <= i, and 0 for j > i.
    difference = cumulative[..., :, None] - cumulative[..., None, :]
    lower = mx.tril(mx.ones((CHUNK_SIZE, CHUNK_SIZE), dtype=mx.bool_))
    between = mx.where(lower, mx.exp(mx.where(lower, difference, 0.0)), 0.0)

    key_products = k.swapaxes(-1, -2)
    system = (k_beta @ key_products) * between
    within_chunk = (q @ key_products) * between
    decayed_k_beta = k_beta * mx.exp(cumulative)[..., None]

    # Folding all delta rule updates of a chunk into one step needs the
    # solution of a triangular system. See the DeltaNet paper's "UT transform".
    inverse = invert_unit_lower(system)
    new_values = inverse @ v_beta
    keys_reading_old_state = inverse @ decayed_k_beta

    q = q * mx.exp(cumulative)[..., None]
    k = k * mx.exp(cumulative[..., -1:] - cumulative)[..., None]
    chunk_decay = mx.exp(cumulative[..., -1])[..., None, None]

    # The state here is [B, H, Dk, Dv], as in transformers.
    state = mx.zeros((batch, value_heads, key_dim, value_dim), dtype=mx.float32)
    outputs = []
    for index in range(chunks):
        corrected = new_values[:, :, index] - keys_reading_old_state[:, :, index] @ state
        outputs.append(q[:, :, index] @ state + within_chunk[:, :, index] @ corrected)
        state = state * chunk_decay[:, :, index] + k[:, :, index].swapaxes(-1, -2) @ corrected

    output = mx.concatenate(outputs, axis=2)[:, :, :length]
    return output.transpose(0, 2, 1, 3).astype(out_type), state.swapaxes(-1, -2)


def gated_delta_update(q, k, v, a, b, A_log, dt_bias, state=None, mask=None, *, use_kernel=True, **extra):
    """Stand-in for mlx-lm's function of the same name.

    mlx-lm passes use_kernel=False when the model is training. Only that
    case, with no earlier state and no padding mask, is computed in chunks.
    Everything else goes to mlx-lm's own function.
    """
    if use_kernel or state is not None or mask is not None or extra:
        return gated_delta.gated_delta_update(
            q, k, v, a, b, A_log, dt_bias, state, mask, use_kernel=use_kernel, **extra
        )
    log_decay = -mx.exp(A_log.astype(mx.float32)) * nn.softplus(a + dt_bias)
    return chunked_gated_delta(q, k, v, log_decay, mx.sigmoid(b))


def install():
    """Make mlx-lm's Qwen3.5 model use the chunked function when it trains."""
    qwen3_5.gated_delta_update = gated_delta_update
