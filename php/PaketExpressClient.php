<?php

declare(strict_types=1);

namespace PaketExpress;

final class PaketExpressClient
{
    private string $apiKey;
    private string $baseUrl;
    private int $timeoutSec;

    public function __construct(
        string $apiKey,
        string $baseUrl = 'https://paketexpress.uz',
        int $timeoutSec = 15
    ) {
        $this->apiKey = $apiKey;
        $this->baseUrl = rtrim($baseUrl, '/');
        $this->timeoutSec = $timeoutSec;
    }

    public function calculateQuote(array $params): array
    {
        return $this->request('POST', '/api/v1/public/pe/quote', $params);
    }

    public function createOrder(array $orderPayload): array
    {
        return $this->request('POST', '/api/merchant/v1/orders', $orderPayload);
    }

    public function getOrder(string $trackingNumber): array
    {
        return $this->request('GET', '/api/v1/public/tracking/' . rawurlencode($trackingNumber));
    }

    public static function verifyWebhookSignature(
        string $rawBody,
        string $signatureHeader,
        string $webhookSecret
    ): bool {
        $expected = hash_hmac('sha256', $rawBody, $webhookSecret);
        return hash_equals($expected, trim($signatureHeader));
    }

    private function request(string $method, string $path, ?array $payload = null): array
    {
        $ch = curl_init($this->baseUrl . $path);
        $headers = [
            'Accept: application/json',
            'Content-Type: application/json',
            'X-API-Key: ' . $this->apiKey,
        ];
        curl_setopt_array($ch, [
            CURLOPT_RETURNTRANSFER => true,
            CURLOPT_CUSTOMREQUEST => $method,
            CURLOPT_HTTPHEADER => $headers,
            CURLOPT_TIMEOUT => $this->timeoutSec,
        ]);
        if ($payload !== null) {
            curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode($payload, JSON_UNESCAPED_UNICODE));
        }
        $body = curl_exec($ch);
        $status = (int) curl_getinfo($ch, CURLINFO_HTTP_CODE);
        $err = curl_error($ch);
        curl_close($ch);

        if ($body === false) {
            throw new \RuntimeException('Paket Express request failed: ' . $err);
        }
        if ($status < 200 || $status >= 300) {
            throw new \RuntimeException("Paket Express API error {$status}: {$body}");
        }
        $decoded = json_decode((string) $body, true);
        return is_array($decoded) ? $decoded : [];
    }
}
