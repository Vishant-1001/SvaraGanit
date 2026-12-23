"""v4 summary check: compares counts and cycle rank for a caller-supplied scene.

Two different circuits can share a cycle rank, so this check alone cannot prove a diagram right. `/api/v4` keeps its
published behaviour; v5 callers use `verify_scene_v5`, which never returns Tier 1. Full verification is in `diagrams/`.
"""

from __future__ import annotations

from collections import defaultdict, deque
from typing import Dict, List, Set, Tuple

from .models import MSEGScene, PixelTopologySummary, ProseGivens, VerificationTier


def _compute_graph_betti_and_components(scene: MSEGScene) -> Tuple[int, int, Dict[str, int]]:
    node_ids: Set[str] = {n.id for n in scene.nodes}
    adj: Dict[str, List[str]] = defaultdict(list)
    degrees: Dict[str, int] = {nid: 0 for nid in node_ids}
    pair_counts: Dict[Tuple[str, str], int] = defaultdict(int)

    for e in scene.edges:
        node_ids.add(e.u)
        node_ids.add(e.v)
        adj[e.u].append(e.v)
        adj[e.v].append(e.u)
        degrees[e.u] = degrees.get(e.u, 0) + 1
        degrees[e.v] = degrees.get(e.v, 0) + 1
        pair = tuple(sorted((e.u, e.v)))
        pair_counts[pair] += 1

    visited: Set[str] = set()
    components = 0
    for nid in node_ids:
        if nid not in visited:
            components += 1
            q = deque([nid])
            visited.add(nid)
            while q:
                cur = q.popleft()
                for nxt in adj[cur]:
                    if nxt not in visited:
                        visited.add(nxt)
                        q.append(nxt)

    v_count = len(node_ids)
    e_count = len(scene.edges)
    betti_1 = max(0, e_count - v_count + max(1, components))
    parallel_multi_edges = sum(1 for cnt in pair_counts.values() if cnt >= 2)
    return betti_1, parallel_multi_edges, degrees


def verify_scene_3way_concordance(
    prose: ProseGivens,
    pixel_summary: PixelTopologySummary,
    vlm_scene: MSEGScene,
) -> MSEGScene:
    """
    Verify diagram/table graph across Path A (Prose Givens), Path B (Pixel CCL Betti Invariants),
    and Path C (VLM Proposed Scene Graph).
    """
    reasons: List[str] = []

    # Tier-3 Hard Abstention on blurry / unreadable image or unsupported freeform scene
    if pixel_summary.image_sharpness_score < 0.45 or len(vlm_scene.nodes) == 0:
        vlm_scene.verification_tier = VerificationTier.TIER_3_ABSTAINED
        vlm_scene.discordance_reasons = ["BLURRY_OR_EMPTY_IMAGE_ABSTAIN"]
        return vlm_scene

    betti_vlm, parallel_pairs_vlm, degrees = _compute_graph_betti_and_components(vlm_scene)
    betti_pixel = pixel_summary.betti_cycle_rank

    # Domain 1: DC Series-Parallel Circuits (SINA DATE 2026 Concordance + Betti Cycle Rank)
    if vlm_scene.domain == "dc_circuit":
        # Check closed-circuit terminal validity (dangling wire -> hard Tier-3 abstain)
        dangling = [nid for nid, deg in degrees.items() if deg < 2]
        if dangling:
            vlm_scene.verification_tier = VerificationTier.TIER_3_ABSTAINED
            vlm_scene.discordance_reasons = [f"DANGLING_CIRCUIT_TERMINAL:{','.join(sorted(dangling))}"]
            return vlm_scene

        # Check positive physical component values
        for edge in vlm_scene.edges:
            if edge.kind in ("resistor", "battery") and (edge.numeric_value is None or edge.numeric_value <= 0):
                vlm_scene.verification_tier = VerificationTier.TIER_3_ABSTAINED
                vlm_scene.discordance_reasons = [f"NON_POSITIVE_COMPONENT:{edge.id}"]
                return vlm_scene

        # Path A <-> Path C symbol-value concordance
        vlm_symbols = {
            e.symbol: e.numeric_value
            for e in vlm_scene.edges
            if e.symbol is not None and e.numeric_value is not None
        }
        for sym, val in prose.symbols.items():
            if sym not in vlm_symbols:
                reasons.append(f"PROSE_SYMBOL_MISSING_IN_VLM:{sym}")
            elif abs(vlm_symbols[sym] - val) > 1e-6:
                reasons.append(f"PROSE_VALUE_MISMATCH:{sym}:{val}!={vlm_symbols[sym]}")

        # CRITICAL FIX over v3.0: Path B (Pixel Betti Rank) <-> Path C (VLM Betti Rank)
        # Pure series loop has Betti_1 = 1; adding a parallel branch raises Betti_1 >= 2!
        if betti_pixel != betti_vlm:
            reasons.append(f"TOPOLOGY_BETTI_DISCORDANCE:pixel_B1={betti_pixel}!=vlm_B1={betti_vlm}")

        if prose.expected_parallel_pairs != parallel_pairs_vlm:
            reasons.append(
                f"PARALLEL_BRANCH_DISCORDANCE:prose={prose.expected_parallel_pairs}!=vlm={parallel_pairs_vlm}"
            )

    # Domain 2: Planar Triangle / Polygon Geometry (BiNSGPS EMNLP 2026 Concordance)
    elif vlm_scene.domain == "planar_geometry":
        if betti_pixel != betti_vlm:
            reasons.append(f"GEOMETRY_CYCLE_DISCORDANCE:pixel_B1={betti_pixel}!=vlm_B1={betti_vlm}")
        # Triangle inequality check on numeric side lengths if all 3 sides present
        sides = [e.numeric_value for e in vlm_scene.edges if e.kind == "segment" and e.numeric_value is not None]
        if len(sides) == 3:
            s_sorted = sorted(sides)
            if s_sorted[0] + s_sorted[1] <= s_sorted[2]:
                vlm_scene.verification_tier = VerificationTier.TIER_3_ABSTAINED
                vlm_scene.discordance_reasons = ["TRIANGLE_INEQUALITY_VIOLATION"]
                return vlm_scene
        # Prose angle-sum invariant check
        angles = [val for k, val in prose.symbols.items() if k.startswith("angle_")]
        if prose.expected_angle_sum_deg and angles and len(angles) >= 3:
            if abs(sum(angles) - prose.expected_angle_sum_deg) > 1e-3:
                vlm_scene.verification_tier = VerificationTier.TIER_3_ABSTAINED
                vlm_scene.discordance_reasons = ["ANGLE_SUM_INVARIANT_VIOLATION"]
                return vlm_scene

    # Domain 3: Multi-Header Data Table
    elif vlm_scene.domain == "data_table":
        if pixel_summary.vertex_count != len(vlm_scene.nodes):
            reasons.append(
                f"TABLE_CELL_COUNT_DISCORDANCE:grid={pixel_summary.vertex_count}!=vlm={len(vlm_scene.nodes)}"
            )

    if not reasons:
        vlm_scene.verification_tier = VerificationTier.TIER_1_VERIFIED
        vlm_scene.discordance_reasons = []
    elif prose.symbols:
        # Iteration 2 Red-Team Fix: Prose givens verified, diagram branch discordant -> Disclosed Ambiguity (not silent lie!)
        vlm_scene.verification_tier = VerificationTier.TIER_2_DISCLOSED_AMBIGUITY
        vlm_scene.discordance_reasons = reasons
    else:
        vlm_scene.verification_tier = VerificationTier.TIER_3_ABSTAINED
        vlm_scene.discordance_reasons = reasons

    return vlm_scene


def verify_scene_v5(prose: ProseGivens, pixel_summary: PixelTopologySummary, vlm_scene: MSEGScene) -> MSEGScene:
    """Same checks, capped at Tier 2 because matching cycle ranks do not establish a matching graph."""
    out = verify_scene_3way_concordance(prose, pixel_summary, vlm_scene)
    if out.verification_tier == VerificationTier.TIER_1_VERIFIED:
        out.verification_tier = VerificationTier.TIER_2_DISCLOSED_AMBIGUITY
        out.discordance_reasons = ["CYCLE_RANK_IS_NOT_PROOF"]
    return out
