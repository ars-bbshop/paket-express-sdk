# Paket Express Official Open-Source SDK

Zero-dependency client libraries for the **Paket Express** (`paketexpress.uz`) B2B courier, fulfillment, COD, and tracking API across all 14 regions of Uzbekistan.

- Production API Base URL: `https://paketexpress.uz/api/merchant/v1`
- OpenAPI Schema: `https://paketexpress.uz/openapi.json`
- Instant Sandbox & Cabinet (15 sec): `https://paketexpress.uz/start`
- Free 3-hour CRM Integration (1C, MoySklad, Bitrix24, AmoCRM, RetailCRM, Zoho, Salesforce): `https://paketexpress.uz/integrations`

## Included Clients

1. **Python 3.9+** (`python/paket_express.py`) - uses `urllib.request` only.
2. **Node.js 18+** (`node/paketExpress.mjs`) - uses built-in `fetch` only.
3. **PHP 8.0+** (`php/PaketExpressClient.php`) - uses `ext-curl` and `ext-json`.

## Core Operations

- `calculateQuote(...)`: calculate exact delivery rate across all zones (`tashkent_city`, `tashkent_region`, `regions`, `partner_emu`) and volume tiers (`start`, `business`, `scale`, `enterprise`).
- `createOrder(...)`: create a shipment with optional COD, partial buyout, fulfillment, or OVOZ24 call-center confirmation.
- `getOrder(trackingNumber)`: track shipment status in real time.
- `verifyWebhookSignature(rawBody, signatureHeader, webhookSecret)`: HMAC-SHA256 verification helper for merchant webhooks.
