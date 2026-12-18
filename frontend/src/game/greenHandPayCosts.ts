/** Mirrors `app/engine/green_hand_arc.TOLL_GOLD_GP`, `broken_moon_wharf.crate_hush_gp`, `green_hand_brass_yard.vex_hush_gp`, `river_brass_scavenge.river_payoff_gp`, and `bandit_camp_fallout.fallout_payoff_gp`. */

export const GREEN_HAND_LANDING_TOLL_GP = 8;

const CRATE_HUSH_BASE = 16;
const CRATE_HUSH_CUSTOMER = 10;
const CRATE_HUSH_ALTAR = 22;

const VEX_HUSH_BASE = 20;
const VEX_HUSH_CUSTOMER = 12;
const VEX_HUSH_ALTAR = 28;

const RIVER_PAYOFF_BASE = 10;
const RIVER_PAYOFF_MERCY = 5;
const RIVER_PAYOFF_HEAT = 15;

const FALLOUT_PAYOFF_BASE = 12;
const FALLOUT_PAYOFF_MERCY = 6;
const FALLOUT_PAYOFF_HEAT = 18;

export function crateHushGp(flags: Record<string, boolean | undefined>): number {
  let cost =
    flags.green_hand_customer_rate || flags.green_hand_vex_bought_off
      ? CRATE_HUSH_CUSTOMER
      : CRATE_HUSH_BASE;
  if (flags.mc_took_altar_gold && !flags.mc_altar_coins_washed) {
    cost = Math.max(cost, CRATE_HUSH_ALTAR);
  }
  if (flags.green_hand_safe_passage || flags.mc_helped_bandit) {
    cost = Math.max(6, cost - 3);
  }
  return cost;
}

export function vexHushGp(flags: Record<string, boolean | undefined>): number {
  let cost = flags.green_hand_customer_rate ? VEX_HUSH_CUSTOMER : VEX_HUSH_BASE;
  if (flags.mc_took_altar_gold && !flags.mc_altar_coins_washed) {
    cost = Math.max(cost, VEX_HUSH_ALTAR);
  }
  if (flags.green_hand_safe_passage) {
    cost = Math.max(8, cost - 4);
  }
  return cost;
}

export function riverPayoffGp(flags: Record<string, boolean | undefined>): number {
  if (flags.mc_helped_bandit || flags.green_hand_camp_fallout_deal) {
    return RIVER_PAYOFF_MERCY;
  }
  if (flags.green_hand_camp_fallout_fought || flags.broken_moon_sera_defeated) {
    return RIVER_PAYOFF_HEAT;
  }
  return RIVER_PAYOFF_BASE;
}

export function falloutPayoffGp(flags: Record<string, boolean | undefined>): number {
  let cost: number;
  if (flags.mc_helped_bandit) {
    cost = FALLOUT_PAYOFF_MERCY;
  } else if (flags.soft_ledger_cut_heat || flags.broken_moon_sera_defeated) {
    cost = FALLOUT_PAYOFF_HEAT;
  } else {
    cost = FALLOUT_PAYOFF_BASE;
  }
  if (flags.mc_took_altar_gold && !flags.mc_altar_coins_washed) {
    cost = Math.max(cost, FALLOUT_PAYOFF_HEAT);
  }
  return cost;
}