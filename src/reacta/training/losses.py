"""Training losses (paper Eq. 8).

L = L_PISA + beta * L_Enc + gamma * L_ACTR
L_PISA = lambda * BPR(m_{u,l}; s_{l+1} vs o_{l+1}) + (1 - lambda) * mean(1 - m_{u,l} . m_{s_{l+1}})
Sums in the paper are implemented as means over real (non-padding) slots.
Optional official extra PISA terms: lbda_pos * BPR(m_{s_{l+1}}) and lbda_ls * BPR(m_long).
"""
import torch

from reacta.models.user_embedding import bpr_loss, l2norm


def pisa_loss(model, out: dict, batch: dict, neg: torch.Tensor, lambda_task: float,
              lbda_pos: float = 0.0, lbda_ls: float = 0.0):
    E = model.E
    pos_ids = batch["pos"]
    mask = (pos_ids != 0).float()
    pos_e, neg_e = E[pos_ids], E[neg]
    m_u = out["user"]["m_u"]
    bpr = (1 - lbda_pos) * bpr_loss(m_u, pos_e, neg_e, mask)
    pos_sess = model.positive_sessions(batch)
    m_next = l2norm(pos_sess["m_s"])
    if lbda_pos > 0:
        bpr = bpr + lbda_pos * bpr_loss(m_next, pos_e, neg_e, mask)
    if lbda_ls > 0:
        bpr = bpr + lbda_ls * bpr_loss(out["user"]["m_long"], pos_e, neg_e, mask)
    tmask = mask.any(-1).float()
    regr = ((1 - (m_u * m_next).sum(-1)) * tmask).sum() / tmask.sum().clamp_min(1)
    total = lambda_task * bpr + (1 - lambda_task) * regr
    return total, {"bpr": bpr.item(), "regr": regr.item()}


def encoder_loss(model, batch: dict, neg: torch.Tensor):
    """L_Enc: f(a_v) closer to m_v than to m_v' (BPR)."""
    pos_ids = batch["pos"]
    mask = (pos_ids != 0).float()
    f_a = model.encode_audio(pos_ids)
    E = model.E
    diff = (f_a * E[pos_ids]).sum(-1) - (f_a * E[neg]).sum(-1)
    loss = torch.nn.functional.softplus(-diff)
    return (loss * mask).sum() / mask.sum().clamp_min(1)


def actr_loss(model, out: dict, batch: dict, mask_unseen: bool = False):
    """L_ACTR: squared error of g([f(a_v); m_{u,l}]) against (BL_v, SPR_v) of s_{l+1}."""
    pos_ids = batch["pos"]
    mask = (pos_ids != 0)
    if mask_unseen:
        mask = mask & (batch["tgt_bl"] > 0)
    mask = mask.float()
    pred = model.predict_actr(pos_ids, out["user"]["m_u"])
    target = torch.stack([batch["tgt_bl"], batch["tgt_spr"]], -1)
    err = ((pred - target) ** 2).sum(-1)
    return (err * mask).sum() / mask.sum().clamp_min(1)


def total_loss(model, out, batch, neg, tcfg, with_audio: bool):
    l_pisa, parts = pisa_loss(model, out, batch, neg, tcfg.lambda_task,
                              tcfg.get("lbda_pos", 0.0), tcfg.get("lbda_ls", 0.0))
    total = l_pisa
    parts["pisa"] = l_pisa.item()
    if with_audio:
        l_enc = encoder_loss(model, batch, neg)
        l_actr = actr_loss(model, out, batch, tcfg.get("actr_mask_unseen", False))
        total = total + tcfg.beta_enc * l_enc + tcfg.gamma_actr * l_actr
        parts.update({"enc": l_enc.item(), "actr": l_actr.item()})
    parts["total"] = total.item()
    return total, parts
