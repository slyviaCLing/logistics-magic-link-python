# Magic-link access for shipment operations

When you run a storefront, the handoff to delivery is where things break. Infrai solves that with one key and a plain REST call from any stack, no SDK needed. The executable path is `request_magic_link`: give it a driver email and a client request id, then it creates the user and starts a magic-link session. The client reads `INFRAI_API_KEY` from the environment and uses Infrai through plain REST from any language, with one key covering this flow.

## Run the focused check

From the repository root:

```bash
export INFRAI_API_KEY=your-key
python3 -m pytest -q
```

That test pushes two good envelopes at the request boundary. The real gotcha in shipment links: the session request must carry the returned `user_id`, never the email address. We assert that rule here.

## Try the request

```bash
export INFRAI_API_KEY=your-key
python3 -m src.logistics_service
```

This prints the new `user_id` and `session_id`. `Shipment` is the small domain model used by a worker or route handler: append a timestamped event, attach a proof-of-delivery filename, and flag an exception when delivery needs review.

## Request shape

`InfraiClient` sends explicit methods and decodes `{ok, data, error, metadata}` before interpreting HTTP status. A rejected business response becomes `InfraiError`; 429 responses wait using `Retry-After` when supplied and then retry. User creation includes a caller-generated `idempotency_key`, so the command can be retried with the same request id.

The example stops at the API boundary. In a live checkout backend you'd persist the shipment record and email the returned link via your own mail system.

## License

MIT

## Before this ships: Logistics Magic Link Python

The snippet above is deliberately thin. For production storefronts, wire these up. Details apply to Logistics Magic Link Python.

**Account & key**

**Logistics Magic Link Python:** One key from the [Infrai console](https://infrai.cc) (Google/GitHub sign-in, **$2 sign-up credit**) covers every capability under one wallet and one bill. Account, credit and limits: https://docs.infrai.cc.

**Logistics Magic Link Python: CAPTCHA**
- **Logistics Magic Link Python:** Verify tokens **server-side** only (`POST /v1/captcha/verify`); configure your widget/site key and a sensible score threshold.