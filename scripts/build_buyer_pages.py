#!/usr/bin/env python3
"""Generate useful English buying guides from the existing catalog; never rebuild products.js."""
import argparse, html, json, re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
GROUPS={
 'bolt-seals':('Bolt seals','Bolt Seal Series','Compare bolt seal models for container doors and other compatible locking points. Start with the closing dimensions, identification requirements and documentation your customer needs.', ['Confirm the pin and locking-body dimensions against the actual hasp.','Specify sequential numbers, logo artwork and required color.','For a high-security application, request the test documentation applicable to the exact model and production source.']),
 'cable-seals':('Cable seals','Cable Seal Series','Compare cable seal models by cable diameter, working length and the locking points they need to pass through. The models in this category are offered through special sourcing; current specifications and availability need confirmation.', ['Measure the opening and required cable length before selecting a model.','Check the quoted tensile performance and removal method for the intended application.','Include numbering, marking and any test-document requirements in your inquiry.']),
 'plastic-seals':('Plastic seals','Plastic Seal Series','Browse plastic seal models for bags, closures and other applications that call for visible identification. Choose a model around the closure dimensions and inspection process, then confirm the specifications with sales.', ['Check usable length, strap width and the size of the locking aperture.','Specify whether the seal must be removed by hand or with a tool; confirm model suitability.','Describe any barcode, serial number, color or logo requirements.']),
 'meter-seals':('Meter seals','Meter Seal Series','Compare models cataloged as meter seals for metering and equipment applications. Share the fastening points and installation method so the quotation can address the actual fit.', ['Provide the opening dimensions and any wire specification.','State installation access, removal procedure and environmental conditions.','Ask for the marking options and documentation required by the equipment operator.']),
 'metal-seals':('Metal seals','Metal Seal Series','Explore metal seal models in the Tianseal catalog. Use the product pages to compare the supplied reference information and send the closure dimensions with your inquiry.', ['Specify the closure, seal dimensions and any installation tool requirements.','Confirm material, marking area and the inspection procedure.','Ask sales to confirm current packing and availability for the selected model.']),
 'padlock-seals':('Padlock seals','Padlock Seal Series','Compare the padlock seal models offered through special sourcing. Confirm shackle fit, marking and operating requirements before deciding on a model.', ['Measure the aperture and required shackle clearance.','Explain how the seal will be installed, inspected and removed.','Confirm manufacturing source, minimum order quantity and lead time for the order.']),
 'other-security-seals':('Other security seals','Security Seal Series','Browse additional security seal models that the existing catalog does not assign to a more specific family. Share your application or a reference model so sales can help clarify suitability.', ['Describe what you need to close, identify or inspect.','Provide dimensions or an existing model reference rather than choosing by appearance alone.','Confirm product family, specifications and documentation before ordering.'])
}
def catalog():
 text=(ROOT/'products.js').read_text();return json.loads(text[text.index('['):].strip().rstrip(';'))
def shell(title,description,body,prefix=''):
 e=html.escape
 return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} | Tianseal</title><meta name="description" content="{e(description,quote=True)}">
<link rel="stylesheet" href="{prefix}styles.css"><link rel="stylesheet" href="{prefix}buyer-guides.css">
</head><body class="buyer-guide">
<header class="site-header"><div class="container guide-nav"><a class="brand" href="{prefix}index.html"><img class="brand-logo" src="{prefix}images/tianseal-logo.png" alt="Tianseal International Inc"></a><nav aria-label="Main navigation"><a href="{prefix}index.html#products">Full catalog</a><a href="{prefix}distributors.html">For distributors</a><a class="button button-primary" href="{prefix}index.html#contact">Request a quote</a></nav></div></header>
<main class="container guide-main">{body}</main><footer class="site-footer"><div class="container"><p>Tianseal International Inc · Security seals</p><a href="{prefix}index.html#contact">Contact sales</a> · <a href="{prefix}index.html#certificates">Quality documentation</a></div></footer></body></html>
'''
def generate():
 e=html.escape;items=catalog();out={}
 for slug,(name,family,intro,checks) in GROUPS.items():
  group=[p for p in items if p['category']==family]
  cards=[]
  for p in group:
   label='Special sourcing · confirm current terms' if p.get('sourceType')=='special' else 'Regular catalog model · confirm specifications'
   cards.append(f'<article class="guide-card"><a href="../{e(p["detailPage"])}"><img loading="lazy" src="../{e(p["image"])}" alt="{e(p["model"])} {e(name.lower())} catalog image"><h3>{e(p["model"])}</h3></a><p>{label}</p><a href="../{e(p["detailPage"])}">View model details →</a></article>')
  checklist=''.join('<li>'+e(x)+'</li>' for x in checks)
  others=''.join(f'<a href="{s}.html">{e(v[0])}</a>' for s,v in GROUPS.items() if s!=slug)
  body=f'''<nav class="guide-breadcrumb" aria-label="Breadcrumb"><a href="../index.html">Home</a> / {e(name)}</nav>
<section class="guide-intro"><p class="eyebrow dark">PRODUCT BUYING GUIDE</p><h1>{e(name)} for business buyers</h1><p>{e(intro)}</p><a class="button button-primary" href="../index.html#contact">Discuss your requirements</a></section>
<section class="guide-advice"><h2>What to specify in your inquiry</h2><ul>{checklist}</ul><p>Ask for current specifications and documentation for the exact model. A catalog reference does not establish certification for every product or order.</p></section>
<section><div class="guide-section-heading"><h2>Compare {len(group)} catalog models</h2><a href="../distributors.html">Buying for resale?</a></div><p>Regular catalog and special-sourcing labels are retained below. Availability, MOQ, lead time and customization are confirmed before quotation.</p><div class="guide-grid">{''.join(cards)}</div></section>
<section class="guide-advice"><h2>Request a comparable quotation</h2><p>Send the model, quantity, delivery country, required date and marking requirements. If you are comparing alternatives, include the dimensions and documentation that matter to your customer.</p><a class="button button-primary" href="../index.html#contact">Send a product inquiry</a></section>
<nav class="guide-links" aria-label="Other product categories">{others}</nav>'''
  out['categories/'+slug+'.html']=shell(name+' supplier & product comparison','Compare Tianseal '+name.lower()+' models, sourcing status and selection criteria. Request current specifications, customization options and a quotation.',body,'../')
 links=''.join(f'<a href="categories/{s}.html">{e(v[0])} →</a>' for s,v in GROUPS.items())
 body=f'''<nav class="guide-breadcrumb" aria-label="Breadcrumb"><a href="index.html">Home</a> / Distributors &amp; importers</nav>
<section class="guide-intro"><p class="eyebrow dark">BUSINESS INQUIRIES</p><h1>Security seals for distributors and importers</h1><p>Building a seal range for your market or comparing a second source? Explore Tianseal's regular catalog and special-sourcing models, then send your product and delivery requirements for review.</p><a class="button button-primary" href="index.html#contact">Discuss a distributor inquiry</a></section>
<section class="guide-advice"><h2>Start with your customers' application</h2><p>Choose a product family, identify the closure dimensions and describe how the seal will be installed and inspected. Model pages provide the available catalog reference information; sales confirms the details for your quotation.</p><nav class="guide-links" aria-label="Product categories">{links}</nav></section>
<section class="guide-grid guide-steps"><article class="guide-card"><h2>1. Define the range</h2><p>List the models or product families, order quantities, intended market and any existing reference products.</p></article><article class="guide-card"><h2>2. Specify identification</h2><p>Describe serial numbering, color, logo or barcode requirements. Ask which options are available for each model.</p></article><article class="guide-card"><h2>3. Confirm the order terms</h2><p>Request current MOQ, packing, manufacturing source, availability, lead time and delivery terms. Sample availability and costs must be confirmed.</p></article></section>
<section class="guide-advice"><h2>Documentation before commitment</h2><p>If your customer requires a particular test report or certification, identify it in your inquiry. Confirm the model, certificate holder, scope and validity with sales. Special-sourcing models may have different manufacturers and commercial terms.</p><a href="index.html#certificates">Review our documentation information →</a></section>
<section class="guide-advice"><h2>Your quotation checklist</h2><ul><li>Company name and delivery country / city</li><li>Models or application, dimensions and quantities</li><li>Required date, packing and marking requirements</li><li>Test reports or customer-specific documentation needed</li></ul><p>This page invites business inquiries. Distributor appointment, exclusivity, credit and discounts are not automatic and require a separate agreement.</p><a class="button button-primary" href="index.html#contact">Request a quotation</a></section>'''
 out['distributors.html']=shell('Security seals for distributors & importers','Explore Tianseal security seals for resale. Compare product families and request current MOQ, customization, packing and export quotation details.',body)
 return out
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
 # Search metadata is owned by build_search.py, not this generator.
 changed=[]
 for name,text in generate().items():
  p=ROOT/name;existing=p.read_text() if p.exists() else ''
  existing=re.sub(r'  <!-- search metadata -->\n.*?  <!-- /search metadata -->\n','',existing,flags=re.S)
  if existing!=text:
   changed.append(name)
   if not args.check:p.parent.mkdir(exist_ok=True);p.write_text(text)
 if args.check and changed:raise SystemExit('Stale buyer pages: '+', '.join(changed))
 print(str(len(generate()))+' buyer pages; '+str(len(changed))+' '+('stale' if args.check else 'updated'))
