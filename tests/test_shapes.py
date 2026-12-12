"""Tensor shapes of every module on a tiny random setup (CPU)."""
import torch

from reacta.config import Config
from reacta.models.actr_predictor import ActrPredictor
from reacta.models.audio_encoder import AudioEncoder
from reacta.models.reacta import REACTA
from reacta.models.session_embedding import SessionEmbedding
from reacta.models.user_embedding import UserEmbedding
from reacta.training.losses import total_loss

B, T, K, F, N, D, DA = 3, 30, 10, 20, 50, 16, 24

CFG = Config({"d": D, "seq_len": T, "session_len": K, "num_blocks": 2, "num_heads": 2,
              "dropout": 0.0, "input_scale": True, "alpha": 0.5, "bl_log": True,
              "flatten_actr": 0.5, "actr_init": 0.1, "num_favs": F, "skip_connection": True,
              "audio_hidden": [32, 16], "actr_hidden": [32, 8], "score_mode": "paper"})


def _batch():
    g = torch.Generator().manual_seed(0)
    ids = lambda *s: torch.randint(1, N + 1, s, generator=g)  # noqa: E731
    seq_in = ids(B, T, K)
    seq_in[:, :, -2:] = 0
    return {
        "users": torch.arange(B), "seq_in": seq_in,
        "prev_in": torch.cat([seq_in[:, :1], seq_in[:, :-1]], 1),
        "in_bl": torch.rand(B, T, K), "in_spr": torch.rand(B, T, K),
        "fav_ids": ids(B, T, F), "fav_bl": torch.rand(B, T, F),
        "pos": ids(B, T, K), "pos_bl": torch.rand(B, T, K), "pos_spr": torch.rand(B, T, K),
        "tgt_bl": torch.rand(B, T, K), "tgt_spr": torch.rand(B, T, K),
    }


def _model():
    torch.manual_seed(0)
    svd = torch.nn.functional.normalize(torch.randn(N + 1, D), dim=-1)
    svd[0] = 0
    audio = torch.randn(N + 1, DA)
    audio[0] = 0
    return REACTA(svd, audio, CFG)


def test_session_embedding_shapes_and_weights_sum_to_one():
    E = torch.randn(N + 1, D)
    b = _batch()
    out = SessionEmbedding()(E, b["seq_in"], b["prev_in"], b["in_bl"], b["in_spr"])
    assert out["m_s"].shape == (B, T, D)
    assert out["w"].shape == (B, T, K)
    assert torch.allclose(out["w"].sum(-1), torch.ones(B, T), atol=1e-5)
    assert torch.all(out["w"][..., -2:] == 0)   # padding gets no weight


def test_user_embedding_shapes():
    ue = UserEmbedding(D, T, 2, 2)
    out = ue(torch.randn(B, T, D), torch.ones(B, T), torch.randn(B, T, F, D), torch.rand(B, T, F))
    assert out["m_u"].shape == (B, T, D)
    assert out["beta"].shape == (B, T)
    assert len(out["attention"]) == 2 and out["attention"][0].shape == (B, 2, T, T)
    # causal: no attention to later sessions
    att = out["attention"][0]
    assert torch.all(att.triu(1) == 0)
    assert torch.allclose(out["m_u"].norm(dim=-1), torch.ones(B, T), atol=1e-4)


def test_audio_encoder_and_predictor_shapes():
    f = AudioEncoder(DA, [32, 16], D)
    g = ActrPredictor(D, [32, 8])
    fa = f(torch.randn(B, T, K, DA))
    assert fa.shape == (B, T, K, D)
    pred = g(fa, torch.randn(B, T, 1, D))
    assert pred.shape == (B, T, K, 2) and torch.all(pred >= 0)
    cat = g.catalogue(torch.randn(N, D), torch.randn(B, D))
    assert cat.shape == (B, N, 2)


def test_catalogue_matches_pointwise_predictor():
    g = ActrPredictor(D, [32, 8])
    f_all, m_u = torch.randn(N, D), torch.randn(B, D)
    cat = g.catalogue(f_all, m_u, chunk=2)
    point = g(f_all[None].expand(B, -1, -1), m_u[:, None])
    assert torch.allclose(cat, point, atol=1e-5)


def test_reacta_forward_loss_and_scores():
    model = _model()
    b = _batch()
    out = model.encode(b)
    neg = torch.randint(1, N + 1, (B, T, K))
    tcfg = Config({"lambda_task": 0.9, "beta_enc": 0.6, "gamma_actr": 1.0, "lbda_pos": 0.9,
                   "lbda_ls": 0.4, "actr_mask_unseen": False})
    loss, parts = total_loss(model, out, b, neg, tcfg, with_audio=True)
    loss.backward()
    assert loss.ndim == 0 and set(parts) >= {"pisa", "enc", "actr", "total"}
    ctx = {"bl": torch.rand(B, N + 1), "spr": torch.rand(B, N + 1),
           "seen": torch.rand(B, N + 1) > 0.5}
    with torch.no_grad():
        s, parts = model.score(out, ctx, return_parts=True)
        both = model.score_all_modes(out, ctx)
    assert s.shape == (B, N + 1)
    assert torch.allclose(both["paper"], s, atol=1e-5)
    # seen tracks use the real ACT-R values, unseen tracks the predicted ones
    seen = ctx["seen"]
    assert torch.allclose(parts["bl"][seen], ctx["bl"][seen])
    assert torch.allclose(parts["bl"][~seen], parts["bl_hat"][~seen])
