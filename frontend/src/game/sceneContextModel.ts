import type {
  Character,
  ScenePackage,
  ScenePackageInteraction,
  ScenePackageNpc,
  ScenePackageObject,
  ScenePackageRisk,
} from '../types';
import {
  greenHandEchoTransitionCoaching,
  questObjectiveSource,
  visibleQuestTimelineForCharacter,
  type QuestStep,
} from '../questProgress';
import { firstActionablePlayLead } from '../quests/playAftermathCoaching';
import { QUEST_RESUME_RECALL_PRIORITY } from '../i18n/campaignRecallDisplay';
import { scenePackageForCharacter } from './scenePackage';

const CAMPAIGN_ECHO_FACT_PREFIX = /^(moral|warning|promise|debt|favor|story:hero):/;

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

export interface SceneContextApproachView {
  interactionId: string;
  label: string;
  summary: string;
  action: string | null;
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
  /** Current ScenePackage choices with engine-authored consequences, for informed decisions. */
  approaches: SceneContextApproachView[];
  objective: QuestStep | null;
}

// Explicit scene actions only. A matching word in a travel, attack, or moral
// choice must never turn an Inspect button into an unrelated commitment.
const OBJECT_ACTION_IDS: Record<string, string[]> = {
  cellar_stone_panel: ['cellar.inspect_panel'],
  shrine_offering_bowl: ['shrine.inspect_bowl'],
  market_nib_stall: ['market.inspect_stall'],
  market_fence_board: ['market.search_runner_cache', 'market.search_waterway_fence_chalk'],
  bandit_bounty_notice: ['bandit.read_bounty'],
  bandit_wounded_runner: ['bandit.help_wounded'],
  bandit_captain_stash: ['bandit.search_captain_stash'],
  corridor_wet_tracks: ['corridor.inspect_tracks'],
  corridor_broken_moon_brass_token: ['corridor.inspect_brass_token'],
  corridor_scribe_chalk_marks: ['corridor.follow_scribe_chalk'],
  corridor_answering_chain_echo: ['corridor.inspect_answering_echo'],
  vault_shrine_tag_keyring: ['vault.inspect_shrine_tag'],
  pit_warden_toll_carving: ['pit.inspect_toll_carving'],
  pit_scribe_chalk_rim: ['pit.inspect_scribe_chalk_rim'],
  pit_answering_chains: ['pit.inspect_answering_chains'],
  river_ferry_chain: ['river.inspect_chain'],
  vault_captive: ['vault.free_prisoner'],
  vault_scribe_chalk_trail: ['vault.study_scribe_chalk'],
  crypt_sarcophagus: ['crypt.inspect_sarcophagus', 'crypt.inspect_claw_marks', 'crypt.investigate_relic'],
};

const MARKET_BELL_APPROACH_IDS = new Set([
  'market.ask_nib_bell',
  'market.bluff_nib_bell',
  'market.intimidate_nib_bell',
  'market.ledger_trade_bell',
  'market.press_brass_moon_token',
  'market.press_camp_bounty',
  'market.press_green_hand_brand',
]);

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
  for (const id of OBJECT_ACTION_IDS[object.object_id] ?? []) {
    const match = interactions.find(ix => ix.interaction_id === id);
    if (match?.suggested_action_text) return match.suggested_action_text;
  }
  return null;
}

function objectiveFromPackage(character: Character, pkg: ScenePackage): QuestStep | null {
  const stepId = pkg.quest_context?.main_quest_step_id;
  const engineObjective = questObjectiveSource(character);
  const engineLabel = engineObjective.objective_label?.trim();
  const engineHint = engineObjective.objective_hint?.trim();
  if (engineLabel && engineHint) {
    return {
      id: stepId ?? engineObjective.main_quest_step_id ?? 'engine_objective',
      label: engineLabel,
      hint: engineHint,
      location: engineObjective.objective_location?.trim() || undefined,
    };
  }
  const echoCoach = greenHandEchoTransitionCoaching(character.quest_flags ?? {});
  if (echoCoach) {
    return {
      id: stepId ?? 'echo_ward_transition',
      ...echoCoach,
    };
  }
  const playLead = firstActionablePlayLead(character);
  if (playLead) {
    return {
      id: stepId ?? 'optional_play_lead',
      label: playLead.label,
      hint: playLead.hint,
    };
  }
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
  const recallRows = pkg.campaign_recall ?? [];
  const recallById = new Map(
    recallRows
      .map(row => [String(row.fact_id || '').trim(), row] as const)
      .filter(([id]) => id.length > 0),
  );
  let echoLine: string | null = null;
  for (const factId of QUEST_RESUME_RECALL_PRIORITY) {
    const row = recallById.get(factId);
    const summary = String(row?.summary || '').trim();
    if (summary) {
      echoLine = summary;
      break;
    }
  }
  for (const row of recallRows) {
    const summary = String(row.summary || '').trim();
    if (!summary) continue;
    const factId = String(row.fact_id || '').toLowerCase();
    const isEcho = CAMPAIGN_ECHO_FACT_PREFIX.test(factId)
      || /mercy|refused|warned|altar|helped|nib|caldus|mara|echo ward|muted brass/i.test(summary);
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
    for (const row of recallRows) {
      const summary = String(row.summary || '').trim();
      const factId = String(row.fact_id || '').toLowerCase();
      if (!summary) continue;
      if (CAMPAIGN_ECHO_FACT_PREFIX.test(factId)) {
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
    actionVerb: object.object_id === 'crypt_sarcophagus' && object.state !== 'warded'
      ? 'inspect'
      : OBJECT_ACTION_VERBS[object.object_id] ?? 'inspect',
  }));

  const risks = (pkg.risks ?? []).map((risk: ScenePackageRisk) => ({
    riskId: risk.risk_id,
    summary: risk.summary,
  }));
  // River crossing and cellar panel summaries disclose their authored costs before the player acts.
  const approaches = pkg.location_id === 'The Underground River'
    ? interactions
      .filter(interaction => {
        const summary = interaction.outcomes_summary?.trim();
        return Boolean(summary)
          && interaction.category !== 'travel'
          && interaction.category !== 'explore_survey';
      })
      .map(interaction => ({
        interactionId: interaction.interaction_id,
        label: interaction.label,
        summary: interaction.outcomes_summary!.trim(),
        action: interaction.suggested_action_text?.trim() || null,
      }))
    : pkg.location_id === 'The Whispering Cellar'
      ? interactions
        .filter(interaction => (
          interaction.interaction_id.startsWith('cellar.panel_')
          && Boolean(interaction.outcomes_summary?.trim())
        ))
        .map(interaction => ({
          interactionId: interaction.interaction_id,
          label: interaction.label,
          summary: interaction.outcomes_summary!.trim(),
          action: interaction.suggested_action_text?.trim() || null,
        }))
      : pkg.location_id === 'The Goblin Market'
        ? interactions
          .filter(interaction => (
            MARKET_BELL_APPROACH_IDS.has(interaction.interaction_id)
            && Boolean(interaction.outcomes_summary?.trim())
          ))
          .map(interaction => ({
            interactionId: interaction.interaction_id,
            label: interaction.label,
            summary: interaction.outcomes_summary!.trim(),
            action: interaction.suggested_action_text?.trim() || null,
          }))
    : [];

  return {
    locationId: pkg.location_id,
    atmosphere: facts[0] ?? '',
    extraFacts: facts.slice(1, 3),
    echoLine,
    npcs,
    objects,
    risks,
    approaches,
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
    || view.approaches.length > 0
    || view.objective,
  );
}
