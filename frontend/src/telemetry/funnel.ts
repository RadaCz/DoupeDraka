const SESSION_KEY = 'funnel_session_id';

export type FunnelClientEvent = 'app_open' | 'character_creation_started' | 'session_end';

export function funnelSessionId(): string {
  if (typeof sessionStorage === 'undefined') return 'nosession';
  let id = sessionStorage.getItem(SESSION_KEY);
  if (!id) {
    id = crypto.randomUUID();
    sessionStorage.setItem(SESSION_KEY, id);
  }
  return id;
}

export function postFunnelEvents(
  events: Array<{
    event_type: FunnelClientEvent;
    character_id?: string | null;
  }>,
  options?: { apiUrl?: string; token?: string | null },
): void {
  const apiUrl = options?.apiUrl ?? import.meta.env.VITE_API_URL ?? '';
  const headers: Record<string, string> = { 'Content-Type': 'application/json' };
  if (options?.token) headers.Authorization = `Bearer ${options.token}`;
  const body = {
    events: events.map(event => ({
      ...event,
      session_id: funnelSessionId(),
      client_ts: new Date().toISOString(),
    })),
  };
  void fetch(`${apiUrl}/telemetry/funnel`, {
    method: 'POST',
    headers,
    body: JSON.stringify(body),
    keepalive: true,
  }).catch(() => {
    // Funnel beacons must never surface errors to the player.
  });
}

export function trackFunnelClientEvent(
  eventType: FunnelClientEvent,
  options?: { apiUrl?: string; token?: string | null; characterId?: string | null },
): void {
  postFunnelEvents(
    [{ event_type: eventType, character_id: options?.characterId ?? null }],
    options,
  );
}