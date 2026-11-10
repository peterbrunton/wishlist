import { test } from "node:test";
import assert from "node:assert/strict";
import { klaviyoKeyFor, shopKeyName } from "./klaviyo-keys.js";

const EU = "spotlight-oral-care.myshopify.com";
const UK = "uk-spotlight-oral-care.myshopify.com";

test("shopKeyName turns the myshopify handle into an env name", () => {
  assert.equal(shopKeyName(EU), "KLAVIYO_PRIVATE_KEY_SPOTLIGHT_ORAL_CARE");
  assert.equal(shopKeyName(UK), "KLAVIYO_PRIVATE_KEY_UK_SPOTLIGHT_ORAL_CARE");
});

test("a shop's own key wins", () => {
  const env = { KLAVIYO_PRIVATE_KEY: "eu", KLAVIYO_PRIVATE_KEY_UK_SPOTLIGHT_ORAL_CARE: "uk" };
  assert.equal(klaviyoKeyFor(UK, env), "uk");
});

test("legacy key is only used for its named shop", () => {
  const env = { KLAVIYO_PRIVATE_KEY: "eu", KLAVIYO_PRIVATE_KEY_SHOP: EU };
  assert.equal(klaviyoKeyFor(EU, env), "eu");
  assert.equal(klaviyoKeyFor(UK, env), null);
});

test("legacy key without a named shop applies to any shop (single-store dev)", () => {
  assert.equal(klaviyoKeyFor(UK, { KLAVIYO_PRIVATE_KEY: "k" }), "k");
  assert.equal(klaviyoKeyFor(UK, {}), null);
});
