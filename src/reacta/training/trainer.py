"""Training loops.

Sequence models (PISA, REACTA): Adam (beta2 0.98, official), shuffled training
windows, fresh negatives every batch, validation loss after every epoch on a
fixed subset of validation users; the checkpoint with the lowest validation loss
is kept (official trainer) and training stops after `patience` epochs without
improvement (official epoch_tolerate).

ACT-R-BPR: BPR-MF on (user, training track) pairs; the epoch with the best
validation NDCG of the BPR scores is kept (official trainer for actr_bpr).
"""
import copy
import time

import numpy as np
import torch

from reacta.data.popularity import negative_probs
from reacta.data.torch_dataset import WindowBatcher, iterate
from reacta.evaluation.evaluate import run_evaluation
from reacta.models.baselines.actr_bpr import BPRMF
from reacta.models.pisa import PISA
from reacta.models.reacta import REACTA
from reacta.training.losses import total_loss
from reacta.training.negative_sampling import NegativeSampler


def pick_device(name: str = "auto") -> str:
    if name == "auto":
        return "cuda" if torch.cuda.is_available() else "cpu"
    return name


def padded_tensor(x: np.ndarray, device) -> torch.Tensor:
    t = torch.zeros((x.shape[0] + 1, x.shape[1]), dtype=torch.float32)
    t[1:] = torch.as_tensor(x)
    return t.to(device)


def build_model(kind: str, bundle, mcfg, device):
    svd = padded_tensor(bundle.embeddings["svd"], device)
    if kind == "pisa":
        return PISA(svd, mcfg).to(device)
    if kind == "reacta":
        return REACTA(svd, padded_tensor(bundle.embeddings["audio"], device), mcfg).to(device)
    raise ValueError(kind)


def make_sampler(bundle, variant: str, alpha: float, device) -> NegativeSampler:
    probs = None
    if variant.upper() == "P":
        probs = negative_probs(bundle.popularity["popularity"], alpha)
    return NegativeSampler(bundle.n_items, bundle.popularity["train_ptr"],
                           bundle.popularity["train_tracks"], probs, device)


def validation_users(bundle, n: int, seed: int = 0) -> np.ndarray:
    users = np.unique(bundle.samples["valid_user"])
    if n and n < len(users):
        users = np.sort(np.random.RandomState(seed).choice(users, n, replace=False))
    return users


def seq_score_fn(model, batcher, lbda_ls=0.0, gamma=1.0, mode=None):
    def fn(ends, users, ctx):
        batch = batcher.build(ends, users, with_targets=False)
        out = model.encode(batch)
        if isinstance(model, REACTA):
            return model.score(out, ctx, lbda_ls=lbda_ls, gamma=gamma, mode=mode)
        return model.score(out, ctx, lbda_ls=lbda_ls)
    return fn


def needs_actr_context(model, mode=None) -> bool:
    return isinstance(model, REACTA) and (mode or model.score_mode) == "paper"


def train_sequence_model(kind: str, variant: str, bundle, mcfg, tcfg, seed: int, device,
                         log, max_epochs: int | None = None, actr=None, eval_every=None):
    torch.manual_seed(seed)
    rng = np.random.RandomState(seed)
    gen = torch.Generator(device=device).manual_seed(seed)
    model = build_model(kind, bundle, mcfg, device)
    with_audio = kind == "reacta"
    alpha = tcfg.neg_alpha[kind]
    sampler = make_sampler(bundle, variant, alpha, device)
    batcher = WindowBatcher(bundle, mcfg.seq_len, device)
    opt = torch.optim.Adam(model.parameters(), lr=tcfg.lr, betas=(0.9, tcfg.adam_beta2))
    tr_e, tr_u = bundle.samples["train_end"], bundle.samples["train_user"]
    vusers = validation_users(bundle, tcfg.n_valid_users)
    vmask = np.isin(bundle.samples["valid_user"], vusers)
    va_e, va_u = bundle.samples["valid_end"][vmask], bundle.samples["valid_user"][vmask]
    max_epochs = max_epochs or tcfg.max_epochs
    eval_every = tcfg.eval_every if eval_every is None else eval_every
    best = {"loss": float("inf"), "epoch": -1, "state": None}
    history, bad = [], 0
    K = mcfg.session_len
    for ep in range(max_epochs):
        t0 = time.time()
        model.train()
        tr_parts = []
        for e, u in iterate(tr_e, tr_u, tcfg.batch_size, rng):
            batch = batcher.build(e, u)
            neg = sampler.sample(batch["users"], (mcfg.seq_len, K), gen)
            out = model.encode(batch)
            loss, parts = total_loss(model, out, batch, neg, tcfg, with_audio)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            tr_parts.append(parts)
        model.eval()
        vgen = torch.Generator(device=device).manual_seed(12345)
        v_parts = []
        with torch.no_grad():
            for e, u in iterate(va_e, va_u, tcfg.batch_size):
                batch = batcher.build(e, u)
                neg = sampler.sample(batch["users"], (mcfg.seq_len, K), vgen,
                                     exclude=batch["pos"].reshape(len(e), -1))
                out = model.encode(batch)
                _, parts = total_loss(model, out, batch, neg, tcfg, with_audio)
                v_parts.append(parts)
        tr = {k: float(np.mean([p[k] for p in tr_parts])) for k in tr_parts[0]}
        va = {k: float(np.mean([p[k] for p in v_parts])) for k in v_parts[0]}
        rec = {"epoch": ep, "train": tr, "valid": va, "seconds": round(time.time() - t0, 1)}
        if va["total"] < best["loss"]:
            best = {"loss": va["total"], "epoch": ep,
                    "state": copy.deepcopy({k: v.detach().cpu() for k, v in model.state_dict().items()})}
            bad = 0
        else:
            bad += 1
        if eval_every and (ep + 1) % eval_every == 0:
            ctx_actr = actr if needs_actr_context(model) else None
            m, _ = run_evaluation(seq_score_fn(model, batcher, tcfg.lbda_ls, tcfg.gamma_actr), bundle,
                                  "valid", tcfg.top_k, user_subset=vusers, actr=ctx_actr)
            rec["valid_metrics"] = m
        history.append(rec)
        msg = f"ep {ep} train {tr['total']:.4f} valid {va['total']:.4f} ({rec['seconds']}s)"
        if "valid_metrics" in rec:
            vm = rec["valid_metrics"]
            msg += f" | val NDCG {vm['ndcg']:.2f} NDCG_Exp {vm['ndcg_exp']:.2f} RepBias {vm['rep_bias']:.2f}"
        log.info(msg)
        if bad >= tcfg.patience:
            log.info(f"early stop at epoch {ep}; best epoch {best['epoch']}")
            break
    model.load_state_dict(best["state"])
    model.eval()
    return model, {"best_epoch": best["epoch"], "best_valid_loss": best["loss"], "history": history}


def train_bpr(bundle, tcfg, seed: int, device, log, actr=None):
    torch.manual_seed(seed)
    rng = np.random.RandomState(seed)
    gen = torch.Generator(device=device).manual_seed(seed)
    svd = padded_tensor(bundle.embeddings["svd"], device)
    n_users = len(bundle.sessions["user_ids"])
    model = BPRMF(n_users, svd).to(device)
    sampler = make_sampler(bundle, "U", 1.0, device)
    p, t = bundle.popularity["train_ptr"], bundle.popularity["train_tracks"]
    pair_u = np.repeat(np.arange(n_users), np.diff(p))
    pair_i = t.astype(np.int64)
    opt = torch.optim.Adam(model.parameters(), lr=tcfg.bpr.lr)
    vusers = validation_users(bundle, tcfg.n_valid_users)
    best = {"ndcg": -1.0, "epoch": -1, "state": None}
    history, bad = [], 0
    for ep in range(tcfg.bpr.max_epochs):
        t0 = time.time()
        model.train()
        idx = rng.permutation(len(pair_u))
        losses = []
        for s in range(0, len(idx), tcfg.bpr.batch_size):
            j = idx[s:s + tcfg.bpr.batch_size]
            users = torch.as_tensor(pair_u[j], device=device)
            pos = torch.as_tensor(pair_i[j], device=device)
            neg = sampler.sample(users, (1,), gen).squeeze(1)
            loss = model.loss(users, pos, neg)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            losses.append(float(loss))
        model.eval()
        m, _ = run_evaluation(lambda e, u, ctx: model.user_scores(torch.as_tensor(u, device=device)),
                              bundle, "valid", tcfg.top_k, user_subset=vusers)
        rec = {"epoch": ep, "train_loss": float(np.mean(losses)), "valid_metrics": m,
               "seconds": round(time.time() - t0, 1)}
        history.append(rec)
        log.info(f"BPR ep {ep} loss {rec['train_loss']:.4f} val NDCG {m['ndcg']:.2f} ({rec['seconds']}s)")
        if m["ndcg"] > best["ndcg"]:
            best = {"ndcg": m["ndcg"], "epoch": ep,
                    "state": copy.deepcopy({k: v.detach().cpu() for k, v in model.state_dict().items()})}
            bad = 0
        else:
            bad += 1
            if bad >= tcfg.bpr.patience:
                break
    model.load_state_dict(best["state"])
    model.eval()
    return model, {"best_epoch": best["epoch"], "best_valid_ndcg": best["ndcg"], "history": history}
