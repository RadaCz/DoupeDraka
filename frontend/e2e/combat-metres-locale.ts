/** Czech distance unit from formatWizardSpeedFt (number + U+00A0 + m). */
export const CS_METRE = '\u00A0m';

export function csMetres(value: string): string {
  return `${value}${CS_METRE}`;
}