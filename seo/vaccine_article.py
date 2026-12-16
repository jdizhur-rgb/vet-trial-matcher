#!/usr/bin/env python3
"""Generate the owner-facing canine cancer vaccine article and add it to Articles."""
from __future__ import annotations

import json
from pathlib import Path

import generate_seo as g
from site_config import SITE

FINDER = g.FINDER.rstrip('/')

VACCINE_CSS = r'''
.vaccine-accordions{margin:24px 0 28px}
.vaccine-accordion{border:1px solid #d6e1e9;border-radius:10px;background:#fff;margin:10px 0;overflow:hidden}
.vaccine-accordion summary{cursor:pointer;list-style:none;padding:15px 17px;font-weight:700;color:#315f7d;line-height:1.35;position:relative;padding-right:42px}
.vaccine-accordion summary::-webkit-details-marker{display:none}
.vaccine-accordion summary:after{content:'+';position:absolute;right:17px;top:11px;font-size:24px;font-weight:400;color:#6b8293}
.vaccine-accordion[open] summary:after{content:'−'}
.vaccine-accordion[open] summary{border-bottom:1px solid #e2e8ed;background:#f8fbfd}
.vaccine-accordion .accordion-body{padding:4px 17px 16px}
.vaccine-accordion .accordion-body p{margin:12px 0}
.vaccine-status{font-size:.9rem;color:#52677b}
.vaccine-status strong{color:#315f7d}
.article-note{padding:14px 16px;border-left:3px solid #91b6cc;background:#f3f8fb;border-radius:6px;margin:18px 0}
@media(max-width:560px){.vaccine-accordion summary{padding:13px 14px;padding-right:38px}.vaccine-accordion summary:after{right:14px}.vaccine-accordion .accordion-body{padding:3px 14px 14px}}
'''

HERO = f"{SITE}/assets/og-cancer-vaccines.jpg"


def _accordion(title: str, body: str) -> str:
    return f'''<details class="vaccine-accordion"><summary>{title}</summary><div class="accordion-body">{body}</div></details>'''


def generate_cancer_vaccine_article(root: Path) -> None:
    """Create the article, link it from the Articles index, and add it to sitemap."""
    url = f'{SITE}/articles/cancer-vaccines/'
    trial_finder = f'{FINDER}/'
    options_finder = f'{SITE}/matcher/advanced/'

    accordions = ''.join([
        _accordion(
            'ONCEPT | Licensed vaccine for oral melanoma',
            '''<p>ONCEPT is a licensed vaccine for dogs with stage II or III oral melanoma. It is given after the tumor in the mouth has been treated with surgery or radiation. It is intended to help control cancer cells that may remain elsewhere in the body. It does not replace treatment of the original tumor.</p>
<p>The vaccine teaches the dog's immune system to recognize tyrosinase, a protein found in melanoma cells. It uses the human version of the protein because it is different enough to attract the immune system, but similar enough for the response to recognize canine melanoma cells too.</p>
<p>The initial course is four doses given two weeks apart, followed by boosters every six months.</p>
<p>The study used for licensing suggested longer survival than a historical control group, but it was not a randomized trial with a concurrent control arm. Later studies have produced mixed results, and a review of the published evidence concluded that a survival benefit remains uncertain. The published numbers should not be read as a promise of a specific survival gain for an individual dog.</p>
<p><a href="https://vettrialfinder.com/articles/oncept-oral-melanoma/">Does ONCEPT help dogs with oral melanoma live longer?</a></p>
<p class="vaccine-status"><strong>Status:</strong> licensed veterinary cancer vaccine. It complements local treatment rather than replacing it.</p>
<p><a href="https://animalhealth.boehringer-ingelheim.com/pets/canine/products/therapeutics/oncept" rel="noopener">Official ONCEPT information</a></p>'''
        ),
        _accordion(
            'Yale / TheraJan | Experimental vaccine for three cancers',
            '''<p>This experimental vaccine is being studied in dogs with <strong>osteosarcoma, hemangiosarcoma, or transitional cell carcinoma, also called bladder or urothelial cancer</strong>. It is not an approved treatment and is available only through participating study sites.</p>
<p>The vaccine was developed by a Yale team led by Mark Mamula and is now being evaluated through TheraJan in a USDA-regulated study. It trains the immune system to recognize two proteins, EGFR and HER2, that can be found on cancer cells.</p>
<p>As of September 2026, the study is open. The individual clinical site decides whether a dog qualifies. Yale and an online trial match cannot make that decision.</p>
<p>The vaccine itself is currently supplied without charge to participating sites and owners. The owner remains responsible for evaluation, testing, and vaccine administration costs because the study is not fully funded.</p>
<p>Canine Cancer Alliance reports that more than 600 dogs have received the vaccine, and its updates include some striking long-term responders. Those individual cases are not proof that another dog will have the same result. The current program is still collecting efficacy data, and USDA has not established the product's safety and efficacy.</p>
<p class="vaccine-status"><strong>Status:</strong> experimental vaccine in an active USDA-regulated clinical study.</p>
<p><a href="https://therajan.com/joomla/" rel="noopener">TheraJan study information</a><br><a href="https://www.ccralliance.org/yale-status" rel="noopener">Current study locations and updates</a></p>'''
        ),
        _accordion(
            'University of Minnesota | Oral melanoma vaccine trial',
            '''<p>The University of Minnesota is testing a new vaccine for dogs with malignant oral melanoma. This is an experimental treatment available only through the clinical trial.</p>
<p>The vaccine uses an adeno-associated virus, or AAV, as a delivery vehicle. The modified virus carries instructions intended to help the immune system recognize the cancer. The study checks dogs for existing antibodies to AAV because those antibodies may interfere with the vaccine.</p>
<p>Dogs must have biopsy-confirmed oral malignant melanoma, at least stage I, be at least one year old, weigh at least 5 kg (11 lb), and meet additional health criteria. Dogs that have already received ONCEPT are excluded. The study also tests for pre-existing neutralizing antibodies to the AAV delivery system.</p>
<p>The protocol includes staging, treatment of the tumor with surgery or radiation when appropriate, vaccination and scheduled follow-up. The study covers trial-related visits and provides up to a $4,000 credit toward local treatment performed at the University of Minnesota Veterinary Medical Center. Costs beyond that credit remain the owner's responsibility.</p>
<p class="vaccine-status"><strong>Status:</strong> active clinical trial, open and enrolling as of September 2026.</p>
<p><a href="https://vetmed.umn.edu/departments/centers-and-programs/clinical-investigation-center/current-clinical-trials/new-vaccine" rel="noopener">University of Minnesota trial page</a></p>'''
        ),
        _accordion(
            'ELIAS Cancer Immunotherapy (ECI) | Osteosarcoma',
            '''<p>ELIAS Cancer Immunotherapy is not simply a vaccine. It is a <strong>vaccine-enhanced adoptive T-cell therapy</strong>. Tumor tissue from the dog is used to make a personalized series of cancer-cell vaccines. The dog's immune cells are then collected, activated outside the body, and returned by infusion.</p>
<p>ECI is distributed under a USDA Autologous Prescription Product license for canine osteosarcoma. It is available through trained oncology centers in the United States, so a dog does not have to enter a trial to receive the licensed product. The full protocol is required. ELIAS specifically states that the vaccine step is not offered by itself.</p>
<p>There are also active studies of ECI combinations. In September 2026, ELIAS lists an enrolling study at the University of Missouri combining ECI with a novel adjuvant after surgery, and a prospective study combining ECI with chemotherapy.</p>
<p>Because the vaccine is manufactured from the dog's tumor, planning must happen before amputation or other treatment that would make usable tumor tissue unavailable.</p>
<p class="vaccine-status"><strong>Status:</strong> USDA-licensed autologous prescription product for canine osteosarcoma, plus active clinical studies of combination protocols.</p>
<p><a href="https://eliasanimalhealth.com/elias-cancer-immunotherapy/" rel="noopener">Official ECI treatment information</a><br><a href="https://eliasanimalhealth.com/available-locations/" rel="noopener">Authorized ECI treatment centers</a><br><a href="https://eliasanimalhealth.com/clinical-studies/" rel="noopener">Current ELIAS clinical studies</a></p>'''
        ),
        _accordion(
            'Personalized vaccines made from the dog\'s own tumor',
            '''<p>Some cancer vaccines are made separately for each dog from tissue removed during surgery. These are called autologous tumor vaccines. If this option is being considered, the oncology team may need to arrange collection and handling of fresh tumor tissue before the operation.</p>
<p>The processed tissue exposes the immune system to material from that dog's cancer. The idea is promising, but <em>personalized</em> does not mean proven to work better. In a small K9-ACV study, 17 of 20 dogs that completed vaccination developed a measurable immune response. A response in a laboratory test does not necessarily mean longer survival.</p>
<p>A 2026 review examined 24 studies of these vaccines in dogs. They were generally well tolerated. The strongest signs of clinical benefit were in lymphoma, while the evidence for many solid tumors was still limited and difficult to compare.</p>
<p>One example is APAVAC/Vaxkit, an autologous vaccine platform used with chemotherapy in canine B-cell lymphoma. Availability and regulatory status differ by product and country, so owners should ask exactly which product is being proposed and what evidence exists for that diagnosis.</p>
<p class="vaccine-status"><strong>Status:</strong> varies by product. Some are veterinarian-directed products; others remain investigational.</p>
<p><a href="https://vaxkit.com/" rel="noopener">APAVAC / Vaxkit information</a></p>'''
        ),
        _accordion(
            'Listeria-HER2 | Osteosarcoma vaccine research',
            '''<p>This experimental vaccine has been studied in dogs with osteosarcoma after amputation and chemotherapy. It is a research treatment, not a standard vaccine that an oncologist can routinely order.</p>
<p>The vaccine uses a weakened form of <em>Listeria</em> bacteria to draw the immune system's attention to HER2, a protein found on some cancer cells.</p>
<p>The first study included only 18 dogs. Fifteen developed an immune response to HER2, and comparison with dogs treated previously suggested fewer metastases and longer survival.</p>
<p>A much larger prospective multicenter study then treated 118 dogs. It did <strong>not</strong> show a statistically significant improvement in disease-free interval or overall survival compared with the historical standard-treatment group.</p>
<p>A 2026 pilot study combined palliative radiation with Listeria-HER2 immunotherapy in 15 dogs. Five had notably longer local control and survival associated with certain immune characteristics. That result is interesting, but 15 dogs are not enough to establish a new standard of care.</p>
<p class="vaccine-status"><strong>Status:</strong> experimental research platform, not standard osteosarcoma treatment.</p>'''
        ),
        _accordion(
            'Experimental vaccine | Hemangiosarcoma research',
            '''<p>An experimental vaccine has been studied in 28 dogs with aggressive hemangiosarcoma. The dogs received it after standard surgery and doxorubicin chemotherapy. This vaccine is not currently a routine treatment.</p>
<p>It was made from short pieces of proteins, called peptides, selected to help the immune system recognize the cancer.</p>
<p>The investigators documented tumor-specific immune responses and did not observe serious vaccine-related toxicity. Outcomes were compared with a retrospective group of 32 dogs rather than a randomized concurrent control group.</p>
<p>This is useful evidence that the vaccine can generate an immune response and appears feasible, but it is not enough to treat the approach as established therapy.</p>
<p class="vaccine-status"><strong>Status:</strong> research evidence; not a standard commercially available hemangiosarcoma vaccine.</p>'''
        ),
        _accordion(
            'Can a vaccine prevent cancer? | VACCS research',
            '''<p>Most cancer vaccines are given after a dog already has cancer. The VACCS project asked a different question: could a vaccine reduce the chance of cancer developing in a healthy dog?</p>
<p>The Vaccination Against Canine Cancer Study (VACCS) enrolled 804 healthy dogs in a randomized, placebo-controlled study. Its purpose was to test a multivalent vaccine before cancer appeared and then follow the dogs for cancer development over time.</p>
<p>This is fundamentally different from ONCEPT, the Yale vaccine, or an autologous tumor vaccine. There is currently no universal preventive cancer vaccine available for dogs in routine veterinary practice.</p>
<p class="vaccine-status"><strong>Status:</strong> prevention research, not an available routine vaccine.</p>'''
        ),
    ])

    body = f'''<article class="article-page"><h1>Cancer Vaccines for Dogs</h1>
<p class="article-deck">Cancer vaccines are already part of veterinary oncology, but the word <em>vaccine</em> covers very different treatments. One is licensed for oral melanoma. Some are personalized from a dog's own tumor. Others are available only through clinical trials.</p>
<figure class="article-hero"><img src="{HERO}" alt="Illustration for an article about canine cancer vaccines" width="1200" height="630"><figcaption>Vet Cancer Care Finder illustration.</figcaption></figure>
<p>Unlike routine vaccines against infectious disease, most cancer vaccines are not given to prevent cancer. They are used after a tumor has been diagnosed. Their goal is to help the immune system recognize tumor-associated targets and attack cancer cells more effectively.</p>
<p>That does not make every cancer vaccine interchangeable. The diagnosis, stage, previous treatment, available tumor tissue, and the exact vaccine all matter.</p>
<div class="article-note"><strong>One useful question before anything else:</strong> Is this a licensed treatment, a veterinarian-directed product, or an experimental vaccine available only through a clinical study?</div>
<div class="vaccine-accordions">{accordions}</div>
<h2>Can a cancer vaccine replace surgery, chemotherapy, or radiation?</h2>
<p>Usually not. Most therapeutic vaccines have been studied as an addition to local treatment or systemic therapy, or after the visible tumor has been removed. ONCEPT, for example, is used after local control of oral melanoma. The Minnesota melanoma trial also includes local treatment. ELIAS ECI is a multi-step treatment built around tumor removal and immune-cell therapy.</p>
<p>If a vaccine is being proposed <em>instead of</em> standard treatment, ask whether that exact strategy has been studied for the same cancer and stage.</p>
<h2>What to ask the veterinary oncologist</h2>
<ul><li>What is the exact name of the vaccine or immunotherapy?</li><li>Is it licensed, used under a veterinary prescription product pathway, off-label, or experimental?</li><li>Is there published evidence for this cancer type and stage?</li><li>How many dogs were included, and was there a concurrent control group?</li><li>Did the study measure survival or tumor control, or only an immune response?</li><li>Does the vaccine supplement standard treatment or replace any part of it?</li><li>Does fresh tumor tissue need to be saved before surgery?</li><li>Is there an active clinical trial my dog may qualify for?</li><li>Which costs are covered by the study and which remain the owner's responsibility?</li><li>What adverse effects have been reported?</li></ul>
<h2>Find a vaccine, study, or treatment center</h2>
<p>Trial status and participating hospitals change. A study that is open today may close, and new vaccine studies may appear.</p>
<div class="article-cta"><a href="{trial_finder}">Search current veterinary cancer trials in Vet Cancer Care Finder</a></div>
<p>For treatments that can be offered outside a conventional clinical trial, including selected advanced immunotherapies, use the treatment-options section as a starting point and confirm current availability directly with the oncology center.</p>
<div class="article-cta"><a href="{options_finder}">Search other oncology treatment options and centers</a></div>
<p>A preliminary match in Vet Cancer Care Finder is not final eligibility. The treating or research team makes that decision after reviewing the medical record.</p>
<h2>The bottom line</h2>
<p>There is no single "cancer vaccine." ONCEPT is a licensed melanoma vaccine. ELIAS ECI includes a personalized vaccine as part of a licensed multi-step cell therapy. Yale/TheraJan and the University of Minnesota are testing different vaccine strategies in active studies. Other platforms remain research tools whose early results still need confirmation.</p>
<p>The useful question is not whether cancer vaccines work in general. It is whether a particular vaccine has meaningful evidence for a particular dog, cancer, stage, and treatment plan.</p>
<div class="article-byline"><p><strong>Reviewed and edited by:</strong> <a href="{SITE}/about/" rel="author">Yuliia Dizhur</a>, Founder of Vet Cancer Care Finder</p><p><strong>Published:</strong> September 13, 2026</p><p><strong>Last updated:</strong> September 13, 2026</p><p>Yuliia Dizhur is the founder of Vet Cancer Care Finder and a dog owner with extensive firsthand experience of canine cancer. She edits practical guides using peer-reviewed research, published clinical guidance and information from veterinary hospitals and research teams.</p><p><strong>Editorial disclosure:</strong> Prepared with AI assistance from the sources listed below and reviewed by Yuliia Dizhur. It has not been independently reviewed by a veterinarian and does not replace veterinary advice.</p></div>
<h2>Sources</h2>
<ul class="article-sources">
<li><a href="https://animalhealth.boehringer-ingelheim.com/pets/canine/products/therapeutics/oncept" rel="noopener">Boehringer Ingelheim: ONCEPT Canine Melanoma Vaccine, DNA</a></li>
<li><a href="https://pubmed.ncbi.nlm.nih.gov/36356074/" rel="noopener">Review of the published evidence for ONCEPT</a></li>
<li><a href="https://therajan.com/joomla/" rel="noopener">TheraJan: Canine EGFR/HER2 Peptide Cancer Immunotherapeutic</a></li>
<li><a href="https://www.ccralliance.org/yale-status" rel="noopener">Canine Cancer Alliance: EGFR/HER2 Vaccine Study Status</a></li>
<li><a href="https://vetmed.umn.edu/departments/centers-and-programs/clinical-investigation-center/current-clinical-trials/new-vaccine" rel="noopener">University of Minnesota: AAV vaccine trial for oral melanoma</a></li>
<li><a href="https://www.aphis.usda.gov/veterinary-biologics/product-summaries/691-95a750" rel="noopener">USDA APHIS: ELIAS Autologous Prescription Product</a></li>
<li><a href="https://eliasanimalhealth.com/elias-cancer-immunotherapy/" rel="noopener">ELIAS Cancer Immunotherapy: treatment information</a></li>
<li><a href="https://pubmed.ncbi.nlm.nih.gov/27863558/" rel="noopener">Autologous cancer vaccine pilot study</a></li>
<li><a href="https://pubmed.ncbi.nlm.nih.gov/42284812/" rel="noopener">2026 systematic review of autologous tumor vaccines in dogs</a></li>
<li><a href="https://pubmed.ncbi.nlm.nih.gov/26994144/" rel="noopener">Phase I Listeria-HER2 osteosarcoma study</a></li>
<li><a href="https://pubmed.ncbi.nlm.nih.gov/39955616/" rel="noopener">Multicenter Listeria-HER2 osteosarcoma study</a></li>
<li><a href="https://pubmed.ncbi.nlm.nih.gov/42291138/" rel="noopener">2026 radiation plus Listeria-HER2 pilot study</a></li>
<li><a href="https://pubmed.ncbi.nlm.nih.gov/37686485/" rel="noopener">Hemangiosarcoma peptide vaccine Phase II study</a></li>
<li><a href="https://pubmed.ncbi.nlm.nih.gov/38056066/" rel="noopener">Vaccination Against Canine Cancer Study (VACCS)</a></li>
<li><a href="https://www.vet.upenn.edu/research/research-laboratories/mason-immunotherapy-research-laboratory/our-research/" rel="noopener">University of Pennsylvania School of Veterinary Medicine: Mason Immunotherapy Research Laboratory</a></li>
</ul></article>'''

    dest = root / 'articles' / 'cancer-vaccines'
    dest.mkdir(parents=True, exist_ok=True)
    rendered = g.page(
        'Cancer Vaccines for Dogs | Vet Cancer Care Finder',
        'A practical guide to licensed and experimental cancer vaccines for dogs, including ONCEPT, Yale EGFR/HER2, ELIAS ECI and active vaccine trials.',
        body,
        url,
    )
    rendered = rendered.replace('</style>', VACCINE_CSS + '</style>', 1)
    social = f'''<meta property="og:type" content="article"><meta property="og:site_name" content="Vet Cancer Care Finder"><meta property="og:title" content="Cancer Vaccines for Dogs"><meta property="og:description" content="What is licensed, what remains experimental, and which veterinary cancer vaccine studies are enrolling."><meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/assets/og-cancer-vaccines.jpg"><meta property="og:image:secure_url" content="{SITE}/assets/og-cancer-vaccines.jpg"><meta property="og:image:type" content="image/jpeg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Cancer vaccines for dogs"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="Cancer Vaccines for Dogs"><meta name="twitter:description" content="What is available, what is experimental, and which studies are enrolling."><meta name="twitter:image" content="{SITE}/assets/og-cancer-vaccines.jpg">'''
    rendered = rendered.replace('</head>', social + '</head>', 1)
    schema = {
        '@context': 'https://schema.org',
        '@type': 'Article',
        'headline': 'Cancer Vaccines for Dogs',
        'image': [HERO],
        'datePublished': '2026-09-13',
        'dateModified': '2026-09-13',
        'author': {
            '@type': 'Person',
            'name': 'Yuliia Dizhur',
            'url': f'{SITE}/about/',
            'jobTitle': 'Founder of Vet Cancer Care Finder',
        },
        'publisher': {'@type': 'Organization', 'name': 'Vet Cancer Care Finder', 'url': f'{SITE}/'},
        'mainEntityOfPage': url,
    }
    rendered = rendered.replace('</head>', f'<script type="application/ld+json">{json.dumps(schema)}</script></head>', 1)
    (dest / 'index.html').write_text(rendered, encoding='utf-8')

    article_index = root / 'articles' / 'index.html'
    if article_index.exists():
        text = article_index.read_text(encoding='utf-8')
        card = f'''<a class="directory-card" href="{url}"><strong>Cancer Vaccines for Dogs</strong><span>ONCEPT, Yale EGFR/HER2, personalized vaccines, active trials and what the evidence actually shows.</span></a>'''
        if url not in text:
            marker = '</div>'
            grid_start = text.find('<div class="directory-grid">')
            if grid_start >= 0:
                grid_end = text.find(marker, grid_start)
                if grid_end >= 0:
                    text = text[:grid_end] + card + text[grid_end:]
                    article_index.write_text(text, encoding='utf-8')

    sitemap = root / 'sitemap.xml'
    if sitemap.exists():
        text = sitemap.read_text(encoding='utf-8')
        if url not in text:
            text = text.replace('</urlset>', f'<url><loc>{g.esc(url)}</loc></url>\n</urlset>')
            sitemap.write_text(text, encoding='utf-8')
