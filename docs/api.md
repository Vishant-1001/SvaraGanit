# SvaraGanit v5.0: API

Base address: `http://localhost:8000`. An interactive reference is at `/docs`; it loads its page assets from the internet.

## Identity

Send `X-Svara-Owner: <random token>` to keep sessions private to one profile. The web app creates the token. Anyone holding it can read that profile's saved work, so treat it like a password. Sessions made without a token, as in v4, are open to anyone who knows the session id.

## Endpoints

| Method and path | Purpose |
|---|---|
| `GET /api/v5/health` | Server status, version, and whether AI is configured |
| `GET /api/v5/packs` | Bundled problems, without answers |
| `POST /api/v5/photo` | Read the questions on a photographed page twice and report every difference. Needs `send_to_google: true` |
| `POST /api/v5/import` | Turn text, a table, a picture, SVG or HTML into a problem |
| `POST /api/v5/compile` | The v5.0 form of import, kept for compatibility |
| `POST /api/v5/tables/operation` | Build an expression from chosen table cells |
| `POST /api/v5/packs/read`, `/packs/write` | Open or create a `.svara` file |
| `POST /api/v5/concordance/verify` | Compare a figure description with the text |
| `POST /api/v5/sessions` | Start a session |
| `GET /api/v5/sessions` | List this profile's sessions |
| `GET /api/v5/sessions/{id}` | Read a session |
| `POST /api/v5/intent` | Interpret one spoken phrase; stores nothing |
| `POST /api/v5/sessions/{id}/preview-intent` | Show what a line would be, without adding it |
| `POST /api/v5/sessions/{id}/steps` | Add a line |
| `POST /api/v5/sessions/{id}/undo` | Withdraw the last line |
| `POST /api/v5/sessions/{id}/stage` | Change the level of support |
| `POST /api/v5/sessions/{id}/hint` | Ask for a hint |
| `POST /api/v5/sessions/{id}/finish` | Close the session |
| `GET /api/v5/sessions/{id}/review` | Verdicts after finishing |
| `POST /api/v5/sessions/{id}/teacher-confirm` | Record that a person confirmed an uncertain figure |
| `PUT /api/v5/sessions/{id}/sync` | Save a record written offline |
| `GET /api/v5/sessions/{id}/export` | Export in the v4 form |
| `GET /api/v5/sessions/{id}/export/{kind}` | `teacher.html`, `math.brf`, `text.brf` or `record.json` |
| `DELETE /api/v5/owner-data` | Erase everything saved for this token |
| `GET /api/v5/acr` | Accessibility self-report as JSON |

These v4 paths still work: `/api/v4/concordance/verify`, `/api/v4/sessions`, and `/steps`, `/hint` and `/export` under `/api/v4/sessions/{id}`.

Modes are `guided_practice`, `transfer_check` and `exam_slate`. "Practice on your own" in the app is `guided_practice` with less support.

## Example

```powershell
$h = @{ 'X-Svara-Owner' = 'demo-token-0123456789abcdef' }
$u = 'http://localhost:8000/api/v5/sessions'
Invoke-RestMethod $u -Method Post -Headers $h -ContentType 'application/json' -Body '{"session_id":"demo-1","pack_id":"tn_ta_algebra_09","mode":"guided_practice"}'
Invoke-RestMethod "$u/demo-1/steps" -Method Post -Headers $h -ContentType 'application/json' -Body '{"utterance_or_expression":"2*x = 14"}'
```

`step.is_mathematically_valid` in the second reply is `true`. For a wrong line it is `false`, and `step.misconception_code` names the mistake when one is recognised.

## Errors

Replies have the form `{"detail": "...", "code": "..."}`. A few carry only `detail`.

| Status | Meaning |
|---|---|
| 400 | The request or expression cannot be used |
| 403 | Not allowed in an assessment or transfer task |
| 404 | No such session for this profile |
| 409 | The session is finished, belongs to someone else, or has a different history |
| 413 | Larger than 6 MiB |
| 422 | A field is missing or invalid. The value you sent is not repeated |

Results that could involve AI are labelled `[LIVE-GENAI]` or `[OFFLINE-DETERMINISTIC]`.
