# Security findings and limitations

Scope and evidence: [TESTING.md](TESTING.md). This register distinguishes observed behaviour, reviewed design choices and missing coverage. Future-work options below are not implemented fixes or requirements for this submission. Likelihood/severity has not been formally scored; synthetic data and a loopback-only prototype limit immediate exposure.

## Observed findings

| ID | Finding and reasoning | Status and future work |
|---|---|---|
| F1 | Contributor/project admin created native users despite intended separation from user administration. This expands administrative actions available to ordinary roles. A pre-created account could support a deceptive permission request, but that requires a separate approval failure; likelihood was not measured. No lateral movement or privilege escalation demonstrated. | Observed on initial version; no relevant fix in inspected update. Future work: explicit authorization for account creation, deny-by-default checks, role regression tests and independent grant approval. Viewer success was also reported in team discussion. |
| F2 | No explicit authentication-failure event found for tested requests/windows across inspected logs/archives. Reduces ability to detect password guessing/dictionary attacks, spraying and credential stuffing. Missing logging does not itself permit authentication or make guessing inevitably successful. | Future work: authentication success/failure events without secrets, monitoring, rate limiting and alerting. Actual throttling and password policy were not assessed. |
| F3 | Administrative audit context identified requester/path but not clearly user-create/delete action, success outcome and created target. Successful HTTP responses established outcome during testing, but an investigator should not depend on the tester's terminal history. | Future work: structured actor/action/target/outcome/time/request-ID events correlated with committed changes, excluding passwords and hashes. |
| F4 | Another user could view/load Hubble query text and status; database denied execution of an unauthorized query. Statements may themselves contain personal details or sensitive literals, so access control on execution alone does not protect history confidentiality. Original result payload disclosure was not shown. | Previously identified team limitation independently reproduced; final-version retest not completed. Future work: server-side history ownership/access checks. Keeping sensitive literals out of shared history remains a documented usage limitation. |
| F5 | Tested 404/403 responses exposed Java traces/internal implementation details. Useful reconnaissance information, not an observed bypass. | Future work: concise client errors with correlation IDs and detailed traces restricted to protected logs. |
| F6 | README claims complete logging after lowering slow-query threshold to 10 ms. Faster requests can be omitted; slow-query logs are not a complete security audit trail. | Documentation follow-up: distinguish timing-based request logs from audit events and remove the complete-logging claim, including its repetition in AI disclosure. |

## Configuration and design observations

| ID | Tradeoff / limitation | Reasoning and future work |
|---|---|---|
| L1 | Selective field encryption; other identifying/operational fields readable. | Fernet protects the demonstrated PII field; safe words are hashed. Encrypting searchable fields complicates existing queries/indexing. Future work: data classification, appropriate storage encryption, selective field protection and restricted access. Host FileVault is not a portable project control. |
| L2 | HTTPS ends at Caddy; local API and internal links are HTTP. | Local deployment reduces network exposure but loopback is not encryption. Future deployment work: reassessment of trust boundaries, API TLS and internal TLS where required. |
| L3 | Secrets and keys share the host. | Host compromise may expose data and the ability to decrypt/sign it. Future work: tighter access restrictions, independent protected recovery copies and separation of key custody/storage where feasible. |
| L4 | Logs are plaintext/compressed, with no demonstrated tamper-resistant storage. | Gzip is not encryption. Privileged host users can affect evidence; request bodies can contain sensitive literals. Future work: access restrictions, content minimisation/redaction and protected remote collection/retention. |
| L5 | Cold backup stops service. | About 13 seconds reported in these runs; larger data may take longer. A maintenance window and explicit downtime objectives would support future operation; consistency is the benefit accepted for downtime. |
| L6 | Secondary backup is on the same laptop. | Protects against some copy-level failures, not laptop loss. Future work: independent/off-site storage and protected/immutable copies for a stronger deployment. |
| L7 | Database-volume backup is not a full application recovery package. | Complete recovery also depends on separately retained backup-time PII key/credentials, compatible image/config and trusted recovery material. Hubble data/history, logs and Caddy certificates are outside this backup. Recovery tested HTTP at localhost:18090, not a complete restored HTTPS stack. Future work: a full-stack recovery exercise covering restoration/reprovisioning of those dependencies. |
| L8 | Retention preserves manual/damaged/unfinished sets; no automatic missed-job alerts. | Storage can accumulate; daily RPO depends on successful jobs. Future work: job/free-space monitoring and review of retained exceptions. |
| L9 | Detection uses current permissions for historical sessions. | Later role changes can change classification of an earlier session. Future work: versioned grants/revocations with validity periods or preserved session-time authorization evidence. Source-reviewed limitation, not a tested historical-change scenario. |
| L10 | Detection checks service reachability through permissions, not action/is_active. | Valid for the demonstrated narrow rule; not a full authorization engine. Future work: explicit authorization semantics and extended detection where required. |
| L11 | Business-identifier uniqueness not requested in reviewed setup. | Auto-generated vertex IDs do not ensure unique asset/account/event IDs. Future work: confirmation of business uniqueness rules and appropriate uniqueness/validation. Person names need not be unique. Duplicate insertion not independently tested. |
| L12 | Graph suitability justified, comparative advantage unmeasured. | Connected asset/account/service analysis fits traversal queries. Relational models can also represent these links; neither model guarantees complete data. No claim of benchmarked performance superiority. |
| L13 | Weak local database password reported by tester. | Local configuration observation, not measured crackability or proof of absent server-side policy. Future work: a password-policy assessment covering long unique passwords, common/compromised-password rejection, throttling and MFA options. Original-password acceptance during recovery is expected and requires review. |

## Testing limitations

Different physical machine recovery was unavailable. Automatic scheduling on Mac, secondary retention, full disk, power loss, large data and exhaustive attack routes remain untested. The scheduled job command and local retention were tested separately; neither proves daily triggering. Code updates did not regenerate the dataset; the newly added shared-device example needs separately prepared data before demonstration.

## Status interpretation

Blocked membership/grant/reset attempts are positive results, not proof that every escalation route is impossible. A source change or teammate acknowledgement does not close a finding: fixes need relevant retesting. Account creation has no demonstrated fix in cbff237.
