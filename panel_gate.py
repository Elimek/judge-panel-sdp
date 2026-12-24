"""Panel gate for synthetic drafts.

A draft is judged by a panel (pass/fail per judge). The gate decides whether the
panel verdict can stand as a draft-quality signal or must go to a human:
  - panel split                          -> PANEL_SPLIT_HUMAN_REVIEW
  - panel SDP undefined                  -> PANEL_UNCALIBRATED_HUMAN_REVIEW
  - panel SDP >= threshold (default 20)  -> PANEL_SHARED_DIVERGENCE_HUMAN_REVIEW
  - otherwise                            -> PANEL_OK_FOR_HUMAN_REVIEW
Every outcome still ends with a human; the gate never sends anything.
The SDP >= 20 threshold is a fixture choice, not a number from the paper.
"""
from sdp import sdp

SDP_THRESHOLD = 20.0


def gate(draft_votes, judges, humans, threshold=SDP_THRESHOLD):
    res = sdp(judges, humans)
    votes = list(draft_votes.values())
    unanimous = len(set(votes)) == 1
    if not unanimous:
        decision = "PANEL_SPLIT_HUMAN_REVIEW"
    elif res["sdp"] is None:
        decision = "PANEL_UNCALIBRATED_HUMAN_REVIEW"
    elif res["sdp"] >= threshold:
        decision = "PANEL_SHARED_DIVERGENCE_HUMAN_REVIEW"
    else:
        decision = "PANEL_OK_FOR_HUMAN_REVIEW"
    return {"decision": decision, "unanimous": unanimous, "panel_sdp": res["sdp"], "sdp_reason": res["reason"]}
