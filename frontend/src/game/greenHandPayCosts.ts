/** Mirrors `app/engine/green_hand_arc.TOLL_GOLD_GP` and `broken_moon_wharf.crate_hush_gp`. */

export const GREEN_HAND_LANDING_TOLL_GP = 8;

const CRATE_HUSH_BASE = 16;
const CRATE_HUSH_CUSTOMER = 10;
const CRATE_HUSH_ALTAR = 22;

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