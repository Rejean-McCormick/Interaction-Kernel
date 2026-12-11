"""Opt-in draft contract checks. No identity, authority or receipt authenticity is asserted."""
from pathlib import Path
from .errors import IKError
from .profile_registry import ProfileRegistry
from .validator import ContractValidator
from .fingerprint import request_fingerprint

VERSION = "1.0.0-draft.1"
EFFECTS = {
    "katalyse.context.intake": "cycle_intake_registered",
    "katalyse.return.submit": "proposal_registered",
    "katalyse.feedback.submit": "feedback_registered",
}

def require(condition, message):
    if not condition:
        raise IKError("IK_INVALID_ENVELOPE", message)

class KatalyseDraftValidator(ContractValidator):
    """Explicit reference/TCK mode; does not alter the default active registry."""
    def __init__(self, contracts_root):
        root = Path(contracts_root)
        registry = ProfileRegistry()
        for name in EFFECTS:
            registry.register_directory(root/"profiles"/"konnaxion-katalyse"/name/VERSION)
        super().__init__(root, registry)

    def validate_envelope(self, envelope):
        super().validate_envelope(envelope)
        scope = envelope["data"]["scope"]
        require(envelope["subject"] == {"type":"konnaxion.project","id":scope["project_id"]}, "Project subject does not match payload scope")
        owner = envelope["source"] if envelope["source"]["system"] == "konnaxion" else envelope["target"]
        require(owner.get("world")==scope["world"] and owner.get("release")==str(scope["release_id"]), "Konnaxion endpoint scope mismatch")
        require(bool(envelope.get("correlation_id")), "Correlation required")
        require(bool(envelope["authority"].get("claims")) and all(x.strip() for x in envelope["authority"]["claims"]), "Resolvable owner authority reference required")
        # Authorization must still resolve the claims, tenant, World/Release,
        # project membership, revocation and immutable references at the owner.

    def validate_bound_receipt(self, envelope, receipt):
        """Structural binding only; verify authenticated issuer separately."""
        self.validate_envelope(envelope)
        self.validate_receipt(receipt)
        require(receipt["interaction_id"]==envelope["id"] and receipt.get("correlation_id")==envelope["correlation_id"], "Receipt interaction mismatch")
        require(receipt["source"]==envelope["target"] and receipt.get("target")==envelope["source"], "Receipt endpoint mismatch")
        d=receipt["data"]
        require(set(d)=={"scope","request_fingerprint","phase","effect","owner_record_ref"}, "Unexpected receipt data")
        require(d["scope"]==envelope["data"]["scope"] and d["request_fingerprint"]==request_fingerprint(envelope), "Receipt fingerprint or scope mismatch")
        status=receipt["status"]
        require(d["phase"] in ("acceptance","final"), "Unknown phase")
        if status=="succeeded":
            require(d["phase"]=="final" and d["effect"]==EFFECTS[envelope["profile"]["id"]] and isinstance(d["owner_record_ref"],str) and 0<len(d["owner_record_ref"])<=200, "Invalid final effect")
        else:
            require(d["effect"]=="none" and d["owner_record_ref"] is None, "Non-success may not claim an effect")
            if status=="accepted":
                require(d["phase"]=="acceptance", "Acceptance is not execution")
        return None
