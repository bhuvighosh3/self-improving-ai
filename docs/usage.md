# Portfolio Analysis and connections

Open the application and select **Main → Portfolio Analysis**. Main is a
navigation group, independent of the Git branch named `main`.

## Calculations

Choose **Portfolio calculations**, a client and an analysis:

| Analysis | Result |
| --- | --- |
| Holdings | Fixture accounts, holdings and total value |
| Allocation drift | Actual and target stock/bond weights, drift in percentage points, hypothetical adjustments |
| Risk and return | Annual expected return and volatility from the draft stock/bond model |
| Goal projection | Goal inputs, success probability, ending-value distribution and depletion probability |
| External quote | Latest available provider price, currency, dates and timing limitations |
| External history | Daily split-adjusted closes in the requested inclusive interval |

Blank override fields use stored draft values. An explicit zero contribution or
withdrawal replaces the stored cash flow. Changing the client or calculation clears
previous results and scenario overrides. **Execution evidence** shows actual tool data.

## Gemini requests

Choose **Ask Portfolio Agent (Gemini)** and enter a request, for example:

- Show Garcia Family CLI-001 allocation drift against its draft 60/40 target.
- For Thompson Trust CLI-002, use a hypothetical 60% stock target.
- Project Chen CLI-003 toward USD 2 million in 10 years and show the inputs used.

The backend supplies the synthetic client directory. Ambiguous or conflicting
identities should be clarified. Account-only projections and tax/fee scenarios are
outside the current calculation contract.

## Connection settings

### Team deployment

The Docker image sets `SIA_PORTFOLIO_AUTH_MODE=vertex`. Portfolio questions and the
preference parser call the shared project through the Google Gen AI SDK. They use
Application Default Credentials from the Cloud Run service account. The project and
location come from the existing `GOOGLE_CLOUD_PROJECT` and `GOOGLE_CLOUD_LOCATION`
settings. Enable the Vertex AI API and give the runtime identity access in that
project, typically through `roles/aiplatform.user`. [Cloud Run authentication](https://docs.cloud.google.com/run/docs/ai/build-and-deploy-ai-agents/deploy-adk-agent)

**Connections** shows the managed model. Choose the deployment model with
`SIA_PORTFOLIO_MODEL`, which defaults to `gemini-3.5-flash-lite`. This setting is
independent of the other agents' models. For local development with the team project,
`gcloud auth application-default login` provides ADC for an authorized user. Set
`SIA_PORTFOLIO_AUTH_MODE=vertex` and open **Connections → Portfolio Agent**. Select a
model and choose **Save model** to apply it locally, or choose **Test Gemini** to
test the selection before saving. The local account needs permission
`aiplatform.endpoints.predict` in the shared project. A hosted
review can verify the deployed connection by running **Ask Portfolio Agent**.

Portfolio uses its packaged preference learner when `SIA_PORTFOLIO_LEARNER_FACTORY`
is unset. The Docker image sets it explicitly. Set it to `off` to keep a journal
without a score. Environment variables take precedence over the dashboard's .env file.

The team Docker image sets `SIA_PORTFOLIO_DEMO_SEED=1`. Startup reads Garcia Family and
Thompson Trust from Firestore and creates their synthetic examples in the instance's
learning directory. Startup never writes to client documents. It skips each profile
with existing history, manual calibration or a recorded clear. A custom learner or
a disabled learner skips seeding. Set the flag to 0 outside synthetic demos.

Each new instance with empty storage gets the same examples. Changes made afterward
belong to that instance. Another instance or revision will not see them automatically.
For durable sessions, `SIA_PORTFOLIO_LEARNING_DIR` must preserve observations.sqlite3
and learner/preferences.sqlite3 together on SQLite-compatible storage with one writer.
[Cloud Run filesystem behavior](https://docs.cloud.google.com/run/docs/container-contract#file_system_access)

To verify the same model powers both workflows, ask Portfolio to calculate allocation
drift for a synthetic client. Check that **Execution evidence** contains the allocation
tool result. Then save a synthetic note in **Client preference learning** and check
that its operation leaves the pending state, retains its UNI, and contributes to the
score. [Portfolio walkthrough](portfolio-demo-guide.md)

### Local Developer API

**Market data** configures Twelve Data. With `SIA_PORTFOLIO_AUTH_MODE=developer_api`,
**Portfolio Agent** configures a Gemini Developer API key and model. The default local
`auto` mode uses a configured Developer API key first and can use Vertex AI when the
shared Vertex flag is enabled and no key is present.

- **Test** uses the current form without saving it. An empty field uses a saved key.
- **Save connection** applies the key/model to new analyses immediately.
- Changing models reuses the same Gemini key. Draft keys remain while switching tabs.
- **Remove API key** explicitly disables that connection, including after restart.
- Closing the dialog clears draft keys. Saved keys are not returned to the browser.

The backend stores settings under `.local-settings/`, excluded from Git and releases.
Saved UI settings override A's `SIA_PORTFOLIO_API_KEY` and `SIA_PORTFOLIO_MODEL`,
including explicit removal. Without an A key override, an existing `GOOGLE_API_KEY`
or `GEMINI_API_KEY` may be used as a fallback. A's save/remove actions do not change
those shared keys, `SIA_AGENT_MODEL`, the judge model or Vertex AI mode. The CLI
restores the same A overrides. `.env.example` is an optional setup template.

## Errors and waiting

Missing local keys or a missing managed project produce an actionable message. Local
connection tests have a 15-second browser
deadline and can be cancelled or closed. Analysis waiting can be cancelled; direct
requests have a 15-second client deadline and Agent requests a 125-second deadline.
Already-sent provider requests may still consume quota after cancellation.

Authentication, model access, busy responses, network errors and quota limits are
reported separately. Empty model answers and unsupported dollar amounts are rejected;
the amount check is limited and does not verify every statement. Inspect tool evidence
for numerical results. There is no silent model or fixture fallback.

The 2026-11-02 audit found 3.5 Flash-Lite usable for the final browser flow. Model
availability and quota remain account-dependent. Tests restore the saved model after
temporary checks; choose and save your desired model explicitly.
