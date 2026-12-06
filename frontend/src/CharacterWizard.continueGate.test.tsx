import { fireEvent, render, screen } from '@testing-library/react';
import { beforeEach, describe, expect, it } from 'vitest';
import { CharacterWizard } from './CharacterWizard';
import { LocaleProvider } from './i18n';
import type { ReferenceCatalog } from './types';
import catalogJson from './test/referenceCatalogMvp.json';

const catalog = catalogJson as ReferenceCatalog;

function renderWizard() {
  localStorage.setItem('app_locale', 'en');
  return render(
    <LocaleProvider>
      <CharacterWizard
        catalog={catalog}
        presets={[]}
        spells={[]}
        busy={false}
        error={null}
        onCreate={() => {}}
        onPreset={() => {}}
        onCancel={() => {}}
      />
    </LocaleProvider>,
  );
}

function continueButton() {
  return screen.getByRole('button', { name: /^Continue$/i });
}

describe('CharacterWizard continue gate', () => {
  beforeEach(() => {
    renderWizard();
    fireEvent.click(screen.getByRole('button', { name: /step-by-step wizard/i }));
  });

  it('keeps Continue disabled until a race is selected', () => {
    expect(screen.getByRole('heading', { name: /choose a species/i })).toBeTruthy();
    expect(continueButton()).toBeDisabled();
    fireEvent.click(continueButton());
    expect(screen.getByRole('heading', { name: /choose a species/i })).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: /human/i }));
    expect(continueButton()).toBeEnabled();
  });

  it('does not skip the class step on a double advance', () => {
    fireEvent.click(screen.getByRole('button', { name: /human/i }));
    fireEvent.click(continueButton());
    fireEvent.click(continueButton());
    expect(screen.getByRole('heading', { name: /choose a class/i })).toBeTruthy();
    expect(continueButton()).toBeDisabled();
    expect(screen.queryByRole('heading', { name: /choose a background/i })).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: /fighter/i }));
    expect(continueButton()).toBeEnabled();
  });
});
