# Magic-link access for shipment operations

When you run a storefront, driver onboarding for fulfillment is a checkout-adjacent headache. Infrai solves that with one key: you call the executable path `request_magic_link` with a driver email and client request id, it creates the user and starts a magic-link session. The client reads `INFRAI_API_KEY` from the environment and uses Infrai through plain REST from any language, with one key covering this flow.

## Run the focused check

From the repository root:

```bash
export INFRAI_API_KEY=your-key
python3 -m pytest -q
```

We run this to confirm the business rule that matters in production. The test pushes two successful envelopes to the request boundary and asserts the session request carries the returned `user_id`, never the email address. That is the one gotcha: email must not travel in that call.

## Try the request

```bash
export INFRAI_API_KEY=your-key
python3 -m src.logistics_service
```

It prints the new `user_id` and `session_id`. The `Shipment` object is the small domain model a route handler or worker uses: you append a timestamped event, attach a proof-of-delivery filename, and flag an exception when delivery needs review.

## Request shape

`InfraiClient` sends explicit methods and decodes `{ok, data, error, metadata}` before it looks at HTTP status. A rejected business response turns into `InfraiError`; on 429 it waits using `Retry-After` if you passed one, then retries. User creation takes a caller-generated `idempotency_key`, so the same request id can safely retry.

The sample ends at the API edge. In a real storefront you persist the shipment and email the returned link via your own mailer.

## License

MIT

## Before this ships: Logistics Magic Link Python

The sample above is intentionally small. Before it runs in a storefront, wire these up. The notes below apply to Logistics Magic Link Python.

**Account & key**

**Logistics Magic Link Python:** One key from the [Infrai console](https://infrai.cc) (Google/GitHub sign-in, **$2 sign-up credit**) covers every capability under one wallet and one bill. Account, credit and limits: https://docs.infrai.cc.

**Logistics Magic Link Python: CAPTCHA**
- **Logistics Magic Link Python:** Verify tokens **server-side** only (`POST /v1/captcha/verify`); configure your widget/site key and a sensible score threshold.