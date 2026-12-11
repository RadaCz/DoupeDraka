import type {
  Character,
  ScenePackage,
  ScenePackageInteraction,
  ScenePackageNpc,
  ScenePackageObject,
  ScenePackageRisk,
} from '../types';
import { visibleQuestTimelineForCharacter, type QuestStep } from '../questProgress';
import { scenePackageForCharacter } from './scenePackage';

export interface SceneContextNpcView {
  npcId: string;
  name: string;
  role: string;
  talkAction: string | null;
}

export interface SceneContextObjectView {
  objectId: string;
  label: string;
  state: string;
  inspectAction: string | null;
  /** Scene Context button verb — matches living OPTIONS, not a generic Inspect. */
  actionVerb: 'inspect' | 'free' | 'help' | 'search' | 'study';
}

const OBJECT_ACTION_VERBS: Record<string, SceneContextObjectView['actionVerb']> = {
  vault_captive: 'free',
  bandit_wounded_runner: 'help',
  market_fence_board: 'search',
  vault_scribe_chalk_trail: 'study',
  pit_scribe_chalk_rim: 'study',
  corridor_scribe_chalk_marks: 'study',
  crypt_sarcophagus: 'study',
};

export interface SceneContextView {
  locationId: string;
  atmosphere: string;
  extraFacts: string[];
  /** Moral / NPC memory line promoted for collapsed Play (consequence). */
  echoLine: string | null;
  npcs: SceneContextNpcView[];
  objects: SceneContextObjectView[];
  risks: Array<{ riskId: string; summary: string }>;
  objective: QuestStep | null;
}

const OBJECT_INSPECT_HINTS: Record<string, string[]> = {
  cellar_stone_panel: ['panel', 'stone panel'],
  shrine_offering_bowl: ['offering bowl', 'bowl', 'altar'],
  market_nib_stall: ["nib's stall", 'stall', 'nib'],
  market_fence_board: ['fence board', 'loose fence', 'packing', 'force open'],
  bandit_bounty_notice: ['bounty', 'notice'],
  bandit_wounded_runner: ['wounded', 'bandit', 'help the bandit'],
  bandit_captain_stash: ['stash', 'captain'],
  corridor_wet_tracks: ['wet footprints', 'tracks', 'footprints'],
  corridor_broken_moon_brass_token: ['brass token', 'brass', 'broken moon', 'token', 'silt', 'mosaz'],
  corridor_scribe_chalk_marks: ['chalk'],
  corridor_answering_chain_echo: ['chain', 'answering', 'scrapes', 'řetěz'],
  vault_shrine_tag_keyring: ['key ring', 'keyring', 'shrine tag', 'tag', 'klíč'],
  pit_warden_toll_carving: ['toll', 'carving', 'wall', 'mýt', 'myt', 'rytin'],
  pit_scribe_chalk_rim: ['chalk', 'rim', 'scribe'],
  pit_answering_chains: ['chain', 'answering', 'scrapes'],
  river_ferry_chain: ['ferry', 'chain'],
  vault_captive: ['prisoner', 'captive'],
  vault_scribe_chalk_trail: ['chalk'],
  crypt_sarcophagus: ['sarcophagus', 'claw', 'lid'],
  pit_bell_warden: ['bell warden', 'warden'],
};

function talkActionForNpc(npc: ScenePackageNpc, interactions: ScenePackageInteraction[]): string | null {
  if (!npc.talk_available) return null;
  const hint = (npc.talk_action_hint || '').trim();
  if (hint) {
    const match = interactions.find(
      ix => (ix.suggested_action_text || '').toLowerCase() === hint.toLowerCase(),
    );
    if (match?.suggested_action_text) return match.suggested_action_text;
    // Hint is authored against engine talk intents — safe when talk_available.
    return hint;
  }
  const byNpc = interactions.find(ix => {
    const action = (ix.suggested_action_text || '').toLowerCase();
    const name = npc.display_name.toLowerCase();
    return (
      (ix.category === 'talk' || ix.category === 'quest' || action.includes('talk') || action.includes('ask'))
      && action.includes(name)
    );
  });
  return byNpc?.suggested_action_text ?? null;
}

function inspectActionForObject(
  object: ScenePackageObject,
  interactions: ScenePackageInteraction[],
): string | null {
  if (!object.inspectable) return null;
  const hints = OBJECT_INSPECT_HINTS[object.object_id] ?? [object.label.toLowerCase()];
  const match = interactions.find(ix => {
    const action = (ix.suggested_action_text || '').toLowerCase();
    const label = (ix.label || '').toLowerCase();
    return hints.some(hint => action.includes(hint) || label.includes(hint));
  });
  return match?.suggested_action_text ?? null;
}

function objectiveFromPackage(character: Character, pkg: ScenePackage): QuestStep | null {
  const stepId = pkg.quest_context?.main_quest_step_id;
  const { active } = visibleQuestTimelineForCharacter(character);
  if (!active) return null;
  if (stepId && stepId !== active.id) {
    // visibleQuestTimeline already prefers engine main_quest_step_id from the package.
  }
  return active;
}

export interface BuildSceneContextOptions {
  /** When true, build read-only pit/adventure context while `in_combat` (no talk/inspect actions). */
  includeDuringCombat?: boolean;
}

/** Compact player-facing scene model derived solely from ScenePackage (+ quest timeline). */
export function buildSceneContextView(
  character: Character,
  options?: BuildSceneContextOptions,
): SceneContextView | null {
  const combatScene = Boolean(character.in_combat);
  if (combatScene && !options?.includeDuringCombat) return null;
  const pkg = scenePackageForCharacter(character);
  if (!pkg) return null;

  const facts = (pkg.description_facts ?? []).map(f => f.trim()).filter(Boolean);
  const seen = new Set(facts.map(f => f.toLowerCase()));
  const significantTokens = (text: string) => new Set(
    text.toLowerCase().split(/\W+/).filter(token => token.length > 3),
  );
  const roughlyDuplicates = (a: string, b: string) => {
    const left = significantTokens(a);
    const right = significantTokens(b);
    let overlap = 0;
    for (const token of left) {
      if (right.has(token)) overlap += 1;
      if (overlap >= 2) return true;
    }
    return false;
  };
  let echoLine: string | null = null;
  for (const row of pkg.campaign_recall ?? []) {
    const summary = String(row.summary || '').trim();
    if (!summary) continue;
    const factId = String(row.fact_id || '').toLowerCase();
    const isEcho = /^(moral|warning|promise|debt|favor):/.test(factId)
      || /mercy|refused|warned|altar|helped|nib|caldus|mara/i.test(summary);
    if (isEcho && !echoLine) {
      echoLine = summary;
    }
    const key = summary.toLowerCase();
    if (seen.has(key)) continue;
    // Skip paraphrases of beats already present in description_facts.
    if ([...seen].some(existing => roughlyDuplicates(existing, key))) {
      continue;
    }
    seen.add(key);
    facts.push(summary);
  }
  // Prefer a distinct recall echo even when description_facts already paraphrase it.
  if (!echoLine) {
    for (const row of pkg.campaign_recall ?? []) {
      const summary = String(row.summary || '').trim();
      const factId = String(row.fact_id || '').toLowerCase();
      if (!summary) continue;
      if (/^(moral|warning|promise|debt|favor):/.test(factId)) {
        echoLine = summary;
        break;
      }
    }
  }
  const interactions = pkg.interactions ?? [];
  const npcs = (pkg.npcs_present ?? [])
    .filter(npc => npc.talk_available || Boolean(npc.display_name))
    .map(npc => ({
      npcId: npc.npc_id,
      name: npc.display_name,
      role: npc.role,
      talkAction: combatScene ? null : talkActionForNpc(npc, interactions),
    }));

  const objects = (pkg.objects ?? []).map(object => ({
    objectId: object.object_id,
    label: object.label,
    state: object.state,
    inspectAction: combatScene ? null : inspectActionForObject(object, interactions),
    actionVerb: OBJECT_ACTION_VERBS[object.object_id] ?? 'inspect',
  }));

  const risks = (pkg.risks ?? []).map((risk: ScenePackageRisk) => ({
    riskId: risk.risk_id,
    summary: risk.summary,
  }));

  return {
    locationId: pkg.location_id,
    atmosphere: facts[0] ?? '',
    extraFacts: facts.slice(1, 3),
    echoLine,
    npcs,
    objects,
    risks,
    objective: objectiveFromPackage(character, pkg),
  };
}

export function sceneContextHasDetails(view: SceneContextView): boolean {
  return Boolean(
    view.atmosphere
    || view.extraFacts.length
    || view.echoLine
    || view.npcs.length
    || view.objects.length
    || view.risks.length
    || view.objective,
  );
}
