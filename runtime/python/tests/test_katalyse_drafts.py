import copy, unittest
from _paths import CONTRACTS
from interaction_kernel.katalyse_profiles import KatalyseDraftValidator, EFFECTS, VERSION
from interaction_kernel import ContractValidator, IKError, request_fingerprint
from interaction_kernel.admission import AdmissionPipeline
from test_admission import Authn, Authz, Store

D="sha256:"+"1"*64
S={"universe":"fakeplant","world":"fixture-world","release_id":132,"project_id":"4"}
def envelope(name):
    source,target=("katalyse","konnaxion") if name=="katalyse.return.submit" else ("konnaxion","katalyse")
    kinds={"katalyse.context.intake":"project-work-mandate","katalyse.return.submit":"project-return-mandate","katalyse.feedback.submit":"project-feedback-mandate"}
    data={**{"scope":copy.deepcopy(S),"context_digest":D},**{
        "katalyse.context.intake":{"context_ref":"ctx:4","intention_ref":"intent:4","intention_digest":D},
        "katalyse.return.submit":{"workspace_ref":"workspace:1","cycle_ref":"cycle:1","proposal_ref":"proposal:1","projection_digest":D,"review_ref":"review:1","destination":"konstruct"},
        "katalyse.feedback.submit":{"proposal_interaction_id":"interaction:1","proposal_fingerprint":D,"projection_digest":D,"destination":"konstruct","decision_ref":"decision:1","decision_digest":D,"decision":"accepted","owner_receipt_ref":"receipt:1"},
    }[name]}
    def endpoint(system):return {"system":system,**({"world":S["world"],"release":"132"} if system=="konnaxion" else {})}
    return {"specversion":"ik/1.1","id":"interaction:"+name,"class":"command","time":"2026-12-11T00:00:00Z","profile":{"id":name,"version":VERSION},"source":endpoint(source),"target":endpoint(target),"subject":{"type":"konnaxion.project","id":"4"},"correlation_id":"cycle:1","idempotency_key":"key:1","authority":{"kind":kinds[name],"claims":["mandate:1"]},"data":data}

class TestKatalyse(unittest.TestCase):
    def setUp(self):self.v=KatalyseDraftValidator(CONTRACTS)
    def test_three_drafts_explicit_only(self):
        for name in EFFECTS:
            e=envelope(name);self.v.validate_envelope(e)
            with self.assertRaises(IKError):ContractValidator(CONTRACTS).validate_envelope(e)
    def test_negative(self):
        for name in EFFECTS:
            for f in [lambda e:e.pop("authority"),lambda e:e.pop("idempotency_key"),lambda e:e["subject"].update(id="5"),lambda e:e["data"].update(context_digest="bad"),lambda e:e["data"].update(owner_acceptance=True),lambda e:e["authority"].update(claims=[]),lambda e:e["source"].update(system="orgo")]:
                e=envelope(name);f(e)
                with self.assertRaises(IKError):self.v.validate_envelope(e)
    def test_replay_and_revocation(self):
        class Gate(Authz):
            revoked=False
            def authorize(self,p,e):
                if self.revoked:raise IKError("IK_UNAUTHORIZED","revoked fixture authority")
        gate=Gate();pipe=AdmissionPipeline(self.v,Authn(),gate,Store())
        e=envelope("katalyse.return.submit")
        self.assertFalse(pipe.admit(e,{}).replay);self.assertTrue(pipe.admit(e,{}).replay)
        other=copy.deepcopy(e);other["data"]["destination"]="stockage"
        with self.assertRaisesRegex(IKError,"IK_IDEMPOTENCY_CONFLICT"):pipe.admit(other,{})
        gate.revoked=True
        with self.assertRaisesRegex(IKError,"IK_UNAUTHORIZED"):pipe.admit(e,{})
    def test_bound_receipts(self):
        for name,effect in EFFECTS.items():
            e=envelope(name)
            r={"specversion":"ik/1.1","record_type":"receipt","id":"receipt:1","time":e["time"],"interaction_id":e["id"],"source":e["target"],"target":e["source"],"correlation_id":e["correlation_id"],"status":"succeeded","retryable":False,"data":{"scope":S,"request_fingerprint":request_fingerprint(e),"phase":"final","effect":effect,"owner_record_ref":"owner:record:1"}}
            self.v.validate_bound_receipt(e,r)
            bad=copy.deepcopy(r);bad["data"]["effect"]="owner_accepted"
            with self.assertRaises(IKError):self.v.validate_bound_receipt(e,bad)
            bad=copy.deepcopy(r);bad["data"]["request_fingerprint"]=D
            with self.assertRaises(IKError):self.v.validate_bound_receipt(e,bad)
            accept=copy.deepcopy(r);accept["status"]="accepted";accept["data"].update(phase="acceptance",effect="none",owner_record_ref=None)
            self.v.validate_bound_receipt(e,accept)
