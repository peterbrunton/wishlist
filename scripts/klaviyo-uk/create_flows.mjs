// Creates the UK wishlist templates and the two flows (as DRAFTS) in the UK Klaviyo account,
// mirroring EU flows Tp9N35 (reminder) and XceYvp (price drop).
//
// Key: read from ~/.config/spotlight/klaviyo-uk-admin-key (never printed). Needs Flows, Templates and
// Metrics full access. Run `python3 build_templates.py` first.
//
//   node create_flows.mjs check     → account name + metric ids (no writes)
//   node create_flows.mjs create    → templates + draft flows
import { readFileSync } from "node:fs";
import { homedir } from "node:os";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const KEY = readFileSync(join(homedir(), ".config/spotlight/klaviyo-uk-admin-key"), "utf8").trim();
const REVISION = "2026-10-15";

async function api(method, path, body) {
  const res = await fetch(`https://a.klaviyo.com/api${path}`, {
    method,
    headers: {
      Authorization: `Klaviyo-API-Key ${KEY}`,
      revision: REVISION,
      Accept: "application/vnd.api+json",
      "Content-Type": "application/vnd.api+json",
    },
    body: body ? JSON.stringify(body) : undefined,
  });
  const text = await res.text();
  const json = text ? JSON.parse(text) : {};
  if (!res.ok) throw new Error(`${method} ${path} → ${res.status}: ${text.slice(0, 600)}`);
  return json;
}

let allMetrics = null;
async function metricId(name) {
  if (!allMetrics) {
    allMetrics = [];
    let path = "/metrics";
    while (path) {
      const r = await api("GET", path);
      allMetrics.push(...(r.data ?? []));
      path = r.links?.next ? r.links.next.replace("https://a.klaviyo.com/api", "") : null;
    }
  }
  const list = allMetrics.filter((m) => m.attributes?.name === name);
  // Prefer the API-source metric (what the app sends), then Shopify for Placed Order.
  const pick =
    list.find((m) => m.attributes?.integration?.key === "api") ??
    list.find((m) => m.attributes?.integration?.key === "shopify") ??
    list[0];
  return { id: pick?.id ?? null, count: list.length, source: pick?.attributes?.integration?.name ?? null };
}

async function check() {
  const acct = await api("GET", "/accounts");
  const out = { account: acct.data?.[0]?.attributes?.contact_information?.organization_name ?? null };
  for (const n of ["Added to Wishlist", "Removed from Wishlist", "Wishlist Price Drop", "Placed Order"]) {
    out[n] = await metricId(n);
  }
  return out;
}

const noOrderSinceStart = (placedOrder) => ({
  conditions: [
    {
      type: "profile-metric",
      metric_id: placedOrder,
      measurement: "count",
      measurement_filter: { type: "numeric", operator: "equals", value: 0 },
      timeframe_filter: { type: "date", operator: "flow-start" },
      metric_filters: null,
    },
  ],
});

function email(tempId, next, { templateId, subject, preview, name }, sender) {
  return {
    temporary_id: tempId,
    type: "send-email",
    data: {
      message: {
        from_email: sender,
        from_label: "Spotlight Oral Care",
        reply_to_email: sender,
        subject_line: subject,
        preview_text: preview,
        template_id: templateId,
        smart_sending_enabled: true,
        transactional: false,
        add_tracking_params: true,
        name,
      },
      status: "draft",
    },
    links: { next },
  };
}

const delay = (tempId, next, days) => ({
  temporary_id: tempId,
  type: "time-delay",
  data: { unit: "days", value: days, timezone: "profile" },
  links: { next },
});

async function createTemplate(file) {
  const body = JSON.parse(readFileSync(join(here, "out", file), "utf8"));
  // Reuse a template with the same name (safe to re-run).
  const name = body.data.attributes.name;
  const found = await api("GET", `/templates?filter=${encodeURIComponent(`equals(name,"${name}")`)}`);
  if (found.data?.length) return found.data[0].id;
  const r = await api("POST", "/templates", body);
  return r.data.id;
}

async function create() {
  const c = await check();
  const EU_IDS = new Set(["Y8dTRb", "TUm6dA", "Sy3p48", "R8GQhP"]);
  const seen = ["Added to Wishlist", "Removed from Wishlist", "Wishlist Price Drop", "Placed Order"].map((n) => c[n].id);
  if (seen.some((id) => EU_IDS.has(id))) throw new Error("These metric ids are the EU account's: refusing to write");
  if (!/\(UK\)/.test(c.account ?? "")) throw new Error(`Not the UK account: ${c.account}`);
  const ids = Object.fromEntries(
    ["Added to Wishlist", "Removed from Wishlist", "Wishlist Price Drop", "Placed Order"].map((n) => [n, c[n].id]),
  );
  for (const [n, id] of Object.entries(ids)) if (!id) throw new Error(`Missing metric in UK: ${n}`);
  const sender = "hello@spotlightoralcare.com"; // same as the EU flows

  const t1 = await createTemplate("reminder1.json");
  const t2 = await createTemplate("reminder2.json");
  const t3 = await createTemplate("price_drop.json");

  const reminder = await api("POST", "/flows", {
    data: {
      type: "flow",
      attributes: {
        name: "Wishlist reminder (UK)",
        definition: {
          triggers: [{ type: "metric", id: ids["Added to Wishlist"] }],
          profile_filter: {
            condition_groups: [noOrderSinceStart(ids["Placed Order"]), noOrderSinceStart(ids["Removed from Wishlist"])],
          },
          actions: [
            delay("d1", "e1", 1),
            email("e1", "d2", { templateId: t1, subject: "Still thinking about {{ event.ProductName|default:'it' }}?", preview: "Your saved pick is waiting for you.", name: "Wishlist reminder 1 · Saved for you" }, sender),
            delay("d2", "e2", 6),
            email("e2", null, { templateId: t2, subject: "It's still on your wishlist", preview: "Ready when you are.", name: "Wishlist reminder 2 · Still on your wishlist" }, sender),
          ],
          entry_action_id: "d1",
          reentry_criteria: { duration: 2, unit: "week" },
        },
      },
    },
  });

  const drop = await api("POST", "/flows", {
    data: {
      type: "flow",
      attributes: {
        name: "Wishlist price drop (UK)",
        definition: {
          triggers: [{ type: "metric", id: ids["Wishlist Price Drop"] }],
          profile_filter: { condition_groups: [noOrderSinceStart(ids["Placed Order"])] },
          actions: [
            email("p1", null, { templateId: t3, subject: "Price drop: {{ event.ProductName|default:'something on your wishlist' }}", preview: "Something you saved just got cheaper.", name: "Wishlist price drop" }, sender),
          ],
          entry_action_id: "p1",
          reentry_criteria: { duration: 90, unit: "day" },
        },
      },
    },
  });

  return {
    templates: { reminder1: t1, reminder2: t2, price_drop: t3 },
    flows: {
      reminder: { id: reminder.data.id, status: reminder.data.attributes?.status },
      price_drop: { id: drop.data.id, status: drop.data.attributes?.status },
    },
  };
}

const cmd = process.argv[2];
const result = cmd === "create" ? await create() : await check();
console.log(JSON.stringify(result, null, 2));
