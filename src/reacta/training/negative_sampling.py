"""Negative sampling for the next-session tracks (paper Sec. 4.3.1).

U: uniform over the catalogue. P: proportional to popularity^alpha (official
neg_alpha). Training negatives exclude every track of the user's training
history (official train sampler); validation negatives exclude the tracks of the
next session (official valid sampler).
"""
import numpy as np
import torch


class NegativeSampler:
    def __init__(self, n_items: int, train_ptr: np.ndarray, train_tracks: np.ndarray,
                 probs: np.ndarray | None, device, max_rounds: int = 100):
        """probs: [N+1] sampling distribution (index 0 = pad, prob 0) or None for uniform."""
        self.n, self.device, self.max_rounds = n_items, device, max_rounds
        users = np.repeat(np.arange(len(train_ptr) - 1), np.diff(train_ptr))
        keys = users.astype(np.int64) * (n_items + 1) + train_tracks.astype(np.int64)
        self.keys = torch.as_tensor(np.sort(keys), device=device)
        self.probs = None if probs is None else torch.as_tensor(probs, device=device, dtype=torch.float)

    def _draw(self, n: int, gen) -> torch.Tensor:
        if self.probs is None:
            return torch.randint(1, self.n + 1, (n,), device=self.device, generator=gen)
        return torch.multinomial(self.probs, n, replacement=True, generator=gen)

    def _in_history(self, users: torch.Tensor, items: torch.Tensor) -> torch.Tensor:
        q = users * (self.n + 1) + items
        pos = torch.searchsorted(self.keys, q).clamp_max(self.keys.numel() - 1)
        return self.keys[pos] == q

    def sample(self, users: torch.Tensor, shape: tuple, gen=None,
               exclude: torch.Tensor | None = None) -> torch.Tensor:
        """users [B]; returns [B, *shape] ids.

        exclude=None: avoid the user's training tracks. Otherwise avoid the ids in
        `exclude` [B, M] (the next-session tracks, for validation).
        """
        B = users.shape[0]
        n_per = int(np.prod(shape))
        u = users[:, None].expand(B, n_per).reshape(-1)
        out = self._draw(B * n_per, gen)
        excl = None if exclude is None else exclude[:, None, :].expand(B, n_per, -1).reshape(B * n_per, -1)
        for _ in range(self.max_rounds):
            bad = (excl == out[:, None]).any(-1) if excl is not None else self._in_history(u, out)
            if not bad.any():
                break
            out[bad] = self._draw(int(bad.sum()), gen)
        return out.view(B, *shape)
