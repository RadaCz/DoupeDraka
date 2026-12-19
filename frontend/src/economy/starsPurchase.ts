import { openTelegramStarsInvoice } from '../telegramWebApp';

type RequestFn = <T>(path: string, init?: RequestInit) => Promise<T>;

export async function purchaseNarratorCreditsWithStars(
  request: RequestFn,
  packageKey: string,
): Promise<'paid' | 'cancelled' | 'failed' | 'unsupported'> {
  const invoice = await request<{
    invoice_url: string;
    stars_amount: number;
    package: string;
  }>('/economy/stars/invoice', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ package: packageKey }),
  });
  return openTelegramStarsInvoice(invoice.invoice_url);
}