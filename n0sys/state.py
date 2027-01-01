"""Content keys for read-only adjudication under a fixed verifier policy.

Use one cache namespace per adjudicator version and certificate verifier
(including verifier availability). The graph alone cannot represent changes
in external policy. Callers must serialize appends with lookup and evaluation.
"""

from .adjudicate import _Evaluation
from .schema import (
    CONFLICT_KINDS,
    PROOF_DEPENDENCY_KINDS,
    GraphInvariantError,
    canonical_json,
    sha256_hex,
)


def _node_state_hash_on_snapshot(snapshot, node_id):
    """Digest the promotion-aware proof closure and full conflict context."""
    evaluation = _Evaluation(snapshot)
    proof = evaluation.closure(node_id)
    if proof.problems:
        raise GraphInvariantError("incomplete_closure", "cannot cache a broken proof")

    roots = set(proof.node_ids)
    edges = set(proof.edge_ids)
    tracked_nodes = set(roots)
    tracked_keys = {evaluation.claim_key(snapshot._nodes[ref]) for ref in tracked_nodes}

    for edge in snapshot._edges.values():
        if edge.edge_kind in PROOF_DEPENDENCY_KINDS:
            if edge.src_id in roots or edge.dst_id in roots:
                edges.add(edge.edge_id)
        elif edge.edge_kind == "transfers_to" and edge.dst_id == node_id:
            edges.add(edge.edge_id)

    while True:
        before_nodes = len(tracked_nodes)
        before_edges = len(edges)
        for edge in snapshot._edges.values():
            if edge.edge_kind not in CONFLICT_KINDS:
                continue
            dst_node = snapshot._nodes[edge.dst_id]
            hits = (
                edge.dst_id in tracked_nodes
                or (
                    edge.edge_kind == "refutes"
                    and evaluation.claim_key(dst_node) in tracked_keys
                )
            )
            if not hits:
                continue
            edges.add(edge.edge_id)
            tracked_nodes.add(edge.dst_id)
            tracked_keys.add(evaluation.claim_key(dst_node))
            tracked_nodes.add(edge.src_id)
            tracked_keys.add(evaluation.claim_key(snapshot._nodes[edge.src_id]))
            attacker_closure = evaluation.closure(edge.src_id)
            edges.update(attacker_closure.edge_ids)
            for ref in attacker_closure.node_ids:
                if ref not in tracked_nodes:
                    tracked_nodes.add(ref)
                    tracked_keys.add(evaluation.claim_key(snapshot._nodes[ref]))
        if len(tracked_nodes) == before_nodes and len(edges) == before_edges:
            break

    records = [snapshot.verify_edge(key) for key in sorted(edges)]
    nodes = set(tracked_nodes)
    for edge in records:
        nodes.add(edge.src_id)
        nodes.add(edge.dst_id)
    return sha256_hex(canonical_json({
        "format": "adjudication-node-v2",
        "root": node_id,
        "proof": sorted(roots),
        "nodes": [snapshot.verify_node(key).to_dict() for key in sorted(nodes)],
        "edges": [edge.to_dict() for edge in records],
    }))


def adjudication_state_hash(graph, node_id):
    """Digest the promotion-aware proof closure and its live adjudication context.

    Follows proof edges, promotion references, parallel proof edges on proof
    roots, incoming transfer proposals, canonical claim-identity refutations,
    and transitive attacker proof closures. Unrelated graph appends do not
    change this key.
    """
    snapshot = graph._snapshot()
    digest = _node_state_hash_on_snapshot(snapshot, node_id)
    graph._check_snapshot(snapshot)
    return digest


def adjudication_transfer_state_hash(graph, edge_id):
    """Bind the recorded transfer proposal and live state of both endpoints."""
    snapshot = graph._snapshot()
    edge = snapshot.verify_edge(edge_id)
    if edge.edge_kind != "transfers_to":
        raise GraphInvariantError("invalid_edge_kind", "expected a transfer proposal")
    digest = sha256_hex(canonical_json({
        "format": "adjudication-transfer-v2",
        "proposal": edge.to_dict(),
        "source": _node_state_hash_on_snapshot(snapshot, edge.src_id),
        "target": _node_state_hash_on_snapshot(snapshot, edge.dst_id),
    }))
    graph._check_snapshot(snapshot)
    return digest
