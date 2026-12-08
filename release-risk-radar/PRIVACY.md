# Privacy Policy — Release Risk Radar

_Last updated: 2026-12-08_

Release Risk Radar is a Jira Cloud app built with Atlassian Forge. It computes an
explainable release risk score for a Jira project from issue metadata (status,
due dates, assignees, estimates, issue links and description text) and presents
the score and its findings inside Jira, through a Rovo agent, and as MCP tools.

## What data the app accesses

- Jira issue and project data, read at runtime through the Atlassian Forge API
  (`requestJira`) under the permissions the installing admin grants
  (`read:jira-work`, `read:jira-user`).
- The app reads this data on demand to compute the risk report. Issue content is
  processed in memory and is not copied to any external system.

## What data the app stores

- Only per-project configuration: the rule weights and thresholds an admin sets
  in the app's configuration form, stored in Atlassian Forge app storage
  (`storage:app` / Forge KVS) inside Atlassian's infrastructure.
- The app stores no personal data, no issue content, and no credentials.

## Data sharing and external transfers

- The app makes no external network calls (no egress). Data is never sent to the
  developer or to any third party.
- There is no analytics, advertising, or tracking in the app.

## Data retention and deletion

- Stored configuration exists only while the app is installed. Uninstalling the
  app removes its Forge storage. Project admins can reset configuration at any
  time from the app's configuration form.

## Contact

Ernest Li — lic28790@gmail.com
