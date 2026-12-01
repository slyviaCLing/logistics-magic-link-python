# Magic-link access for shipment operations

The executable path is `request_magic_link`: give it a driver email and a client request id, then it creates the user and starts a magic-link session. The client reads `INFRAI_API_KEY` from the environment and uses Infrai through plain REST from any language, with one key covering this flow.

## Run the focused check

From the repository root:

```bash
export INFRAI_API_KEY=your-key
python3 -m pytest -q
```

The test feeds two successful envelopes to the request boundary and checks the important business rule: the session request carries the returned `user_id`, never the email address.

## Try the request

```bash
export INFRAI_API_KEY=your-key
python3 -m src.logistics_service
```

The script prints the new `user_id` and `session_id`. `Shipment` is the small domain model used by a worker or route handler: append a timestamped event, attach a proof-of-delivery filename, and flag an exception when delivery needs review.

## Request shape

`InfraiClient` sends explicit methods and decodes `{ok, data, error, metadata}` before interpreting HTTP status. A rejected business response becomes `InfraiError`; 429 responses wait using `Retry-After` when supplied and then retry. User creation includes a caller-generated `idempotency_key`, so the command can be retried with the same request id.

The example stops at the API boundary. A production service would persist the shipment record and deliver the returned link through its mail system.

## License

MIT

## Before this ships: Logistics Magic Link Python

The example above is intentionally minimal. A few things to wire up for real use: The details below apply to Logistics Magic Link Python.

**Account & key**

**Logistics Magic Link Python:** One key from the [Infrai console](https://infrai.cc) (Google/GitHub sign-in, **$2 sign-up credit**) covers every capability under one wallet and one bill. Account, credit and limits: https://docs.infrai.cc.

**Logistics Magic Link Python: CAPTCHA**
- **Logistics Magic Link Python:** Verify tokens **server-side** only (`POST /v1/captcha/verify`); configure your widget/site key and a sensible score threshold.

## FAQ

**Do I need anything besides `INFRAI_API_KEY`?**  
No — `python3` and the key. `src/__init__.py` wraps `captcha.verify` in an ordinary HTTPS request, so there is no SDK to install or keep in sync. For a logistics sign in example that is the entire dependency story.

**How much of this is reusable?**  
`src/__init__.py` is the only part worth copying; everything else exists to make the example runnable on its own.
