; A grant is usable if every grant on its path is live.
; Does checking that rule after one withdrawal give the same answer
; as disabling the paths that contain the withdrawn grant?
; Mathematical cases only. Expected output: sat, unsat, unsat, unsat.
(set-logic QF_UF)
(declare-const liveHere Bool)
(declare-const revokeHere Bool)
(declare-const parentBefore Bool)
(declare-const parentContainsTarget Bool)
(declare-const parentAfter Bool)
(define-fun hereAfter () Bool (and liveHere (not revokeHere)))
(define-fun before () Bool (and liveHere parentBefore))
(define-fun containsTarget () Bool (or revokeHere parentContainsTarget))
(define-fun recursiveAnswer () Bool (and hereAfter parentAfter))
(define-fun pathAnswer () Bool (and before (not containsTarget)))

; 1. Satisfiability control. A live child may still depend on a stopped parent.
(push)
(assert (and liveHere (not revokeHere) parentBefore parentContainsTarget (not parentAfter)))
(check-sat)
(pop)

; 2. Root case. An empty parent path always allows and contains no target.
(push)
(assert (and parentBefore parentAfter (not parentContainsTarget)))
(assert (distinct recursiveAnswer pathAnswer))
(check-sat)
(pop)

; 3. Inductive step. Assume the update law on the parent path.
(push)
(assert (= parentAfter (and parentBefore (not parentContainsTarget))))
(assert (distinct recursiveAnswer pathAnswer))
(check-sat)
(pop)

; 4. The same helper has a live child grant through P and a separate
; live direct grant D. Withdraw P only. Can a single per-holder decision
; agree with both grant-specific answers at the same point in time?
(declare-const helperAllowed Bool)
(declare-const directLive Bool)
(declare-const revokeDirect Bool)
(define-fun directAfter () Bool (and directLive (not revokeDirect)))
(push)
(assert (and liveHere (not revokeHere) parentBefore parentContainsTarget))
(assert (= parentAfter (and parentBefore (not parentContainsTarget))))
(assert (and directLive (not revokeDirect)))
(assert (= helperAllowed recursiveAnswer))
(assert (= helperAllowed directAfter))
(check-sat)
(pop)
(exit)
