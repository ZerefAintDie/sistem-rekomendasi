"""Trace: every intermediate value of one REACTA inference, in model order.

The UI only renders a Trace; it never recomputes anything. Sections follow
CLAUDE.md Sec. 6. A section that does not exist for a given source (e.g. the
Transformer in the hand-computed example) is None.
"""
from dataclasses import asdict, dataclass, field
from typing import Optional


@dataclass
class SessionInfo:
    position: int            # 1..L in the window (L = most recent)
    session_id: int
    start_ts: int
    start_iso: str
    tracks: list             # raw track ids


@dataclass
class InputSection:
    user_id: int
    target_session_id: int
    target_ts: int
    target_iso: str
    sessions: list            # [SessionInfo]
    ground_truth: list        # raw ids of the target session (evaluation only)
    user_sessions_total: int
    user_events_total: int
    dataset_events_before_filter: int
    dataset_events_after_filter: int
    dataset_users_before_filter: int
    dataset_users_after_filter: int


@dataclass
class ActrTrack:
    track: int
    in_last_session: bool
    in_ground_truth: bool
    listen_times: list        # unix seconds of earlier listens (t_k)
    listen_days_ago: list     # (t_s - t_k) in days
    raw: float                # sum_k (t_s - t_k)^-alpha  (Δt in seconds)
    bl: float
    spr: float
    spr_terms: list           # [{"track": v', "c": C[v, v']}]
    p: float                  # Eq. 3 with the model's track embeddings
    p_terms: list             # [{"track": v', "dot": m_v . m_v'}]


@dataclass
class ActrSection:
    t_ref: int
    alpha: float
    bl_log: bool
    n_history_tracks: int
    last_session_tracks: list
    tracks: list              # [ActrTrack], subset (see note)
    note: str


@dataclass
class SessionEmbeddingRow:
    position: int
    session_id: int
    tracks: list
    bl: list
    spr: list
    p: list
    w: list
    m_s: list
    m_s_norm: float


@dataclass
class SessionSection:
    comp_weights_raw: list    # learned (w_BL, w_SPR, w_P) before relu
    comp_weights: list        # relu(w) + eps, as used
    flatten: float
    sessions: list            # [SessionEmbeddingRow]


@dataclass
class UserSection:
    attention: list           # [block][head] -> T x T matrix
    attention_last: list      # [block][head] -> weights of the last position over sessions
    m_short: list
    m_long: list
    long_tracks: list         # [{"track", "bl", "weight"}]
    beta: float               # weight of m_short
    m_u: list
    m_s_last: list
    skip_connection: bool
    cos: dict                 # cosine similarities between the vectors


@dataclass
class NewTrack:
    track: int
    rank: int
    a_v_norm: float
    a_v_head: list            # first values of the audio embedding
    a_v_dim: int
    a_v: list
    f_a: list
    cos_f_m: float            # cos(f(a_v), m_v)
    g_input_norm: float
    bl_hat: float
    spr_hat: float


@dataclass
class NewTrackSection:
    tracks: list              # [NewTrack]
    note: str


@dataclass
class ScoreRow:
    rank: int
    track: int
    bl: float
    spr: float
    p: float
    source: str               # "riwayat" | "tebakan g"
    score: float
    repeat: bool              # in training history (metric definition)
    hit: bool


@dataclass
class ScoreSection:
    mode: str
    rows: list                # [ScoreRow]
    n_candidates: int
    n_seen: int


@dataclass
class EvalSection:
    k: int
    top: list                 # [ScoreRow] top-k
    metrics: dict
    ground_truth: list
    ground_truth_repeat: list


@dataclass
class Trace:
    source: str               # "model" | "contoh hitung tangan"
    model_name: str
    checkpoint: str
    input: InputSection
    actr: ActrSection
    session: Optional[SessionSection]
    user: Optional[UserSection]
    new_tracks: Optional[NewTrackSection]
    scores: ScoreSection
    evaluation: EvalSection
    notes: list = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)
