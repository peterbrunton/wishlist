"""Builds the UK wishlist email templates from the EU ones (Klaviyo EU: UyyCUV, Xwpmjg, X7BJ9Z).

Changes vs EU: links go to uk.spotlightoralcare.com, prices show £ for GBP, names say (UK).
Writes one JSON body per template (Klaviyo "Create Template", revision 2026-10-15) into ./out.
"""
import json
import os

SITE = "https://uk.spotlightoralcare.com"
FONT = "'Roboto Condensed', Geneva, Tahoma, Verdana, sans-serif"
# Brand images are public URLs in the EU Klaviyo image library; they render in any account.
LOGO = "https://d3k81ch9hvuctc.cloudfront.net/company/Vqfqg4/images/50c0d937-0509-4595-9937-1b9def22a923.png"
FOOTER_IMG = "https://d3k81ch9hvuctc.cloudfront.net/company/Vqfqg4/images/7c8aaf5c-22aa-411f-8f6a-c4b8414759aa.png"


def money(var, field):
    """£12.34 for GBP, otherwise '12.34 XXX'."""
    return (
        f"{{% if {var}.Currency == 'GBP' %}}£{{{{ {var}.{field}|floatformat:2 }}}}"
        f"{{% else %}}{{{{ {var}.{field}|floatformat:2 }}}} {{{{ {var}.Currency }}}}{{% endif %}}"
    )


def page(title, preheader, intro_html, body_rows, footnote):
    socials = "".join(
        f'<a href="{href}" style="display:inline-block;padding:0 5px;"><img alt="{alt}" '
        f'src="https://cdn.klaviyomail.com/assets/email/buttons/subtle/{icon}_96.png" '
        f'style="display:inline-block;width:32px;" width="32"/></a>\n'
        for href, alt, icon in [
            ("https://www.tiktok.com/@spotlightoralcare", "TikTok", "tiktok"),
            ("https://www.instagram.com/spotlight_oral_care/", "Instagram", "instagram"),
            ("https://www.facebook.com/SpotlightOralCare/", "Facebook", "facebook"),
            ("https://www.youtube.com/channel/UCbAU5JfsCT1HYwji_YHBUyw", "YouTube", "youtube"),
        ]
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta content="width=device-width, initial-scale=1" name="viewport"/>
<title>{title}</title>
<style>body {{ margin: 0; padding: 0; background: #fff; -webkit-text-size-adjust: 100% }}
table {{ border-collapse: collapse }}
img {{ border: 0; display: block; height: auto; max-width: 100% }}
a {{ color: #1A1A1A }}
@media only screen and (max-width: 480px) {{
  .px {{ padding-left: 18px !important; padding-right: 18px !important }}
  .h1 {{ font-size: 28px !important }}
}}</style></head>
<body style="margin:0;padding:0;background:#ffffff;">
<div style="display:none;max-height:0;overflow:hidden;">{preheader}&zwnj; &zwnj; &zwnj; &zwnj; &zwnj; &zwnj; </div>
<table cellpadding="0" cellspacing="0" role="presentation" style="background:#F6F6F6;" width="100%">
<tr><td align="center">
<table cellpadding="0" cellspacing="0" role="presentation" style="width:100%;max-width:600px;background:#ffffff;" width="600">
<tr><td>
<a href="{SITE}/"><img alt="Spotlight Oral Care" src="{LOGO}" style="width:100%;" width="600"/></a>
</td></tr>
<tr><td class="px" style="padding:32px 40px 8px 40px;font-family:{FONT};color:#1A1A1A;text-align:center;">
<h1 class="h1" style="margin:0 0 12px 0;font-family:{FONT};font-size:32px;line-height:1.15;font-weight:700;">{title}</h1>
<p style="margin:0;font-size:18px;line-height:1.4;">{intro_html}</p>
</td></tr>
{body_rows}
<tr><td style="border-top:1px solid #e9e9e9;font-size:1px;line-height:1px;"> </td></tr>
<tr><td>
<a href="{SITE}/"><img alt="Made by dentists" src="{FOOTER_IMG}" style="width:100%;" width="600"/></a>
</td></tr>
<tr><td align="center" style="padding:12px 18px;">
{socials}</td></tr>
<tr><td align="center" style="padding:6px 18px 24px 18px;font-family:Arial,Helvetica,sans-serif;font-size:12px;line-height:1.5;color:#1A1A1A;">
<p style="margin:0 0 6px 0;"><em>No longer want to receive these emails? {{% unsubscribe 'Unsubscribe' %}} or <a href="{{% manage_preferences_link %}}" style="color:#1A1A1A;">Manage your preferences</a>.</em></p>
<p style="margin:0;font-size:11px;"><em>{footnote}</em></p>
</td></tr>
</table>
</td></tr>
</table>
</body>
</html>"""


def button(href, label):
    return (
        '<table cellpadding="0" cellspacing="0" role="presentation"><tr>\n'
        '<td align="center" bgcolor="#1A1A1A" style="border-radius:5px;">\n'
        f'<a href="{href}" style="display:inline-block;padding:15px 28px;font-family:{FONT};font-size:16px;'
        'color:#ffffff;text-decoration:none;border-radius:5px;letter-spacing:0.5px;" target="_blank">'
        f"{label}</a>\n</td>\n</tr></table>"
    )


def link(href, label):
    return (
        f'<p style="margin:16px 0 0 0;font-family:{FONT};font-size:15px;line-height:1.4;color:#1A1A1A;">'
        f'<a href="{href}" style="color:#1A1A1A;text-decoration:underline;">{label}</a></p>'
    )


def single_product(price_html):
    return f"""<tr><td align="center" class="px" style="padding:24px 40px 8px 40px;">
  {{% if event.ImageURL %}}
  <a href="{{{{ event.URL }}}}"><img alt="{{{{ event.ProductName|default:'Your saved product' }}}}" src="{{{{ event.ImageURL }}}}" style="width:360px;max-width:100%;border-radius:4px;" width="360"/></a>
  {{% endif %}}
  <p style="margin:16px 0 4px 0;font-family:{FONT};font-size:20px;line-height:1.3;font-weight:700;color:#1A1A1A;">{{{{ event.ProductName|default:'Your saved product' }}}}</p>
  {price_html}
</td></tr>"""


REMINDER_PRICE = (
    f'{{% if event.Price %}}<p style="margin:0;font-family:{FONT};font-size:16px;color:#1A1A1A;">'
    f'{money("event", "Price")}</p>{{% endif %}}'
)
SAVED_NOTE = "Prices shown when you saved this item; the current price on our site applies. Exclusions apply."

reminder1 = page(
    "Saved for you",
    "Your saved pick is waiting for you.",
    "{% if first_name %}Hi {{ first_name }}, you{% else %}You{% endif %} added this to your wishlist. "
    "It's right here whenever you're ready.",
    single_product(REMINDER_PRICE)
    + f"""
<tr><td align="center" style="padding:20px 40px 28px 40px;">
{button("{{ event.URL|default:'" + SITE + "/' }}", "VIEW PRODUCT")}
{link(SITE + "/account", "See your full wishlist")}
</td></tr>""",
    SAVED_NOTE,
)

reminder2 = page(
    "Still on your wishlist",
    "Made by dentists, still on your wishlist.",
    "{% if first_name %}{{ first_name }}, your{% else %}Your{% endif %} saved pick is still waiting. "
    "Made by dentists, for a brighter smile at home.",
    single_product(REMINDER_PRICE)
    + f"""
<tr><td align="center" style="padding:20px 40px 28px 40px;">
{button("{{ event.URL|default:'" + SITE + "/' }}", "SHOP NOW")}
{link(SITE + "/collections/best-sellers", "Or browse our best sellers")}
</td></tr>""",
    SAVED_NOTE,
)

items_rows = f"""<tr><td class="px" style="padding:16px 40px 0 40px;">
{{% for item in event.Items %}}
<table cellpadding="0" cellspacing="0" role="presentation" style="border-bottom:1px solid #e9e9e9;" width="100%">
<tr>
<td style="padding:16px 16px 16px 0;vertical-align:top;" width="140">{{% if item.ImageURL %}}<a href="{{{{ item.URL }}}}"><img alt="{{{{ item.ProductName }}}}" src="{{{{ item.ImageURL }}}}" style="width:124px;border-radius:4px;" width="124"/></a>{{% endif %}}</td>
<td style="padding:16px 0;vertical-align:middle;font-family:{FONT};color:#1A1A1A;">
<p style="margin:0 0 6px 0;font-size:18px;line-height:1.3;font-weight:700;">{{{{ item.ProductName }}}}</p>
<p style="margin:0 0 6px 0;font-size:16px;"><span style="text-decoration:line-through;color:#767676;">{money("item", "OldPrice")}</span>&nbsp; <strong>{money("item", "Price")}</strong></p>
<p style="margin:0 0 10px 0;"><span style="display:inline-block;padding:3px 9px;border-radius:12px;background:#EDEDED;font-size:13px;">Save {money("item", "Saving")}</span></p>
<a href="{{{{ item.URL }}}}" style="font-size:15px;color:#1A1A1A;text-decoration:underline;">Shop now</a>
</td>
</tr>
</table>
{{% endfor %}}
</td></tr>"""

drop_single_price = (
    f'<p style="margin:0;font-family:{FONT};font-size:18px;color:#1A1A1A;">'
    f'{{% if event.OldPrice %}}<span style="text-decoration:line-through;color:#767676;">{money("event", "OldPrice")}</span>&nbsp; {{% endif %}}'
    f'<strong>{money("event", "Price")}</strong></p>\n'
    f'  {{% if event.Saving %}}<p style="margin:8px 0 0 0;"><span style="display:inline-block;padding:4px 10px;border-radius:12px;'
    f'background:#EDEDED;font-family:{FONT};font-size:14px;color:#1A1A1A;">Save {money("event", "Saving")}</span></p>{{% endif %}}'
)

price_drop = page(
    "Price drop on your wishlist",
    "Something you saved just got cheaper.",
    "Good news{% if first_name %}, {{ first_name }}{% endif %}: {% if event.ItemCount > 1 %}"
    "{{ event.ItemCount }} things you saved are now cheaper.{% else %}something you saved is now cheaper.{% endif %}",
    "{% if event.ItemCount > 1 %}\n"
    + items_rows
    + "\n{% else %}\n"
    + single_product(drop_single_price)
    + "\n{% endif %}\n"
    + f"""<tr><td align="center" style="padding:20px 40px 28px 40px;">
{button("{% if event.ItemCount > 1 %}" + SITE + "/account{% else %}{{ event.URL|default:'" + SITE + "/' }}{% endif %}",
        "{% if event.ItemCount > 1 %}SEE YOUR WISHLIST{% else %}SHOP NOW{% endif %}")}
{link(SITE + "/account", "See your full wishlist")}
</td></tr>""",
    "Price correct when the drop happened; the current price on our site applies. Exclusions apply.",
)

GBP_TEXT = "{% if event.Currency == 'GBP' %}£{{ event.Price|floatformat:2 }}{% else %}{{ event.Price|floatformat:2 }} {{ event.Currency }}{% endif %}"
templates = {
    "reminder1": (
        "Wishlist reminder 1 · Saved for you (UK)",
        reminder1,
        "Saved for you\n\nYou added {{ event.ProductName }} to your wishlist. It's right here whenever you're ready.\n\n"
        f"View product: {{{{ event.URL }}}}\nSee your full wishlist: {SITE}/account\n\nUnsubscribe: {{% unsubscribe_link %}}",
    ),
    "reminder2": (
        "Wishlist reminder 2 · Still on your wishlist (UK)",
        reminder2,
        "Still on your wishlist\n\n{{ event.ProductName }} is still waiting for you.\n\n"
        f"Shop now: {{{{ event.URL }}}}\nBest sellers: {SITE}/collections/best-sellers\n\nUnsubscribe: {{% unsubscribe_link %}}",
    ),
    "price_drop": (
        "Wishlist price drop (UK)",
        price_drop,
        "Price drop on your wishlist\n\n{% if event.ItemCount > 1 %}{% for item in event.Items %}{{ item.ProductName }}: now "
        "{% if item.Currency == 'GBP' %}£{% endif %}{{ item.Price|floatformat:2 }} (was {% if item.Currency == 'GBP' %}£{% endif %}"
        "{{ item.OldPrice|floatformat:2 }}) {{ item.URL }}\n{% endfor %}{% else %}{{ event.ProductName }} is now "
        f"{GBP_TEXT}.\nShop now: {{{{ event.URL }}}}{{% endif %}}\n\nSee your full wishlist: {SITE}/account\n\nUnsubscribe: {{% unsubscribe_link %}}",
    ),
}

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(out, exist_ok=True)
for key, (name, html, text) in templates.items():
    assert "eu.spotlightoralcare.com" not in html + text, key
    assert "€" not in html + text, key
    body = {"data": {"type": "template", "attributes": {"name": name, "editor_type": "CODE", "html": html, "text": text}}}
    with open(os.path.join(out, f"{key}.json"), "w") as fh:
        json.dump(body, fh, ensure_ascii=False)
    print(key, len(html), "chars")
