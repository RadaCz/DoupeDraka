/**
 * Pull concrete clarify shortcuts from engine clarification questions
 * (e.g. listen vs peek) so Play never leaves the player with a vague noop.
 */
export interface ClarifyOption {
  label: string;
  action: string;
}

const CELLAR_LISTEN_PEEK = /listen|poslouch|peer|peek|nahléd|nahled|crack|škvír|skvir/i;
const CELLAR_PANEL_CUE = /crack|škvír|skvir|spár|panel|desku|desk/i;
const CELLAR_MULTI = /inspect|prohléd|prohled|pry|páč|force|brace|vzpěr/i;

/** True when the engine question is about the cellar stone panel, not another room's "listen or …". */
export function mentionsCellarPanel(message: string): boolean {
  return CELLAR_PANEL_CUE.test(message);
}

export function clarifyOptionsFromMessage(
  message: string,
  locale: 'en' | 'cs' = 'en',
): ClarifyOption[] {
  const text = message.trim();
  if (!text) return [];

  if (
    CELLAR_LISTEN_PEEK.test(text)
    && mentionsCellarPanel(text)
    && /or|nebo|,/i.test(text)
    && !CELLAR_MULTI.test(text)
  ) {
    return locale === 'cs'
      ? [
          { label: 'Poslouchat u spáry', action: 'listen at the stone panel crack' },
          { label: 'Nahlédnout skrz spáru', action: 'peer through the crack' },
        ]
      : [
          { label: 'Listen at the crack', action: 'listen at the stone panel crack' },
          { label: 'Peer through the crack', action: 'peer through the crack' },
        ];
  }

  if (/inspect|listen|pry|force|brace/i.test(text) && /panel|desku|desk/i.test(text)) {
    return locale === 'cs'
      ? [
          { label: 'Prohlédnout desku', action: 'inspect the stone panel' },
          { label: 'Poslouchat u spáry', action: 'listen at the stone panel crack' },
          { label: 'Páčit desku', action: 'pry the stone panel' },
        ]
      : [
          { label: 'Inspect the panel', action: 'inspect the stone panel' },
          { label: 'Listen at the crack', action: 'listen at the stone panel crack' },
          { label: 'Pry the panel', action: 'pry the stone panel' },
        ];
  }

  return [];
}
