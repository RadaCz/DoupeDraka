# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: mobile-text-first.spec.ts >> text-first mobile layout >> uses dynamic viewport height for the narrative column
- Location: e2e/mobile-text-first.spec.ts:86:3

# Error details

```
Error: expect(received).toBe(expected) // Object.is equality

Expected: true
Received: false
```

# Page snapshot

```yaml
- generic [ref=e3]:
  - main [ref=e4]:
    - generic [ref=e5]:
      - banner [ref=e6]:
        - generic [ref=e8]:
          - generic [ref=e9]:
            - generic [aria-hidden] [ref=e10]: M
            - generic [ref=e11]:
              - paragraph [ref=e12]: Mobile Dvh E2E
              - paragraph [ref=e13]:
                - text: Fighter ·
                - generic [ref=e14]: Level 1
              - group "Hit points" [ref=e15]:
                - generic [ref=e18]:
                  - text: "12"
                  - generic [ref=e19]: / 12
          - group "ARMOR CLASS" [ref=e20]:
            - generic "ARMOR CLASS" [ref=e21]:
              - generic [aria-hidden] [ref=e22]: 🛡
              - generic [ref=e23]: "18"
      - generic [ref=e24]:
        - generic [ref=e25]:
          - heading "The Whispering Cellar" [level=1] [ref=e26]
          - navigation "Chapter navigation" [ref=e27]:
            - button "Quests" [ref=e28]:
              - generic [aria-hidden] [ref=e29]: 🎯
              - text: Quests
            - button "Map" [ref=e30]:
              - generic [aria-hidden] [ref=e31]: ⌖
              - text: Map
            - button "Support" [ref=e32]
        - img "The Whispering Cellar"
        - complementary "What matters now" [ref=e33]:
          - generic [ref=e34]:
            - paragraph [ref=e36]: Stone panel · sealed
            - button "Hide details" [expanded] [ref=e37]
          - paragraph [ref=e38]:
            - generic [aria-hidden] [ref=e39]: ⚠
            - generic [ref=e40]: Cold draft and fresh scratches mark a sealed stone panel — forcing it later may alert nearby threats.
          - region "CURRENT OBJECTIVE" [ref=e41]:
            - generic [ref=e42]: Find out what happened to the shrine bell
          - generic [ref=e43]:
            - list [ref=e44]:
              - listitem [ref=e45]: A heavy stone panel sits sealed in the wall — cold draft and faint scratches mark the crack.
              - listitem [ref=e46]: As a Fighter, force stuck panels and meet threats with steel — Strength and your blade matter here.
            - region "What you see" [ref=e47]:
              - paragraph [ref=e48]: What you see
              - list [ref=e49]:
                - listitem [ref=e50]:
                  - generic [ref=e51]:
                    - strong [ref=e52]: Stone panel
                    - generic [ref=e53]: sealed
                  - button "Inspect" [ref=e54] [cursor=pointer]
            - region "Threats" [ref=e55]:
              - paragraph [ref=e56]: Threats
              - list [ref=e57]:
                - listitem [ref=e58]: Cold draft and fresh scratches mark a sealed stone panel — forcing it later may alert nearby threats.
            - paragraph [ref=e59]: Explore the cellar and follow clues deeper underground.
            - button "View current quest" [ref=e60] [cursor=pointer]
        - status [ref=e61]: As a Fighter, force stuck panels and meet threats with steel — Strength and your blade matter here. Tap a chip or type what you do (Czech or English). Travel chips lead deeper — the shrine comes first.
      - log "Adventure journal" [ref=e64]:
        - paragraph [ref=e65]: Your story has not begun yet.
      - generic [ref=e66]:
        - generic [ref=e68]:
          - button "Play actions" [active] [ref=e69] [cursor=pointer]
          - textbox "Your action" [ref=e72]:
            - /placeholder: What will you do?
          - button "Send action" [disabled] [ref=e73]: →
        - generic "Suggested actions" [ref=e75]:
          - button "Force the stone panel" [ref=e76]:
            - generic [aria-hidden] [ref=e77]: ⇑
          - button "Work the panel mechanism" [ref=e79]:
            - generic [aria-hidden] [ref=e80]: ✦
          - button "Inspect the stone panel" [ref=e82]:
            - generic [aria-hidden] [ref=e83]: ⌕
          - button "Travel to The Sunken Corridor" [ref=e85]:
            - generic [aria-hidden] [ref=e86]: ⌖
          - button "Travel" [ref=e88]:
            - generic [aria-hidden] [ref=e89]: ⌖
  - navigation "Main navigation" [ref=e91]:
    - button "Overview" [ref=e92] [cursor=pointer]:
      - generic [aria-hidden] [ref=e93]: ⌂
    - button "Adventure" [ref=e95] [cursor=pointer]:
      - generic [aria-hidden] [ref=e96]: ⚔
    - button "Character" [ref=e98] [cursor=pointer]:
      - generic [aria-hidden] [ref=e99]: ♙
    - button "More" [ref=e101] [cursor=pointer]:
      - generic [aria-hidden] [ref=e102]: •••
```

# Test source

```ts
  21  |   test('keeps the composer visible when the action field is focused (keyboard proxy)', async ({ page }, testInfo) => {
  22  |     const telegramId = 740_000_000 + testInfo.workerIndex;
  23  |     await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
  24  |     await page.goto('/');
  25  |     await ensureTelegramHome(page);
  26  |     await completeWizardFighter(page, 'Mobile Layout E2E');
  27  | 
  28  |     const input = page.getByRole('textbox', { name: ACTION_TEXTBOX });
  29  |     const send = page.getByRole('button', { name: SEND_ACTION_BTN });
  30  | 
  31  |     await assertComposerAboveBottomNav(page);
  32  |     await input.focus();
  33  |     await simulateMobileKeyboard(page);
  34  | 
  35  |     await assertLocatorInPageViewport(input);
  36  |     await assertLocatorInPageViewport(send);
  37  |     await assertComposerAboveBottomNav(page);
  38  | 
  39  |     await expect(page.locator('.game-screen.text-first')).toBeVisible();
  40  |   });
  41  | 
  42  |   test('scrolls the journal to the newest beat while the composer stays fixed', async ({ page }, testInfo) => {
  43  |     const telegramId = 741_000_000 + testInfo.workerIndex;
  44  |     const actionStatuses: number[] = [];
  45  |     page.on('response', response => {
  46  |       if (response.url().includes('/actions/stream') && response.request().method() === 'POST') {
  47  |         actionStatuses.push(response.status());
  48  |       }
  49  |     });
  50  |     await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
  51  |     await page.goto('/');
  52  |     await expect(page.getByRole('heading', { name: /adventure awaits/i })).toBeVisible({ timeout: 20_000 });
  53  |     await completeWizardFighter(page, 'Mobile Scroll E2E');
  54  | 
  55  |     const input = page.getByRole('textbox', { name: ACTION_TEXTBOX });
  56  |     const journal = page.getByRole('log', { name: /Adventure journal|Dobrodružný deník/i });
  57  |     const composer = page.locator('.action-composer-text-first');
  58  | 
  59  |     const actions = [
  60  |       'listen for movement',
  61  |       'inspect the stonework',
  62  |       'inspect the old door',
  63  |     ];
  64  | 
  65  |     for (const action of actions) {
  66  |       await expect(input).toBeEnabled({ timeout: 90_000 });
  67  |       await input.fill(action);
  68  |       await page.getByRole('button', { name: SEND_ACTION_BTN }).click();
  69  |       await waitForAdventureComposerIdle(page);
  70  |       await expect.poll(
  71  |         () => journal.locator('.journal-action').filter({ hasText: action }).count(),
  72  |         { timeout: 90_000 },
  73  |       ).toBe(1);
  74  |       await assertJournalScrolledToLatest(page);
  75  |       await assertComposerAboveBottomNav(page);
  76  |       const composerBox = await composer.boundingBox();
  77  |       expect(composerBox).toBeTruthy();
  78  |     }
  79  | 
  80  |     await expect.poll(() => actionStatuses.filter(status => status === 200).length, { timeout: 5_000 })
  81  |       .toBeGreaterThanOrEqual(actions.length);
  82  |     await expect(journal.locator('.journal-beat')).toHaveCount(actions.length);
  83  |     await assertJournalScrolledToLatest(page);
  84  |   });
  85  | 
  86  |   test('uses dynamic viewport height for the narrative column', async ({ page }, testInfo) => {
  87  |     const telegramId = 742_000_000 + testInfo.workerIndex;
  88  |     await mockTelegramWebApp(page, signedTelegramInitData(telegramId));
  89  |     await page.goto('/');
  90  |     await ensureTelegramHome(page);
  91  |     await completeWizardFighter(page, 'Mobile Dvh E2E');
  92  | 
  93  |     const layout = await page.evaluate(() => {
  94  |       const screen = document.querySelector('.game-screen.text-first');
  95  |       const world = document.querySelector('[data-testid="play-world-stage"]');
  96  |       const illustration = document.querySelector('[data-testid="play-scene-illustration"]');
  97  |       const story = document.querySelector('.game-play-story');
  98  |       const composer = document.querySelector('.action-composer-text-first');
  99  |       if (!screen || !world || !composer) return null;
  100 |       const screenRect = screen.getBoundingClientRect();
  101 |       const worldRect = world.getBoundingClientRect();
  102 |       const artRect = illustration?.getBoundingClientRect();
  103 |       const storyRect = story?.getBoundingClientRect();
  104 |       const composerRect = composer.getBoundingClientRect();
  105 |       // First visit: world stage owns the middle (DM peek hidden until real events).
  106 |       const worldBottom = storyRect ? Math.max(worldRect.bottom, storyRect.bottom) : worldRect.bottom;
  107 |       const worldHeight = Math.max(0, worldBottom - worldRect.top);
  108 |       return {
  109 |         artHeight: artRect?.height ?? 0,
  110 |         worldHeight,
  111 |         screenHeight: screenRect.height,
  112 |         worldShare: worldHeight / screenRect.height,
  113 |         composerTop: composerRect.top,
  114 |         worldBottom,
  115 |         sceneDominant: document.querySelector('[data-play-composition="scene-dominant"]') != null,
  116 |         emptyDmHidden: !story,
  117 |       };
  118 |     });
  119 |     expect(layout).toBeTruthy();
  120 |     expect(layout!.sceneDominant).toBe(true);
> 121 |     expect(layout!.emptyDmHidden).toBe(true);
      |                                   ^ Error: expect(received).toBe(expected) // Object.is equality
  122 |     expect(layout!.artHeight).toBeGreaterThanOrEqual(100);
  123 |     expect(layout!.worldShare).toBeGreaterThan(0.25);
  124 |     expect(layout!.worldHeight).toBeGreaterThan(180);
  125 |     expect(layout!.composerTop).toBeGreaterThanOrEqual(layout!.worldBottom - 4);
  126 |   });
  127 | });
  128 | 
```