// Zero-dependency Node.js 18+ ESM client for Paket Express (https://paketexpress.uz)
import crypto from "node:crypto";

export class PaketExpressClient {
  constructor({ apiKey, baseUrl = "https://paketexpress.uz", timeoutMs = 15000 }) {
    this.apiKey = apiKey;
    this.baseUrl = baseUrl.replace(/\/+$/, "");
    this.timeoutMs = timeoutMs;
  }

  async _request(method, path, payload = undefined) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), this.timeoutMs);
    try {
      const res = await fetch(`${this.baseUrl}${path}`, {
        method,
        signal: controller.signal,
        headers: {
          Accept: "application/json",
          "Content-Type": "application/json",
          "X-API-Key": this.apiKey,
        },
        body: payload !== undefined ? JSON.stringify(payload) : undefined,
      });
      const text = await res.text();
      if (!res.ok) {
        throw new Error(`Paket Express API error ${res.status}: ${text}`);
      }
      return text ? JSON.parse(text) : {};
    } finally {
      clearTimeout(timer);
    }
  }

  async calculateQuote(params) {
    return this._request("POST", "/api/v1/public/pe/quote", params);
  }

  async createOrder(orderPayload) {
    return this._request("POST", "/api/merchant/v1/orders", orderPayload);
  }

  async getOrder(trackingNumber) {
    return this._request("GET", `/api/v1/public/tracking/${encodeURIComponent(trackingNumber)}`);
  }

  static verifyWebhookSignature(rawBody, signatureHeader, webhookSecret) {
    const expected = crypto
      .createHmac("sha256", webhookSecret)
      .update(rawBody)
      .digest("hex");
    const left = Buffer.from(expected, "utf8");
    const right = Buffer.from(String(signatureHeader || "").trim(), "utf8");
    if (left.length !== right.length) return false;
    return crypto.timingSafeEqual(left, right);
  }
}
