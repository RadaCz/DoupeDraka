import { useEffect, useState } from 'react';

/** Chapter One mobile play column (matches layout SOT 320–430px). */
export const MOBILE_PLAY_MAX_WIDTH_PX = 430;

/** Play feed shows one loud latest beat; older beats sit in a folded block. */
export function useMobilePlayLatestPrimary(): boolean {
  const [mobile, setMobile] = useState(
    () => typeof window !== 'undefined' && window.innerWidth <= MOBILE_PLAY_MAX_WIDTH_PX,
  );
  useEffect(() => {
    const sync = () => setMobile(window.innerWidth <= MOBILE_PLAY_MAX_WIDTH_PX);
    sync();
    window.addEventListener('resize', sync);
    return () => window.removeEventListener('resize', sync);
  }, []);
  return mobile;
}