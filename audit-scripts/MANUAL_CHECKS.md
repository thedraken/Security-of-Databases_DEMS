# Manual checks and diagnostic coverage

These procedures describe manual steps from the audit. They are not additional automated tests, a new rerun, or evidence that a later team version has the same behaviour. The historical screenshots are not included in this folder.

## Browser authentication

The audit included a rejected Hubble login reported by the tester and a successful login as `viewer_test`. Successful `/auth/login` activity was found in the database audit log. The Hubble/server log windows inspected around the attempts did not show an explicit authentication-failure event.

To repeat the check, use a fresh test browser session, try one deliberately incorrect password for a configured test user, then its correct password. Record the UI result and test times. Inspect the corresponding server/Hubble log windows, including timezone conversion and rotated archives. Do not infer the browser HTTP status solely from an error notification. Terminal checks separately established HTTP 401 for missing/incorrect API credentials.

## Cross-user query history

1. Log in to Hubble as `viewer_test`, select `hugegraph`, and open Graph Query / GQL Traversal in Gremlin mode.
2. Run the harmless read below in the **Query statement** editor, using **Run Query**, rather than the natural-language generation feature.
3. Confirm the result and find its marker in **Execution Records**.
4. Close the test's private-browser sessions and open a fresh private session. Log in as `session_user_test` and select the same graph.
5. Before executing anything, check whether the viewer's marked statement and success status are visible in Execution Records. Editor text alone is weaker evidence because it could be restored state.
6. Load and execute the marked read as `session_user_test`. Compare the permission denial with the earlier viewer record still visible in history.

```groovy
g.V().hasLabel('person').limit(1).count() // AUDIT_HISTORY_20261201
```

Observed in the tested local version: the viewer received `1`; the session user could see the earlier successful statement/status but could not execute the person read. This demonstrated query-text/history exposure, not disclosure of the previous result payload or access to raw server log files. The final team version was not independently retested for this issue.

## Hubble proxy diagnostics

The blank-page investigation compared browser asset requests in Developer Tools with direct `curl` requests. Correct JavaScript/CSS URLs came from the served HTML. Requests without an Origin header succeeded, while an asset request with `Origin: https://localhost:8443` returned 403. After the local forwarded-header adjustment, the Origin-bearing request returned 200 and Hubble loaded.

The [historical commands](COMMANDS.md) include these comparisons and configuration reads. One initial CSS request had a mistyped asset name and returned HTML; that response did not establish that the CSS was available. These diagnostics explain the local workaround, rather than establish a new unresolved flaw in the final team configuration.

## File/configuration and source review

The command record also includes secret-file permission and Git-ignore checks, FileVault status, published ports, logging/rotation configuration and archived-log searches. These are configuration observations, not proof of every role's access to host log files. Access by database accounts to raw log files was not independently exercised.

Graph suitability, business-identifier uniqueness, historical permission interpretation and recovery dependencies were source/design reviews. Their reasoning is recorded in [`RISKS.md`](../RISKS.md); they were not duplicate-insertion, performance-benchmark or historical-role-change experiments.

Different-machine recovery, automatic scheduler triggering on Mac, secondary retention, full-disk/power-loss drills and exhaustive escalation routes remain untested. Including the test scripts does not change those coverage limits.
