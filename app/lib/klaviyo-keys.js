// Which Klaviyo private key to use for a shop. Each store has its own Klaviyo account, so a key
// must never be used for another store's customers.
//
//   KLAVIYO_PRIVATE_KEY_<HANDLE>   key for one shop. <HANDLE> is the myshopify handle in upper case
//                                   with non-alphanumerics as "_", e.g. uk-spotlight-oral-care.myshopify.com
//                                   → KLAVIYO_PRIVATE_KEY_UK_SPOTLIGHT_ORAL_CARE
//   KLAVIYO_PRIVATE_KEY            legacy single key. Used only for the shop named in
//                                   KLAVIYO_PRIVATE_KEY_SHOP, or for every shop when that is unset
//                                   (single-store dev/staging).

export function shopKeyName(shop) {
  const handle = String(shop ?? "")
    .toLowerCase()
    .replace(/\.myshopify\.com$/, "");
  return `KLAVIYO_PRIVATE_KEY_${handle.toUpperCase().replace(/[^A-Z0-9]+/g, "_")}`;
}

/** The key for `shop`, or null when that shop has no Klaviyo key (sending is then skipped). */
export function klaviyoKeyFor(shop, env = process.env) {
  const own = env[shopKeyName(shop)];
  if (own) return own;
  const legacy = env.KLAVIYO_PRIVATE_KEY;
  if (!legacy) return null;
  const legacyShop = env.KLAVIYO_PRIVATE_KEY_SHOP;
  if (!legacyShop) return legacy;
  return legacyShop.trim().toLowerCase() === String(shop ?? "").toLowerCase() ? legacy : null;
}
