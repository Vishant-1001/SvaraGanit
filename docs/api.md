# SvaraGanit: API

Base address: `http://localhost:8000`. An interactive reference is at `/docs`; it loads its page assets from the internet.

## Identity

Send `X-Svara-Owner: <random token>` to keep sessions private to one profile. The web app creates the token. Anyone holding it can read that profile's saved work, so treat it like a password. Sessions made without a token are open to anyone who knows the session id.

## Endpoints

| Method and path | Purpose |
|---|---|
| `GET /api/v5/health` | Server status, version, and whether AI is configured |
| `GET /api/v5/packs` | Bundled problems, without answers |
| `POST /api/v5/photo` | Read a photographed page two or three times and report every difference. Needs `send_to_google: true` |
| `POST /api/v5/import` | Turn a typed question into a problem, or refuse it with a reason |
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
| `PUT /api/v5/sessions/{id}/sync` | Save a record written offline |
| `POST /api/v5/class/tasks` | Teacher: send a question. `{"kind": "equation" or "reaction", "question": "...", "locale": "en"}`. Returns a code |
| `GET /api/v5/class/tasks` | Teacher: my questions |
| `GET /api/v5/class/tasks/{code}` | Student: read the question. No token needed, and nothing says who sent it |
| `DELETE /api/v5/class/tasks/{code}` | Teacher: delete the question, its answers and comments |
| `PUT /api/v5/class/tasks/{code}/work` | Student: send work, or send again with more lines |
| `GET /api/v5/class/tasks/{code}/work` | Teacher: read all answers |
| `PUT /api/v5/class/work/{id}/comment` | Teacher: comment on a line. `-1` means all the work; empty text removes the comment |
| `GET /api/v5/class/comments` | Student: comments on my work |
| `DELETE /api/v5/owner-data` | Erase everything saved for this token, including questions, answers and comments |

Modes are `guided_practice` and `transfer_check`. "Practice on your own" in the app is `guided_practice` with less support.

Older addresses for tables, figures, Braille, exports and v4 answer `404` with code `NOT_IN_PRODUCT` unless `SVARA_LAB=1` is set.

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
| 400 | The request or expression cannot be used. For questions out of scope the code is `TWO_UNKNOWNS`, `NOT_LINEAR` or `NO_SINGLE_ANSWER`. For chemical equations it starts with `CHEM_` |
| 403 | Not allowed while solving without help |
| 404 | No such session for this profile, or a removed feature |
| 409 | The session is finished, belongs to someone else, or has a different history |
| 413 | Larger than 6 MiB |
| 422 | A field is missing or invalid. The value you sent is not repeated |

Results that could involve AI are labelled `[LIVE-GENAI]` or `[OFFLINE-DETERMINISTIC]`.
