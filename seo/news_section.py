#!/usr/bin/env python3
"""Generate the Vet Cancer Care Finder news index and current trial updates."""
# Pages deploy refresh: 2026-09-29 Laverdia

from __future__ import annotations

import json
import shutil
from pathlib import Path

import generate_seo as g
from site_config import SITE
from site_shell import wrap_html

NEWS_URL = f"{SITE}/news/"
VIRGINIA_TECH_STS_SLUG = "virginia-tech-soft-tissue-sarcoma-histotripsy"
VIRGINIA_TECH_STS_URL = f"{NEWS_URL}{VIRGINIA_TECH_STS_SLUG}/"
VIRGINIA_TECH_STS_TITLE = "Virginia Tech recruits dogs for a soft tissue sarcoma histotripsy trial"
VIRGINIA_TECH_STS_COVER = f"{VIRGINIA_TECH_STS_SLUG}.jpg"
VIRGINIA_TECH_STS_OFFICIAL = "https://research.vetmed.vt.edu/clinical-trials/current-studies/developing-a-non-invasive-treatment-for-canine-soft-tissue-sarco.html"
MIDWESTERN_SLUG = "midwestern-canine-cancer-chemotherapy"
CSU_GI_SLUG = "colorado-state-feline-small-cell-gi-lymphoma-radiation"
MIDWESTERN_URL = f"{NEWS_URL}{MIDWESTERN_SLUG}/"
CSU_GI_URL = f"{NEWS_URL}{CSU_GI_SLUG}/"
MIDWESTERN_TITLE = "Midwestern University lists a chemotherapy trial for dogs with five cancer diagnoses"
CSU_GI_TITLE = "Colorado State tests low-dose radiation for feline small-cell GI lymphoma"
MIDWESTERN_COVER = "midwestern-canine-cancer-chemotherapy.jpg"
CSU_GI_COVER = "colorado-state-feline-small-cell-gi-lymphoma-radiation.jpg"
MIDWESTERN_OFFICIAL = "https://www.midwestern.edu/research/CRS/clinical-studies-animals/canine-cancer-chemotherapy-study"
CSU_GI_OFFICIAL = "https://studypages.com/s/radiation-therapy-for-small-cell-gi-lymphoma-in-cats-710678/"
AURELIUS_URL = f"{NEWS_URL}aurelius-t-cell-therapy-b-cell-lymphoma/"
AURELIUS_IMAGE = f"{SITE}/assets/social/aurelius-t-cell-lymphoma.jpg"
MISSOURI_GI_URL = f"{NEWS_URL}missouri-feline-gi-lymphoma-radiation/"
MISSOURI_GI_IMAGE = f"{SITE}/assets/social/missouri-feline-gi-lymphoma.jpg"
MISSOURI_GI_OFFICIAL = "https://vhc.missouri.edu/small-animal-hospital/oncology/clinical-trials/current-clinical-trials/"
MISSOURI_GI_GRANT = "https://everycat.org/grant/ec26s-058-an-integrated-approach-to-high-grade-feline-lymphoma-induction-with-whole-abdominal-radiation-followed-by-cop-dox-chemotherapy-treatment/"
MATCHER_URL = f"{SITE}/matcher/"
CORNELL_URL = f"{NEWS_URL}cornell-smart-start-b-cell-lymphoma/"
NC_STATE_URL = f"{NEWS_URL}nc-state-il12-bladder-cancer-deadline/"
WISCONSIN_URL = f"{NEWS_URL}wisconsin-ptcl-radiopharmaceutical-trial/"
PURDUE_URL = f"{NEWS_URL}purdue-three-cancer-treatment-trials/"
TAIWAN_IL15_URL = f"{NEWS_URL}taiwan-inhaled-il15-lung-metastases/"
BARC_TRIALS_URL = f"{NEWS_URL}barc-dog-cat-cancer-trials/"
PENN_CAR_T_URL = f"{NEWS_URL}penn-car-t-histiocytic-sarcoma/"
LAVERDIA_URL = f"{NEWS_URL}laverdia-canine-lymphoma/"
TAMU_GI_URL = f"{NEWS_URL}texas-am-feline-gi-lymphoma-radiation/"
CANCAN_URL = f"{NEWS_URL}cancan-k9-liquidx-liquid-biopsy/"
CANCAN_FELINE_URL = f"{NEWS_URL}cancan-feline-tumor-sequencing/"
CANCAN_FELINE_IMAGE = f"{SITE}/assets/social/cancan-feline-tissue-core.jpg"
CANOS_URL = f"{NEWS_URL}canos-cancer-blood-test/"
CANOS_IMAGE = "https://www.canos.ai/brand/canos-golden-retriever-v1.1.png"
CANCAN_IMAGE = f"{SITE}/assets/social/cancan-k9-liquidx.png"
REACHGLIO_URL = f"{NEWS_URL}reachglio-canine-glioma-madrid/"
CORNELL_OFFICIAL = "https://www.vet.cornell.edu/hospitals/clinical-trials/smart-start-therapy-canine-b-cell-lymphoma"
NC_STATE_OFFICIAL = "https://cvm.ncsu.edu/clinical-trial/now-enrolling-dogs-with-invasive-bladder-cancer/"
WISCONSIN_OFFICIAL = "https://uwveterinarycare.wisc.edu/veterinary-clinical-studies/oncology/"
PURDUE_ABLATION_OFFICIAL = "https://vet.purdue.edu/wcorc/clinical-trials/tumor-ablation.php"
TAIWAN_IL15_OFFICIAL = "https://www.egah.com.tw/news/%E6%8B%9B%E5%8B%9F%E7%8A%AC%E9%BB%91%E8%89%B2%E7%B4%A0%E7%98%A4%E5%8F%8A%E9%AA%A8%E8%82%89%E7%98%A4%E8%87%A8%E5%BA%8A%E8%A9%A6%E9%A9%97"
TAIWAN_IL15_PHASE1 = "https://jitc.bmj.com/content/10/6/e004493"
TAIWAN_IL15_PHASE2 = "https://www.frontiersin.org/journals/immunology/articles/10.3389/fimmu.2025.1672790/full"
BARC_TRIALS_OFFICIAL = "https://www.barcseattle.com/clinical-trials-index"
PENN_CAR_T_OFFICIAL = "https://www.vet.upenn.edu/research/research-laboratories/atherton-laboratory/"
UF_HS_TRAMETINIB_OFFICIAL = "https://research.vetmed.ufl.edu/phase-ii-open-label-non-randomized-multicenter-clinical-trial-of-trametinib-for-dogs-with-histiocytic-sarcoma/"
LAVERDIA_OFFICIAL = "https://www.dechra-us.com/our-products/us/companion-animal/dog/prescription/laverdia-verdinexor-tablets"
LAVERDIA_SOURCE = "https://www.dechra-us.com/news/2026/september/dechra-brings-laverdia-verdinexor-tablets-the-first-and-only-fda-approved-oral-treatment-for-dogs-diagnosed-with-lymphoma"
FDA_LAVERDIA_FOI = "https://animaldrugsatfda.fda.gov/adafda/app/search/public/document/downloadFoi/17795"
FDA_LAVERDIA_APPROVAL = "https://www.fda.gov/animal-veterinary/cvm-updates/fda-grants-full-approval-first-oral-treatment-lymphoma-dogs"
LAVERDIA_IMAGE = "https://www.dechra-us.com/admin/public/getimage.ashx?AlternativeImage=%2Ffiles%2FImages%2Fplaceholder-image.png&Crop=0&Format=jpg&Image=%2FFiles%2FImages%2FEcom%2FProducts%2FUS%2FLaverdia-Group-Cartons-Bottles_February2026.png&Quality=75&Width=600"
TAMU_GI_OFFICIAL = "https://studypages.com/s/evaluating-whole-abdomen-radiation-therapy-as-a-treatment-for-feline-small-cell-gastrointestinal-lymphoma-358215/"
REACHGLIO_OFFICIAL = "https://veterinarios.hospitalveterinariopuchol.com/blog/reachglio-ensayo-clinico-glioma-perros/"
HOPKINS_GLIOMA_OFFICIAL = "https://www.hopkinsmedicine.org/radiology/veterinarians/clinical-trials"
UCD_CARE_OFFICIAL = "https://studypages.com/s/care-trial-combined-autophagy-inhibition-and-radiation-therapy-to-improve-efficacy-in-canine-glioma-353022/"
PENN_CAR_T_IMAGE = f"{SITE}/assets/social/penn-car-t-histiocytic-sarcoma-1200x630.jpg"
PURDUE_SOCIAL_IMAGE = f"{SITE}/assets/social/purdue-ablation-1200x630.jpg"
BARC_ARTICLE_IMAGE = f"{SITE}/assets/social/barc-dog-cat-cancer-trials.jpg"
BARC_SOCIAL_IMAGE = f"{SITE}/assets/social/barc-dog-cat-cancer-trials-square-safe.jpg"


def add_to_sitemap(root: Path, urls: tuple[str, ...]) -> None:
    sitemap = root / "sitemap.xml"
    if not sitemap.exists():
        raise AssertionError("Sitemap is required before generating news")
    text = sitemap.read_text(encoding="utf-8")
    for url in urls:
        if url not in text:
            text = text.replace("</urlset>", f"<url><loc>{g.esc(url)}</loc></url>\n</urlset>")
    sitemap.write_text(text, encoding="utf-8")


def write_article(root: Path, slug: str, title: str, description: str, body: str, source_name: str, published: str = "September 17, 2026", published_iso: str = "2026-09-17", social_image: str | None = None, social_image_size: tuple[int, int] = (1200, 630), trial_news: bool = True, disclosure: str | None = None) -> None:
    url = f"{NEWS_URL}{slug}/"
    article_dir = root / "news" / slug
    article_dir.mkdir(parents=True, exist_ok=True)
    if disclosure is None:
        disclosure = "Prepared with AI assistance and reviewed by Yuliia Dizhur." + (" Trial eligibility and enrollment decisions are made by the study team." if trial_news else "")
    status_line = f"<p><strong>Recruitment status checked:</strong> {published}</p>" if trial_news else ""
    byline = f'''<div class="article-byline"><p><strong>Published:</strong> {published}</p>{status_line}<p><strong>Source:</strong> {source_name}.</p><p><strong>Editorial disclosure:</strong> {disclosure}</p></div>'''
    page = g.page(f"{title} | Vet Cancer Care Finder", description, f'<article class="article-page news-article">{body}{byline}</article>', url)
    social = f'''<meta property="og:type" content="article"><meta property="og:site_name" content="Vet Cancer Care Finder"><meta property="og:title" content="{g.esc(title)}"><meta property="og:description" content="{g.esc(description)}"><meta property="og:url" content="{url}"><meta name="twitter:card" content="{'summary_large_image' if social_image else 'summary'}"><meta name="twitter:title" content="{g.esc(title)}"><meta name="twitter:description" content="{g.esc(description)}">'''
    if social_image:
        social += f'<meta property="og:image" content="{g.esc(social_image)}"><meta property="og:image:width" content="{social_image_size[0]}"><meta property="og:image:height" content="{social_image_size[1]}"><meta property="og:image:alt" content="Vet Cancer Care Finder news cover"><meta name="twitter:image" content="{g.esc(social_image)}">'
    schema = {"@context": "https://schema.org", "@type": "NewsArticle", "headline": title, "datePublished": published_iso, "dateModified": published_iso, "author": {"@type": "Person", "name": "Yuliia Dizhur", "url": f"{SITE}/about/"}, "publisher": {"@type": "Organization", "name": "Vet Cancer Care Finder", "url": f"{SITE}/"}, "mainEntityOfPage": url}
    page = page.replace("</head>", social + f'<script type="application/ld+json">{json.dumps(schema)}</script></head>', 1)
    (article_dir / "index.html").write_text(wrap_html(page), encoding="utf-8")


DECEMBER_CANINE_NEWS = (
    ('colorado-state-canine-soft-tissue-sarcoma-surgery', 'Colorado State studies an add-on to surgery for dogs with soft tissue sarcoma', 'A Fort Collins study for dogs with removable grade 2 or 3 soft tissue sarcoma lists up to $2,200 toward study surgery.', 'Colorado State University and the AVMA Animal Health Studies Database', 'Golden retriever resting beside a sunlit window', '<p class="eyebrow">Clinical trial · Fort Collins, Colorado</p>\n<h1>Colorado State studies an add-on to surgery for dogs with soft tissue sarcoma</h1>\nVTF_COVER\n<p class="deck">Colorado State University’s Flint Animal Cancer Center is recruiting dogs with grade 2 or 3 soft tissue sarcoma that can be surgically removed. The study asks whether an experimental treatment added to surgery reduces the chance of the tumor returning at the surgical site.</p>\n<p>All dogs enrolled in the randomized study are scheduled for tumor removal. Some receive the experimental add-on and others receive a placebo. The potential benefit under study is local tumor control. The recruitment notice does not show that the add-on prevents spread or helps dogs live longer.</p>\n<h3>Who may qualify and what the study covers</h3>\n<p>The team screens for a biopsy-confirmed tumor no larger than 12 cm that can be removed surgically. Recent cancer treatment, organ function and household safety can affect eligibility. If surgery is already being planned, ask the study team about screening before scheduling the operation.</p>\n<p>Colorado State lists coverage for eligible screening bloodwork, urinalysis and chest X-rays, up to <strong>$2,200 toward study surgery</strong>, and scheduled follow-up. The first consultation, tests to establish the diagnosis, and certain additional or unexpected care are owner expenses under the published terms. Ask the center for an estimate that separates the study contribution from the full cost of surgery.</p>\n<p class="sources"><a href="https://www.csuanimalcancercenter.org/clinical-trial/oncolytic-virus-therapy-to-prevent-recurrence-of-canine-soft-tissue-sarcomas/">Colorado State study page and inquiry form</a> · <a href="https://veterinaryclinicaltrials.org/s/oncolytic-virus-therapy-to-prevent-recurrence-of-canine-soft-tissue-sarcomas-166034/?ref=gallery">AVMA listing VCT26006000</a> · <a href="https://vettrialfinder.com/matcher/">Search trials</a></p>'),
    ('ut-southwestern-canine-focused-ultrasound-trials', 'UT Southwestern lists two focused ultrasound trials for dogs with cancer', 'Two separate Dallas studies use focused ultrasound for dogs with mast cell tumors or melanoma.', 'UT Southwestern and the AVMA Animal Health Studies Database', 'Black-and-tan hound mix against a terracotta wall', '<p class="eyebrow">Clinical trials · Dallas, Texas</p>\n<h1>UT Southwestern lists two focused ultrasound trials for dogs with cancer</h1>\nVTF_COVER\n<p class="deck">Two separate studies at UT Southwestern’s Veterinary Research and Oncology Clinic in Dallas are listed as recruiting in the AVMA registry. One is for dogs with cutaneous mast cell tumors; the other is for dogs with melanoma. Both use focused ultrasound, but the treatments and visit schedules differ.</p>\n<h3>Mast cell tumors: sonodynamic therapy</h3>\n<p>The first study evaluates sonodynamic therapy in dogs with a confirmed, superficial skin mast cell tumor that the team can reach and considers surgically removable. The listing specifies a maximum tumor size of 5 cm and describes three monthly treatment visits and at least one follow-up assessment. The protocol mentions possible partial funding for later tumor removal if it is clinically needed.</p>\n<h3>Melanoma: histotripsy and immunotherapy</h3>\n<p>The second study pairs histotripsy, a form of focused ultrasound that mechanically disrupts tissue at the target, with investigational CD40 immunotherapy. The listing describes five weekly treatment visits and at least one follow-up assessment. It includes selected oral, skin, digit and mucocutaneous melanomas up to 4 cm with a target the team can reach. Neither a local response nor control of metastatic disease is established by a recruitment listing.</p>\n<h3>What to confirm before traveling</h3>\n<p>Both protocols require screening for repeated anesthesia. The registry lists funding after initial screening, but owners should ask about the cost of that first assessment and which additional care, surgery or complications would be covered. The Dallas research coordinator can be reached at <a href="tel:+12146456221">214-645-6221</a> or <a href="mailto:VROC@UTSouthwestern.edu">VROC@UTSouthwestern.edu</a>.</p>\n<p class="sources"><a href="https://veterinaryclinicaltrials.org/s/focused-ultrasound-based-sonodynamic-therapy-sdt-for-canines-with-mast-cell-tumors-mct-498401/?ref=gallery">Mast cell tumor study, VCT26006001</a> · <a href="https://veterinaryclinicaltrials.org/s/focused-ultrasound-based-histotripsy-and-cd40-immunotherapy-for-canine-melanoma-959240/?ref=gallery">Melanoma study, VCT26006002</a> · <a href="https://www.utsouthwestern.edu/departments/radiation-oncology/veterinary-research-oncology-clinic/clinical-trials.html">UT Southwestern clinic</a></p>'),
    ('uw-madison-canine-mast-cell-tumor-chemotherapy', 'UW–Madison studies chemotherapy before mast cell tumor surgery in dogs', 'The Madison study tests chemotherapy before surgery and covers some, but not all, study costs.', 'UW Veterinary Care study flyer and consent form', 'Brown-and-white mixed-breed dog resting on an ivory bench', '<p class="eyebrow">Clinical trial · Madison, Wisconsin</p>\n<h1>UW–Madison studies chemotherapy before mast cell tumor surgery in dogs</h1>\nVTF_COVER\n<p class="deck">UW Veterinary Care is recruiting dogs with a mast cell tumor confirmed by fine-needle aspiration. The study uses a short course of vinblastine and prednisone before planned tumor removal. The tumor has to still be present at screening so the team can measure it.</p>\n<p>The study compares CT scans before and after treatment to assess the tumor’s response and help plan surgery. The protocol lists five visits. The study team checks bloodwork and whether the dog is fit for sedation and surgery. A change on CT would describe the tumor’s response before the operation; it would not by itself establish a lower risk of recurrence.</p>\n<h3>Which costs are covered</h3>\n<p>The published documents list coverage for the presurgical biopsy, one of the three vinblastine treatments, pre-chemotherapy bloodwork, the follow-up CT, and pathology after surgery. They do not list coverage for the first CT, the other two vinblastine treatments, or the operation itself. If you’re considering the study because of cost, ask for an estimate for those items before committing to the visit schedule.</p>\n<p>UW Veterinary Care Clinical Studies: <a href="tel:+16088903484">608-890-3484</a> or <a href="mailto:gilardi2@wisc.edu">gilardi2@wisc.edu</a>.</p>\n<p class="sources"><a href="https://www.vetmed.wisc.edu/wp-content/uploads/2026/11/MCT-Flyer.pdf">UW–Madison study flyer</a> · <a href="https://www.vetmed.wisc.edu/wp-content/uploads/2026/11/K9-MCT-Client-Consent-1.pdf">Study consent and cost details</a> · <a href="https://vettrialfinder.com/matcher/">Search trials</a></p>'),
)


def generate_news_section(root: Path) -> None:
    source_assets = Path(__file__).resolve().parent / "assets" / "social"
    built_assets = root / "assets" / "social"
    built_assets.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source_assets / "missouri-feline-gi-lymphoma.jpg", built_assets / "missouri-feline-gi-lymphoma.jpg")
    for name in ("aurelius-t-cell-lymphoma.jpg", "cancan-feline-tissue-core.jpg", "cancan-k9-liquidx.png", "purdue-ablation-1200x630.jpg", "purdue-ablation-story-1080x1920.jpg", "barc-dog-cat-cancer-trials.jpg", "barc-dog-cat-cancer-trials-square-safe.jpg", "penn-car-t-histiocytic-sarcoma-1200x630.jpg"):
        shutil.copy2(source_assets / name, built_assets / name)
    for name in (VIRGINIA_TECH_STS_COVER, MIDWESTERN_COVER, CSU_GI_COVER):
        shutil.copy2(source_assets / name, built_assets / name)
    december_cards = []
    december_urls = []
    slug = "cancv-dog-cancer-vaccine-australia"
    title = "Australia’s CANCV can use archived tumor tissue to make a personalized vaccine for dogs"
    description = "The pathology lab may still have a usable sample after surgery. What do we know about CANCV and the risk of recurrence?"
    cover_name = f"{slug}.jpg"
    shutil.copy2(source_assets / cover_name, built_assets / cover_name)
    image_url = f"{SITE}/assets/social/{cover_name}"
    body = f'''<p class="eyebrow">Cancer immunotherapy · Australia</p>
<h1>{title}</h1>
<figure style="margin:18px 0 24px"><img src="{image_url}" alt="A dog beside a veterinary exam table as a clinician holds a paraffin tissue block" width="1200" height="800" style="display:block;width:100%;height:auto;border-radius:12px"><figcaption>AI-generated illustration.</figcaption></figure>
<p>By the time an owner hears about a vaccine made from their dog’s own tumor, the surgery may be weeks or months behind them. If the vaccine requires fresh tissue and none was set aside, that can be the end of the conversation.</p>
<p>What caught my attention about the Canine Autologous Nanoparticle Cancer Vaccine (CANCV), developed by Dr. Chris Weir’s Dog Oncology Group in Australia, was the little block of wax the pathology lab may still have on file. The lab embeds tissue in paraffin so it can cut thin sections to examine under a microscope. According to the group, the tumor tissue left in that block can sometimes be used to make the vaccine.</p>
<p>The group also accepts fresh, frozen and formalin-fixed tissue. It reports that a typical eight-dose course requires about 0.2 grams of tumor tissue. The lab extracts proteins from the tumor and combines tumor antigens with calcium-based nanoparticles and substances that stimulate the immune system. The aim is to help the dog’s immune system recognize cancer cells that carry those antigens.</p>
<h2>What would count as evidence that it works?</h2>
<p>Suppose a dog has surgery, receives chemotherapy and starts a vaccine. Six months later, the scans are clear. As an owner, that is exactly the news I want. I would still have no idea whether my dog’s scans would have been just as clear without the vaccine.</p>
<p>For a dog with no detectable disease after surgery, I would want to know how long comparable dogs with the same diagnosis, stage and surgical margins stayed free of recurrence with and without CANCV. I would also want to know how often the tumor grew back at the surgical site and how often it spread elsewhere. A study in dogs with visible metastases could answer a different question by measuring whether those lesions shrank and how long the response lasted.</p>
<p>In 2018, Weir and colleagues reported no serious reactions in 27 dogs with 11 types of cancer who received more than 150 injections in total. The study focused on safety. In his 2024 account of the vaccine’s development, Weir identifies that formulation as the first version, CACV-1. The later CANCV-4 formulation uses a different delivery system. The 2018 study cannot tell us how much, if at all, CANCV-4 reduces the risk of recurrence.</p>
<p>Dog Oncology Group reports encouraging outcomes for several cancers. As of December 15, 2026, I could not find a published controlled study showing that CANCV-4 prolongs survival in dogs with histiocytic sarcoma. The group’s observations in other types of sarcoma cannot answer that question.</p>
<h2>If your dog has already had surgery</h2>
<p>Before asking for a block to be released, ask your oncologist what evidence there is for your dog’s particular cancer and whether the original sample still makes sense if the disease has changed since surgery. The pathologist can check how much tumor is left and whether enough would remain for a second opinion or additional testing.</p>
<p>Dog Oncology Group works through veterinarians in Australia. If you live elsewhere, have your veterinarian confirm that the group can accept the sample and return the vaccine to your country, how long that would take and what the full course would cost before sending any tissue.</p>
<p>Read more about <a href="/articles/cancer-vaccines/">cancer vaccines for dogs</a> and <a href="/articles/surgical-margins-after-tumor-removal/">surgical margins after tumor removal</a>.</p>'''
    sources = ('<a href="https://dogoncologygroup.com.au/">Dog Oncology Group</a>, '
               '<a href="https://cve.edu.au/Common/Uploaded%20files/CT/Canine%20Cancer%20Vaccine%20CnT%206027%20June%202024.pdf">Weir’s 2024 report on CANCV-4 (PDF)</a> and '
               '<a href="https://pubmed.ncbi.nlm.nih.gov/30322015/">the 2018 safety study</a>')
    write_article(root, slug, title, description, body, sources, "December 15, 2026", "2026-12-15",
                  image_url, (1200, 800), trial_news=False, disclosure="Prepared with AI assistance.")
    december_urls.append(f"{NEWS_URL}{slug}/")
    december_cards.append(
        f'<a class="directory-card" href="{NEWS_URL}{slug}/"><strong>{g.esc(title)}</strong>'
        f'<span>December 15, 2026. {g.esc(description)}</span></a>'
    )
    for slug, title, description, source, cover_alt, body in DECEMBER_CANINE_NEWS:
        cover_name = f"{slug}.jpg"
        shutil.copy2(source_assets / cover_name, built_assets / cover_name)
        image_url = f"{SITE}/assets/social/{cover_name}"
        figure = (
            f'<figure style="margin:18px 0 24px"><img src="{image_url}" alt="{g.esc(cover_alt)}" '
            'width="1200" height="800" style="display:block;width:100%;height:auto;border-radius:12px">'
            '<figcaption>AI-generated illustration. The dog is not a study participant.</figcaption></figure>'
        )
        write_article(root, slug, title, description, body.replace("VTF_COVER", figure), source,
                      "December 11, 2026", "2026-12-11", image_url, (1200, 800))
        article_url = f"{NEWS_URL}{slug}/"
        december_urls.append(article_url)
        december_cards.append(
            f'<a class="directory-card" href="{article_url}"><strong>{g.esc(title)}</strong>'
            f'<span>December 11, 2026. {g.esc(description)}</span></a>'
        )
    add_to_sitemap(root, tuple(december_urls))
    december_cards_html = "\n".join(december_cards)
    index_body = f'''<div class="registry-page news-index">
<h1>Veterinary oncology news</h1>
<p class="lead">Newly opened treatment trials, meaningful recruitment changes and other developments that may matter to owners looking for cancer treatment options.</p>
<div class="directory-grid">
{december_cards_html}
<a class="directory-card" href="{VIRGINIA_TECH_STS_URL}"><strong>{VIRGINIA_TECH_STS_TITLE}</strong><span>December 9, 2026. The study covers histotripsy and protocol CT scans and contributes $2,000 toward surgery.</span></a>
<a class="directory-card" href="{CSU_GI_URL}"><strong>{CSU_GI_TITLE}</strong><span>November 9, 2026. Three radiation sessions over three days for cats that have not had chemotherapy for their lymphoma.</span></a>
<a class="directory-card" href="{MIDWESTERN_URL}"><strong>{MIDWESTERN_TITLE}</strong><span>November 9, 2026. Midwestern covers chemotherapy, bloodwork and the physical exam. Previous treatment can rule a dog out.</span></a>
<a class="directory-card" href="{AURELIUS_URL}"><strong>T-cell therapy for canine B-cell lymphoma: results from 82 dogs</strong><span>October 27, 2026. How the treatment uses a dog’s own immune cells, what the study found, and how owners can discuss access through their veterinarian.</span></a>
<a class="directory-card" href="{MISSOURI_GI_URL}"><strong>Missouri recruits cats for radiation followed by chemotherapy for GI lymphoma</strong><span>October 23, 2026. The study tests whole-abdomen radiation before chemotherapy for untreated large-cell intestinal lymphoma; radiation costs are covered.</span></a>
<a class="directory-card" href="{CANCAN_FELINE_URL}"><strong>CanCan launches a tumor sequencing panel for cats</strong><span>October 13, 2026. What the 75-gene tissue test examines, sample requirements, cost and the limits of its treatment suggestions.</span></a>
<a class="directory-card" href="{CANOS_URL}"><strong>Canos studies a blood test for monitoring canine cancer</strong><span>October 10, 2026. How the test looks for cancer-associated DNA patterns and how owners can apply for free testing.</span></a>
<a class="directory-card" href="{CANCAN_URL}"><strong>K9-LiquiDX: looking for canine cancer signals in the blood</strong><span>October 1, 2026. What CanCan’s blood test is offered for, early clinical experience, costs and ordering through your veterinarian.</span></a>
<a class="directory-card" href="{REACHGLIO_URL}"><strong>ReachGlio opens in Madrid for dogs with high-grade glioma</strong><span>September 30, 2026. A new trial combines SNGR-TNF with temozolomide and tackles the same glioma problem from a different angle than current U.S. studies.</span></a>
<a class="directory-card" href="{TAMU_GI_URL}"><strong>Texas A&M opens radiation trial for feline GI lymphoma</strong><span>September 30, 2026. Whole-abdomen radiation is being studied for cats with small-cell GI lymphoma that has relapsed or not responded sufficiently to standard chemotherapy.</span></a>
<a class="directory-card" href="{LAVERDIA_URL}"><strong>How Laverdia works</strong><span>September 29, 2026. An oral FDA-approved treatment for canine lymphoma that can be given at home, but should not be mistaken for an equivalent replacement for CHOP.</span></a>
<a class="directory-card" href="{PENN_CAR_T_URL}"><strong>Penn Vet opens a CAR-T study for dogs with histiocytic sarcoma</strong><span>September 29, 2026. The pilot requires measurable disease and STEAP1 screening; we compare its early evidence with the trametinib trial.</span></a>
<a class="directory-card" href="{BARC_TRIALS_URL}"><strong>BARC is recruiting dogs and cats for cancer treatment trials</strong><span>September 27, 2026. Gold nanoparticle treatment includes selected dog and cat tumors; two other recruiting studies are for dogs.</span></a>
<a class="directory-card" href="{TAIWAN_IL15_URL}"><strong>Taiwan trial tests inhaled IL-15 for canine lung metastases</strong><span>September 25, 2026. A rare non-US study builds on mixed published evidence in dogs with melanoma or osteosarcoma.</span></a>
<a class="directory-card" href="{PURDUE_URL}"><strong>Purdue adds experimental tumor ablation to standard cancer treatment in three trials</strong><span>September 20, 2026. Standard treatment remains in place and part of the care is study-funded; additional clinical benefit from HIFU or H-FIRE has not been established.</span></a>
<a class="directory-card" href="{NC_STATE_URL}"><strong>NC State bladder cancer immunotherapy trial closes enrollment September 30</strong><span>September 17, 2026. The fully funded eight-day IL-12 treatment study has no placebo group.</span></a>
<a class="directory-card" href="{WISCONSIN_URL}"><strong>Wisconsin recruits dogs with peripheral T-cell lymphoma for 90Y-NM600 therapy</strong><span>September 17, 2026. All enrolled dogs receive targeted radiopharmaceutical therapy; most study costs are covered after screening.</span></a>
<a class="directory-card" href="{CORNELL_URL}"><strong>Cornell opens Smart-Start trial for dogs with B-cell lymphoma</strong><span>September 17, 2026. A biology-guided pre-treatment is followed by standard CHOP chemotherapy; there is no placebo.</span></a>
</div></div>'''
    index_dir = root / "news"
    index_dir.mkdir(parents=True, exist_ok=True)
    index_page = g.page("Veterinary Oncology News | Vet Cancer Care Finder", "New veterinary cancer treatment trials, recruitment changes and other oncology developments for dogs and cats.", index_body, NEWS_URL)
    (index_dir / "index.html").write_text(wrap_html(index_page), encoding="utf-8")

    virginia_tech_sts_image = f"{SITE}/assets/social/{VIRGINIA_TECH_STS_COVER}"
    virginia_tech_sts_body = f'''<p class="eyebrow">Canine treatment trial</p>
<h1>{VIRGINIA_TECH_STS_TITLE}</h1>
<figure><img src="{virginia_tech_sts_image}" alt="Illustration of a dog resting on a navy blanket" width="1200" height="630" style="display:block;width:100%;height:auto;border-radius:12px"><figcaption>AI-generated illustration.</figcaption></figure>
<p>Virginia Tech is recruiting dogs with confirmed soft tissue sarcoma whose owners have chosen surgery. The study adds an experimental treatment called histotripsy, which uses focused ultrasound to break up tumor tissue. Dogs receive histotripsy under general anesthesia and return the next day for a CT scan and surgical removal of the tumor. The study is evaluating the safety and effectiveness of histotripsy for this type of cancer.</p>
<h2>Who may qualify</h2>
<p>Dogs must have a confirmed diagnosis and be fit for surgery and anesthesia. Previous local or systemic treatment for the tumor is an exclusion. The study team determines eligibility at the screening visit.</p>
<h2>What the study covers</h2>
<p>Owners pay for the initial screening. For dogs accepted into the study, Virginia Tech covers the CT scans required by the protocol and the histotripsy procedure, and contributes $2,000 toward surgery. The trial coordinator is Robyn Fox, LVT, at <a href="mailto:robynfox@vt.edu">robynfox@vt.edu</a>.</p>
<div class="article-cta"><a href="{VIRGINIA_TECH_STS_OFFICIAL}" target="_blank" rel="noopener">Read the official Virginia Tech trial page</a><a href="{SITE}/north-america/dogs/soft-tissue-sarcoma/">Browse soft tissue sarcoma trials in Vet Trial Finder</a></div>'''
    write_article(
        root, VIRGINIA_TECH_STS_SLUG, VIRGINIA_TECH_STS_TITLE,
        "Virginia Tech is studying histotripsy before surgery in dogs with soft tissue sarcoma. The trial covers CT scans and treatment and contributes $2,000 toward surgery.",
        virginia_tech_sts_body, "Virginia Tech Veterinary Clinical Research Office",
        "December 9, 2026", "2026-12-09", virginia_tech_sts_image,
    )
    add_to_sitemap(root, (VIRGINIA_TECH_STS_URL,))

    published = "November 9, 2026"
    published_iso = "2026-11-09"
    midwestern_image = f"{SITE}/assets/social/{MIDWESTERN_COVER}"
    csu_image = f"{SITE}/assets/social/{CSU_GI_COVER}"
    midwestern_body = f'''<p class="eyebrow">Canine treatment trial · {published}</p>
<h1>{MIDWESTERN_TITLE}</h1>
<figure><img src="{midwestern_image}" alt="Illustration of a brown dog in a veterinary exam room" width="1200" height="630" style="display:block;width:100%;height:auto;border-radius:12px"><figcaption>AI-generated illustration. The dog pictured is not a study participant.</figcaption></figure>
<p>Midwestern University in Glendale, Arizona, is inviting owners to ask about a chemotherapy study for dogs. The university lists five qualifying diagnoses: malignant melanoma, hemangiosarcoma, mammary cancer, soft tissue sarcoma and spindle cell carcinoma. The physical exam, bloodwork and chemotherapy provided through the study are free to owners of enrolled dogs.</p>
<h2>Who may qualify</h2>
<p>Dogs must be at least 12 months old and have a confirmed diagnosis. Prior corticosteroids, chemotherapy, immunotherapy or radiation exclude participation. The team also screens for other medical conditions that might affect treatment. Dogs cannot have a procedure under general anesthesia planned during the study.</p>
<h2>What participation involves</h2>
<p>Visits begin with an early morning drop-off, and dogs stay at the hospital for about five hours. The university’s listing does not name the chemotherapy drug, give the number of visits or publish an enrollment deadline.</p>
<p>Those details matter when one study includes several different cancers. Before planning a trip, ask what your dog would receive, how the team would measure response for that diagnosis, and whether any tests or care outside the study would be billed separately.</p>
<p>Study contacts: <a href="mailto:kthoma@midwestern.edu">Dr. Kara Thomas</a> and <a href="mailto:nmonta@midwestern.edu">Dr. Natacha Montalvo</a>.</p>
<div class="article-cta"><a href="{MIDWESTERN_OFFICIAL}" target="_blank" rel="noopener">Read the official Midwestern University study page</a></div>'''
    write_article(root, MIDWESTERN_SLUG, MIDWESTERN_TITLE, "A Midwestern University trial in Glendale, Arizona, provides chemotherapy, bloodwork and an exam at no cost to enrolled dogs with selected cancers.", midwestern_body, "Midwestern University Clinical Research Services", published, published_iso, midwestern_image)

    csu_body = f'''<p class="eyebrow">Feline treatment trial · {published}</p>
<h1>{CSU_GI_TITLE}</h1>
<figure><img src="{csu_image}" alt="Illustration of a gray tabby cat resting on a navy blanket" width="1200" height="630" style="display:block;width:100%;height:auto;border-radius:12px"><figcaption>AI-generated illustration. The cat pictured is not a study participant.</figcaption></figure>
<p>Colorado State University in Fort Collins is testing a short course of low-dose radiation as an initial treatment for cats with small-cell gastrointestinal lymphoma. This cancer affects the digestive tract and can cause persistent weight loss, vomiting or diarrhea. Usual treatment often involves giving oral medication over an extended period. CSU is asking whether three radiation sessions can help control symptoms and how well cats tolerate the treatment.</p>
<h2>What the study is testing</h2>
<p>The protocol, IACUC 8528, treats the entire digestive tract under anesthesia on three consecutive days, for a total dose of 6 Gy. The team schedules rechecks at one week and at one, three and six months to look at response and side effects. It also tests stool samples to study the bacteria in the digestive tract.</p>
<p>Three treatment days are a short course, but there are still follow-up visits. The study has not established whether this approach works as well as standard oral treatment.</p>
<h2>Who may qualify and what the study covers</h2>
<p>Cats need a diagnosis confirmed by endoscopic biopsy, symptoms for roughly six weeks or longer, and no previous chemotherapy for the lymphoma. The team checks whether the cat can undergo anesthesia. Recent steroids, antibiotics or diet changes can affect screening timing; ask the study team before changing anything.</p>
<p>After enrollment, the study covers radiation, stool testing and scheduled study rechecks. Owners pay for other diagnostic and treatment costs. Ask which screening tests your cat still needs and what you would pay before enrollment. The study page lists November 2, 2026, as the start of recruitment and gives no closing date.</p>
<p>CSU Oncology Clinical Trials: <a href="mailto:csuoncologytrials@colostate.edu">csuoncologytrials@colostate.edu</a> or <a href="tel:+19702974001">970-297-4001</a>.</p>
<div class="article-cta"><a href="{CSU_GI_OFFICIAL}" target="_blank" rel="noopener">Read the official Colorado State University study page</a></div>'''
    write_article(root, CSU_GI_SLUG, CSU_GI_TITLE, "Colorado State University is recruiting cats for a three-day low-dose radiation study in untreated small-cell gastrointestinal lymphoma.", csu_body, "Colorado State University Veterinary Health System / StudyPages, IACUC 8528", published, published_iso, csu_image)
    add_to_sitemap(root, (MIDWESTERN_URL, CSU_GI_URL))

    aurelius_body = '<p class="eyebrow">Research and treatment access · October 27, 2026</p>\n<h1>T-cell therapy for canine B-cell lymphoma: results from 82 dogs</h1>\n<figure><img src="https://vettrialfinder.com/assets/social/aurelius-t-cell-lymphoma.jpg" alt="Illustration of a dog with abstract immune cells" width="1200" height="630" style="display:block;width:100%;height:auto;border-radius:12px"><figcaption>AI-generated illustration. The dog pictured is not a study participant.</figcaption></figure>\n<p>A study published in the Journal of the American Veterinary Medical Association on October 5 reports outcomes in 82 dogs with B-cell lymphoma that received adoptive T-cell therapy after CHOP chemotherapy. The treatment uses the dog&#x27;s own immune cells, grown and activated in a laboratory before being returned by infusion. It is already offered through veterinary arrangements, although it remains experimental.</p>\n<h2>What the treatment involves</h2>\n<p>Aurelius Biotherapeutics prepares this personalized treatment from a blood sample. T lymphocytes are isolated, activated and multiplied outside the body. These are immune cells that can participate in an attack on cancer. The aim is to return a larger population of active cells capable of helping control the lymphoma.</p>\n<p>Aurelius says its process includes exposure to tumor antigens, the material immune cells recognize. That describes the intended mechanism; it does not establish that the cells will control cancer in every patient.</p>\n<p>This is not CAR-T therapy. Aurelius does not genetically modify the cells to add a new cancer-recognizing receptor. It uses the dog&#x27;s own T cells, expanded and activated in culture.</p>\n<h2>Who it is for and what the study found</h2>\n<p>The new publication concerns dogs with B-cell lymphoma treated after CHOP, a chemotherapy combination of cyclophosphamide, doxorubicin, vincristine and prednisone. It does not establish the same benefit for T-cell lymphoma, other cancers or cats, or show that cell therapy can replace CHOP.</p>\n<p>Researchers retrospectively reviewed records from 2017–2025. Median overall survival was 660 days from diagnosis and 368 days from the first cell infusion. Median time from the first infusion to the next lymphoma treatment was 317 days. That last measure is not the same as a documented remission duration.</p>\n<p>Adverse events were recorded in four dogs, approximately 5%; most were mild or moderate, with one grade 3 event.</p>\n<p>These results are worth investigating further, but the study had no concurrent comparison group receiving CHOP alone. Dogs also had to survive long enough to receive the cell treatment. The 660 days therefore cannot be interpreted as time added by immunotherapy. A controlled prospective study is needed to establish its contribution.</p>\n<h2>How to access treatment</h2>\n<p>Owners can ask their veterinary oncologist to contact Aurelius Biotherapeutics in Bellingham, Washington, to discuss suitability and current availability. Aurelius publishes a procedure in which the treating clinic sends a blood sample and receives the prepared cells back for infusion. Travel to the laboratory is therefore not necessarily required.</p>\n<p>According to its veterinarian instructions, preparation takes approximately 14–21 days. Shipping and the infusion appointment must be coordinated closely because the cells have a short administration window after arrival. Aurelius also describes cyclophosphamide preparation before the first infusion; this must be arranged by the treating team.</p>\n<p>Contact: <a href="mailto:info@aureliusbio.com">info@aureliusbio.com</a> or (360) 734-0720.<br>Veterinarian information: <a href="https://aureliusbio.com/veterinarians/">https://aureliusbio.com/veterinarians/</a></p>\n<p>Before arranging collection, ask the team to confirm eligibility, timing relative to chemotherapy, the number of infusions, monitoring and the total cost including shipping and clinic fees. We did not find a confirmed current treatment price in the official pages reviewed.</p>\n<p>Veterinary Oncology Services, led by study coauthor Dr. Joseph Impellizeri, also lists adoptive T-cell therapy among its services:<br><a href="https://petcancerinformation.com/services/t-cell-therapy">https://petcancerinformation.com/services/t-cell-therapy</a></p>\n<p>As of October 27, Aurelius describes its therapy as experimental, states that safety and efficacy have not been established, and says USDA licensure is pending. Access outside a trial does not make it an established standard treatment.</p>\n<p>A separate Aurelius/Lytix study combines cell therapy with an oncolytic peptide and has its own eligibility and funding conditions. Its advertised funding should not be assumed to cover the treatment discussed here.</p>\n<p>The useful development is that there are now published outcomes from a larger group of treated dogs. Whether adding these cells improves survival over CHOP alone remains the question the next studies need to answer.</p>\n<h2>Sources</h2><ul><li><a href="https://pubmed.ncbi.nlm.nih.gov/42833272/">Published study in JAVMA</a></li><li><a href="https://aureliusbio.com/">Aurelius Biotherapeutics</a></li><li><a href="https://aureliusbio.com/veterinarians/">Aurelius veterinarian instructions</a></li><li><a href="https://petcancerinformation.com/services/t-cell-therapy">Veterinary Oncology Services</a></li></ul>'
    write_article(root, "aurelius-t-cell-therapy-b-cell-lymphoma", "T-cell therapy for canine B-cell lymphoma: results from 82 dogs", "Published outcomes in 82 dogs receiving adoptive T-cell therapy after CHOP, how the treatment works, and access through Aurelius Biotherapeutics.", aurelius_body, "JAVMA; Aurelius Biotherapeutics; Veterinary Oncology Services", "October 27, 2026", "2026-10-27", AURELIUS_IMAGE, (1200, 630), False)
    add_to_sitemap(root, (AURELIUS_URL,))

    missouri_body = f'''<p class="eyebrow">Feline treatment trial · October 23, 2026</p>
<h1>Missouri recruits cats for radiation followed by chemotherapy for GI lymphoma</h1>
<figure><img src="{MISSOURI_GI_IMAGE}" alt="Illustration of a gray tabby cat resting on a veterinary examination blanket" width="1536" height="1024" style="display:block;width:100%;height:auto;border-radius:12px"><figcaption>AI-generated illustration. The cat pictured is not a study participant.</figcaption></figure>
<p>The University of Missouri is enrolling cats with large-cell gastrointestinal lymphoma in a study of whole-abdomen radiation followed by chemotherapy. The question is whether giving radiation first can improve the response to treatment and survival in this aggressive form of feline cancer.</p>
<p>The <a href="{MISSOURI_GI_GRANT}">EveryCat-funded pilot</a> plans to enroll 10 cats. Radiation is given over two days, followed by a COP/DOX chemotherapy protocol. Researchers will track the cats’ response and side effects through examinations, blood tests and imaging. This is an early study; whether the sequence improves outcomes remains to be established.</p>
<h2>Which cats may qualify</h2>
<p>Cats need confirmed high-grade gastrointestinal lymphoma, with no evidence of lymphoma outside the abdomen. They must not have received chemotherapy; the grant description also specifies no prior radiation. FeLV- or FIV-positive cats and cats with serious illnesses that make general anesthesia higher risk are excluded. The study team makes the final eligibility decision.</p>
<p>This is a different setting from the <a href="{TAMU_GI_URL}">Texas A&amp;M radiation study we previously covered</a>, which is for small-cell gastrointestinal lymphoma after an insufficient response to standard treatment or relapse. The Missouri protocol is for large-cell disease before chemotherapy.</p>
<h2>Costs and visits</h2>
<p>The study covers the radiation portion of care and provides a <strong>$1,000 credit for use at Missouri’s Veterinary Health Center after radiation is completed</strong>. The public listing does not promise full coverage of chemotherapy or screening. Owners should request an itemized estimate for the remaining care and travel.</p>
<p>Treatment takes place in Columbia, Missouri. The hospital lists weekly visits for at least eight weeks, then five more visits at three-week intervals; radiation is given during the first week.</p>
<p>Owners and referring veterinarians can contact the Oncology Clinical Trials Service at <a href="mailto:cvmclinicaltrials@missouri.edu">cvmclinicaltrials@missouri.edu</a> or <a href="tel:+15738827821">573-882-7821</a>, specifying the feline GI lymphoma radiation and chemotherapy study.</p>
<p><a href="{MISSOURI_GI_OFFICIAL}" target="_blank" rel="noopener">Read the official Missouri study listing</a> · <a href="{MISSOURI_GI_GRANT}" target="_blank" rel="noopener">Read the EveryCat grant summary</a></p>
<p><a href="{MATCHER_URL}">Find more cancer treatment trials for cats and dogs</a></p>'''
    write_article(root, "missouri-feline-gi-lymphoma-radiation", "Missouri recruits cats for radiation followed by chemotherapy for GI lymphoma", "A Missouri trial tests whole-abdomen radiation before chemotherapy for untreated large-cell feline GI lymphoma. Eligibility, covered costs, visits and study contacts.", missouri_body, "University of Missouri current clinical trials; EveryCat Health Foundation grant EC26S-058", "October 23, 2026", "2026-10-23", MISSOURI_GI_IMAGE, (1536, 1024))
    add_to_sitemap(root, (MISSOURI_GI_URL,))


    canos_body = f'''<p class="eyebrow">Canine cancer testing · October 10, 2026</p>
<h1>Canos studies a blood test for monitoring canine cancer</h1>
<figure><img src="{CANOS_IMAGE}" alt="Golden retriever in red and blue light, illustration from Canos" width="1024" height="768" style="display:block;width:100%;height:auto;border-radius:12px"><figcaption>Image: <a href="https://www.canos.ai/" target="_blank" rel="noopener">Canos</a>.</figcaption></figure>
<p>Canos is a startup founded by epigenetics researcher Ming-Shan Tsai and biomedical engineer Bin Li, both with backgrounds at the University of Oxford. The company is developing a blood test to follow cancer during treatment and remission. Its OncoTrack research program compares repeated blood samples to study whether changes in cancer-associated DNA signals reflect changes in the disease.</p>
<p>The test examines DNA fragments released into the bloodstream. Canos describes combining fragment characteristics, chemical marks called methylation and genome-wide information to look for patterns associated with cancer. No tumor sample is required. Blood taken at diagnosis provides a starting point for later comparisons; a blood sample from before the dog became ill is not required.</p>
<p>The aim is to see whether the signal falls with treatment, persists or returns, potentially flagging disease that needs further investigation. A returning signal does not establish relapse or show where a tumor or metastasis is located. A negative result cannot rule out cancer.</p>
<p>The team has advertised free testing for dogs with lymphoma. Its current <a href="https://www.canos.ai/signup" target="_blank" rel="noopener">application form</a> accepts applications from owners of dogs with a cancer diagnosis more broadly. Participation is subject to review; accepted dogs receive a free blood draw and test. Owners should confirm eligibility, collection arrangements and the follow-up schedule directly with Canos.</p>
<p>This is exploratory testing. The team's <a href="https://www.researchsquare.com/article/rs-11113122/latest" target="_blank" rel="noopener">September 2026 preprint</a> reanalyses existing canine sequencing datasets, primarily using DNA fragmentation features. In a recent public update, co-founder Ming-Shan Tsai said the current studies combine fragmentation with methylation patterns and long-read sequencing. These ongoing studies are evaluating a broader approach than the published benchmark; the preprint does not establish how reliably the current product detects early recurrence. Results should be interpreted alongside veterinary examinations, laboratory testing and imaging.</p>
<div class="article-cta"><a href="https://www.canos.ai/relapse-monitoring" target="_blank" rel="noopener">Read about OncoTrack and apply</a></div>'''
    write_article(root, "canos-cancer-blood-test", "Canos studies a blood test for monitoring canine cancer", "Canos is studying cancer-associated DNA changes in dogs through OncoTrack, with free blood collection and testing for accepted participants.", canos_body, "Canos science, OncoTrack and application pages; September 2026 preprint; public update by co-founder Ming-Shan Tsai", "October 10, 2026", "2026-10-10", CANOS_IMAGE, (1024, 768), False)
    add_to_sitemap(root, (CANOS_URL,))

    feline_body = f'''<p class="eyebrow">Feline cancer testing · October 13, 2026</p>
<h1>CanCan launches a tumor sequencing panel for cats</h1>
<figure style="margin:18px 0 24px"><img src="{CANCAN_FELINE_IMAGE}" alt="Ginger cat pictured on CanCan Diagnostics’ feline test page" width="2560" height="2560" style="display:block;width:100%;max-width:560px;height:auto;margin:auto"><figcaption>Image from <a href="https://cancandiagnostics.com/our-tests/feline/">CanCan Diagnostics’ feline test page</a>.</figcaption></figure>
<p>CanCan Diagnostics has launched a tumor sequencing panel for cats. Its <a href="https://cancandiagnostics.com/our-tests/feline/">feline Tissue Core test</a> examines 75 cancer-related genes in a tumor sample, looking for mutations that may help explain the tumor’s biology and identify potential targets for treatment.</p>
<h2>What the test looks for</h2>
<p>The panel reads selected parts of the tumor’s DNA. It includes oncogenes, genes that can drive cancer growth when altered, and tumor suppressor genes, which normally help control cell growth. The purpose is to give the oncologist molecular information about the individual tumor, alongside its pathology and the rest of the cancer workup.</p>
<p>A finding may point to a molecular pathway that a drug could act on. We asked CanCan whether its report actually suggests treatments. The team confirmed that it does, while emphasizing that evidence in cats is currently very limited. They draw on human and canine oncology research and state when a suggested drug has not been tested in cats.</p>
<p>That distinction matters: finding a possible target does not show that the drug will help a particular cat, or establish its safety and dose. Those questions still need assessment by the treating oncologist. The panel offers potential treatment leads, rather than a proven treatment plan.</p>
<h2>Samples, turnaround and cost</h2>
<p>According to the <a href="https://cancandiagnostics.com/wp-content/uploads/2026/09/Our-Feline-Tests-Leaflet64.pdf">official feline brochure</a>, the laboratory accepts formalin-fixed, paraffin-embedded tumor tissue (FFPE) or suitable fine-needle aspirate (FNA) slides. Material already collected for biopsy, surgery or cytology may be usable if it meets the laboratory’s requirements.</p>
<p>The brochure requests five 5-micrometer tissue sections or three to five cellular FNA slides, with at least 30% tumor content. Stained slides can be used. The veterinarian or pathologist should confirm suitability before submission; decalcification may compromise DNA quality. The listed turnaround is up to three weeks.</p>
<p>In direct correspondence on October 13, 2026, CanCan quoted a total test cost of <strong>£300 / $400</strong> and said it has patients from around the world. The reply did not itemize shipping or veterinary and pathology preparation charges. Owners should ask their veterinarian and the company about the full cost and the submission route from their country.</p>
<h2>Feline treatment studies are still being organized</h2>
<p>CanCan said it is discussing feline drug safety and dosing studies with several academic partners, but the work remains at the organizational stage. The team did not disclose sites or specific drugs and offered to notify us when patient recruitment begins.</p>
<p>This currently available tissue panel is separate from CanCan’s planned feline liquid biopsy. The brochure lists the blood-based test as coming in the second quarter of 2027; it should not be confused with the tissue test described here.</p>
<p>Veterinarians can request sample and ordering information at <a href="mailto:enquiries@cancandiagnostics.com">enquiries@cancandiagnostics.com</a>. Owners can also compare this service with the other options in our <a href="{SITE}/matcher/genomic-tests/">Genomic tests directory</a>.</p>'''
    write_article(root, "cancan-feline-tumor-sequencing", "CanCan launches a tumor sequencing panel for cats", "CanCan’s feline 75-gene tumor panel: what it examines, tissue and FNA samples, turnaround, cost and the limits of potential treatment suggestions.", feline_body, "CanCan Diagnostics feline test page and official brochure; direct manufacturer correspondence dated October 13, 2026 for treatment guidance, pricing and planned studies", "October 13, 2026", "2026-10-13", CANCAN_FELINE_IMAGE, (2560, 2560), False)
    add_to_sitemap(root, (CANCAN_FELINE_URL,))

    cancan_body = f'''<p class="eyebrow">Canine cancer testing · October 1, 2026</p>
<h1>K9-LiquiDX: looking for canine cancer signals in the blood</h1>
<figure style="margin:18px 0 24px"><img src="{CANCAN_IMAGE}" alt="CanCan illustration of DNA fragments and blood cells" width="2250" height="2250" style="display:block;width:100%;max-width:440px;height:auto;margin:auto"><figcaption>Illustration: <a href="https://cancandiagnostics.com/">CanCan Diagnostics</a>.</figcaption></figure>
<p>A blood sample can carry information about a dog’s cancer. As cells die, they release fragments of DNA into the bloodstream. <a href="https://cancandiagnostics.com/">K9-LiquiDX</a>, developed by University of Edinburgh spinout CanCan Diagnostics, uses next-generation sequencing to look for cancer-related genetic changes in those fragments.</p>
<p>The test launched commercially in 2024. Its appeal is straightforward: a blood draw may provide information about disease that is difficult to sample directly, and repeated testing may help track changes during or after treatment.</p>
<p>In its <a href="https://cancandiagnostics.com/wp-content/uploads/2024/04/CanCan-Diagnostics-K9-LiquiDX.pdf">official brochure</a>, CanCan describes uses ranging from helping with diagnosis to monitoring cancer, detecting early relapse and identifying genetic changes that may inform treatment selection. One focus is minimal residual disease, the small amount of cancer that may remain after treatment. These are the company’s intended applications; how well the test performs depends on the cancer type and stage.</p>
<p>There is already some published experience from everyday oncology practice. In a <a href="https://onlinelibrary.wiley.com/doi/full/10.1111/vco.70050">conference report from VCS 2025</a>, the Eiffelvet clinic in Paris described using K9-LiquiDX in 55 dogs. Their patients had carcinomas, soft tissue sarcomas, lymphoma, melanoma, mast cell tumours, osteosarcoma, haemangiosarcoma and a heart-base tumour.</p>
<p>Among 45 completed results, the reports identified potential treatment options in 37 cases, and clinicians used the recommendations in 18. Seven dogs underwent repeat testing for residual-disease monitoring. In two dogs with soft tissue sarcoma, the blood signal disappeared after treatment, matching what clinicians were seeing.</p>
<p>That is useful early evidence of how the test can fit into clinical care. It does not yet tell us how often it catches recurrence before imaging or whether choosing treatment based on its findings improves survival. The report’s lead author is also a <a href="https://cancandiagnostics.com/the-team/">clinical scientific advisor to CanCan</a>.</p>
<p>For owners interested in testing, the starting point is their own veterinarian. The vet can arrange the test with CanCan, collect blood in the company’s special stabilizing tube and send it to the laboratory in the UK. Results go back to the veterinarian for interpretation. The company explains the process in its <a href="https://cancandiagnostics.com/faqs/">FAQ</a>.</p>
<p>CanCan also offers sequencing of stored tumour tissue to help interpret the blood findings. According to information provided directly by the company in October 2026, a blood test costs <strong>$600</strong>, with approximately <strong>$60 shipping from the U.S.</strong> Tumour sequencing combined with the first blood test costs <strong>$1,000 plus shipping</strong>. Owners should confirm any additional veterinary collection or pathology preparation fees.</p>
<p>Veterinarians can request ordering information at <a href="mailto:enquiries@cancandiagnostics.com">enquiries@cancandiagnostics.com</a> or through CanCan’s <a href="https://cancandiagnostics.com/contact-us/">contact page</a>.</p>'''
    write_article(root, "cancan-k9-liquidx-liquid-biopsy", "K9-LiquiDX: looking for canine cancer signals in the blood", "CanCan’s K9-LiquiDX blood test: intended uses, early clinical experience, costs and ordering through your veterinarian.", cancan_body, "CanCan Diagnostics brochure, FAQ and team page; VCS 2025 conference report; manufacturer correspondence for pricing", "October 1, 2026", "2026-10-01", CANCAN_IMAGE, (2250, 2250), False)

    cornell_body = f'''<p class="eyebrow">Trial opening · September 17, 2026</p>
<h1>Cornell opens Smart-Start trial for dogs with B-cell lymphoma</h1>
<p>Cornell University Hospital for Animals has opened enrollment in a new treatment study for dogs with B-cell lymphoma. Smart-Start is not a sample-collection or observational study. Every enrolled dog receives an anticancer pre-treatment selected according to the biology of that dog’s tumor, followed by standard CHOP chemotherapy.</p>
<p>The pre-treatment is either an oral drug given four times over a 14-day period or an injectable drug given at Cornell on five consecutive days. There is no placebo. After the pre-treatment period, dogs return for routine CHOP chemotherapy visits.</p>
<h2>Who may qualify</h2><p>The study is for dogs diagnosed with B-cell lymphoma that are seen by Cornell’s oncology service in Ithaca, New York. Dogs must not have received previous lymphoma treatment other than prednisolone, and owners must be willing to proceed with standard-of-care CHOP chemotherapy.</p>
<h2>What the study covers</h2><p>Tests and procedures performed specifically for the study are covered. Owners remain responsible for ordinary clinical care, but Cornell provides a 10% discount on standard-of-care chemotherapy visits and an additional $1,000 toward chemotherapy costs.</p>
<p>Owners can contact Cornell Oncology or the Clinical Trials Coordinator at 607-253-3060 or <a href="mailto:vet-research@cornell.edu">vet-research@cornell.edu</a>.</p>
<div class="article-cta"><a href="{CORNELL_OFFICIAL}" target="_blank" rel="noopener">Read the official Cornell trial page</a></div><p><a href="{MATCHER_URL}">Check this and other current cancer treatment trials in Vet Cancer Care Finder</a></p>'''
    write_article(root, "cornell-smart-start-b-cell-lymphoma", "Cornell opens Smart-Start trial for dogs with B-cell lymphoma", "Cornell has opened enrollment in a treatment trial for dogs with B-cell lymphoma using a biology-guided pre-treatment followed by CHOP chemotherapy.", cornell_body, "Cornell University College of Veterinary Medicine")

    nc_state_body = f'''<p class="eyebrow">Enrollment deadline · September 30, 2026</p>
<h1>NC State bladder cancer immunotherapy trial closes enrollment September 30</h1>
<p>NC State is still recruiting dogs with invasive urothelial carcinoma, also called transitional cell carcinoma, for an experimental IL-12 immunotherapy study. The official enrollment window ends September 30, 2026, so owners interested in screening have little time left to contact the study team.</p>
<p>The study lasts eight days, from Monday through the following Monday. Dogs receive the bladder immunotherapy under general anesthesia on day 1, remain hospitalized through day 3, and return for outpatient checks on days 4 and 8. There is no placebo group. Every enrolled dog receives the immunotherapy, and some dogs may be able to enroll again for additional doses.</p>
<h2>Who may qualify</h2><p>Dogs must weigh at least 8 kg (17.6 lb) and have muscle-invasive bladder urothelial carcinoma confirmed by cytology with a BRAF test or by biopsy. Metastatic disease is allowed. Dogs may be untreated or previously treated, but at least one month must have passed since radiation or chemotherapy. Other immunotherapy and prednisone are not allowed during enrollment.</p>
<h2>What the study covers</h2><p>Pre-staging, IL-12 treatment and study monitoring are provided at no cost. Coverage includes specified blood and urine testing, focused urinary-tract ultrasound, hospitalization, anesthesia and repeat bloodwork.</p>
<div class="article-cta"><a href="{NC_STATE_OFFICIAL}" target="_blank" rel="noopener">Read the official NC State trial page</a></div><p><a href="{MATCHER_URL}">Check current bladder cancer trials in Vet Cancer Care Finder</a></p>'''
    write_article(root, "nc-state-il12-bladder-cancer-deadline", "NC State bladder cancer immunotherapy trial closes enrollment September 30", "NC State's fully funded IL-12 immunotherapy study for dogs with invasive bladder cancer is scheduled to close enrollment September 30, 2026.", nc_state_body, "NC State College of Veterinary Medicine")

    wisconsin_body = f'''<p class="eyebrow">New treatment trial · September 17, 2026</p>
<h1>Wisconsin recruits dogs with peripheral T-cell lymphoma for 90Y-NM600 therapy</h1>
<p>UW Veterinary Care is recruiting dogs with peripheral T-cell lymphoma for a dose-finding study of 90Y-NM600 targeted radiopharmaceutical therapy. NM600 is designed to carry radiation to cancer throughout the body. All enrolled dogs receive the treatment; this is not a placebo-controlled or masked trial.</p>
<p>Dogs with a response or stable disease at the day 21 assessment may qualify for another dose. Standard chemotherapy is not part of the study, and owners should discuss that distinction with the oncology team before deciding whether the protocol fits their dog.</p>
<h2>Who may qualify</h2><p>Dogs need peripheral T-cell lymphoma confirmed by flow cytometry or immunohistochemistry, a measurable tumor that can be biopsied, body weight of at least 10 kg (22 lb), and age over one year. Significant health problems that would make completion unlikely may exclude a dog.</p>
<h2>What the study covers</h2><p>The initial screening visit and initial laboratory work are owner-paid. After enrollment, the study covers required examination visits, laboratory work, tumor biopsy, PET-CT scans, hospitalization and all costs related to 90Y-NM600 treatment. Up to $1,000 is also available for treatment-related side effects.</p>
<p>Owners or veterinarians can contact UW Veterinary Care Oncology at 608-890-0422 or <a href="mailto:oncclinicaltrials@vetmed.wisc.edu">oncclinicaltrials@vetmed.wisc.edu</a>.</p>
<div class="article-cta"><a href="{WISCONSIN_OFFICIAL}" target="_blank" rel="noopener">Read the official Wisconsin trial listing</a></div><p><a href="{MATCHER_URL}">Check current lymphoma trials in Vet Cancer Care Finder</a></p>'''
    write_article(root, "wisconsin-ptcl-radiopharmaceutical-trial", "Wisconsin recruits dogs with peripheral T-cell lymphoma for 90Y-NM600 therapy", "UW Veterinary Care is recruiting dogs with peripheral T-cell lymphoma for a funded study of targeted 90Y-NM600 radiopharmaceutical therapy.", wisconsin_body, "UW Veterinary Care")

    purdue_body = f'''<p class="eyebrow">Three recruiting treatment trials · September 20, 2026</p>
<h1>Purdue adds experimental tumor ablation to standard cancer treatment in three trials</h1>
<p>Purdue University Veterinary Hospital in West Lafayette, Indiana, is recruiting dogs for three treatment studies: focused ultrasound plus CHOP for lymphoma, H-FIRE before liver-tumor surgery, and focused ultrasound before amputation and carboplatin for osteosarcoma. In each protocol, the experimental procedure is added to an established treatment plan rather than offered as an unsupported substitute.</p>
<p>The experimental ablation itself has not been shown to improve remission, disease control or survival. The practical benefit for enrolled dogs is that standard treatment remains in place and part of the care is study-funded.</p>

<h2>Lymphoma: HIFU followed by CHOP</h2>
<p><strong>Who may qualify:</strong> Dogs at least 1 year old and over 8 kg (18 lb) with newly diagnosed, untreated intermediate- or large-cell multicentric B- or T-cell lymphoma. Small-cell, extranodal and stage V lymphoma are excluded. Dogs must be able to undergo sedation or anesthesia and must not have had recent chemotherapy, anticancer treatment or corticosteroids.</p>
<p><strong>How it differs from standard treatment:</strong> Standard UW-25 CHOP chemotherapy still begins after the study procedure and continues for 25 weeks. Before CHOP, Purdue partially treats one enlarged lymph node with HIFU and samples treated and untreated nodes to look for an immune response. The experimental procedure is an addition to CHOP, not a replacement for it, and there is no placebo.</p>
<p><strong>Study support:</strong> HIFU, sedation or anesthesia, study biopsies and laboratory work are covered. The study provides a $2,000 CHOP credit and up to $2,000 more for HIFU-related side effects or CHOP. Initial diagnostics and unrelated care remain owner-paid.</p>

<h2>Liver cancer: H-FIRE before surgery</h2>
<p><strong>Who may qualify:</strong> Dogs with one or more liver tumors that Purdue considers surgically removable. The dog must be able to undergo anesthesia, H-FIRE and the planned surgery. Coagulation disorders, severe systemic illness or declining tumor removal after H-FIRE exclude participation.</p>
<p><strong>How it differs from standard treatment:</strong> Surgery remains the definitive treatment. The trial adds one image-guided H-FIRE procedure under general anesthesia, then repeats CT and removes the tumor about 5–7 days later. H-FIRE uses short electrical pulses to damage tumor cells and is experimental; it is not standard veterinary care.</p>
<p><strong>Study support:</strong> H-FIRE, the post-treatment CT and study rechecks are covered, with a $2,000 credit toward surgery. Owners pay the remaining surgical cost and unrelated care.</p>

<h2>Osteosarcoma: HIFU before amputation and carboplatin</h2>
<p><strong>Who may qualify:</strong> Dogs at least 1 year old and over 8 kg (18 lb) with newly diagnosed appendicular osteosarcoma, no detected metastases and a tumor position that provides a safe ultrasound path. Dogs must be candidates for anesthesia, limb amputation and carboplatin.</p>
<p><strong>How it differs from standard treatment:</strong> The standard plan of amputation followed by carboplatin remains in place. Purdue adds functional imaging and partial HIFU ablation, then performs amputation about 5–7 days later. The study is examining safety and biological effects; direct benefit from HIFU is not guaranteed.</p>
<p><strong>Study support:</strong> HIFU and functional imaging are covered, up to $2,600 is provided toward amputation, and chemotherapy recheck visits are covered. Owners pay initial staging, remaining surgery costs and carboplatin administration.</p>

<p>Owners and veterinarians can contact <a href="mailto:TumorAblation@purdue.edu">TumorAblation@purdue.edu</a>. Purdue requires a veterinary referral for the lymphoma evaluation.</p>
<div class="article-cta"><a href="{PURDUE_ABLATION_OFFICIAL}" target="_blank" rel="noopener">Read Purdue’s three tumor-ablation protocols</a></div>
<p><a href="{MATCHER_URL}">Check these and other current cancer treatment trials in Vet Cancer Care Finder</a></p>'''
    write_article(root, "purdue-three-cancer-treatment-trials", "Purdue adds experimental tumor ablation to standard cancer treatment in three trials", "Three Purdue studies add experimental ablation to standard treatment for lymphoma, liver cancer and osteosarcoma, with part of the care funded.", purdue_body, "Purdue University College of Veterinary Medicine", "September 20, 2026", "2026-09-20", PURDUE_SOCIAL_IMAGE)

    taiwan_il15_body = f'''<p class="eyebrow">Recruiting in Taiwan · September 25, 2026</p>
<h1>Taiwan trial tests inhaled IL-15 for canine lung metastases</h1>
<p>Evergreen Animal Hospital in Taipei is recruiting dogs with melanoma or osteosarcoma and measurable lung metastases for an IL-15 immunotherapy study.</p>
<p>IL-15, or interleukin-15, is an immune-signaling protein. It does not attack cancer directly like chemotherapy. It stimulates natural killer cells and certain T cells that can recognize and destroy tumor cells.</p>
<p>Dogs with pulmonary metastases receive IL-15 as an aerosol through a breathing mask while awake. The treatment is intended to deliver the immune-stimulating cytokine directly to the lungs, where these cancers commonly spread. The protocol also describes subcutaneous administration.</p>
<p>This approach has published canine evidence, but the results are mixed. In a Phase I study of dogs with visible lung metastases from melanoma or osteosarcoma, the objective response rate was 11% and the clinical benefit rate was 39% among 18 evaluable dogs. A small number had durable responses, including one complete response lasting more than a year.</p>
<p>A later Phase II study tested inhaled IL-15 in a different setting: dogs with localized osteosarcoma received it after amputation and before chemotherapy, when no visible metastases were present. That study was stopped for futility after outcomes were worse than the historical comparison group. These results do not directly answer whether IL-15 may help some dogs with established lung metastases, but they show that timing and treatment context matter.</p>
<p>The Taiwanese study is closer to the original metastatic-disease trial, although its dosing schedule is different. Its phase, enrollment target and interim results have not been published, so the earlier response rates should not be assumed to apply to this protocol.</p>
<h2>Who may qualify</h2>
<p>Dogs must have confirmed melanoma or osteosarcoma, lung lesions larger than 1 cm, no life-threatening tumor-related symptoms, and no current steroid or other immunosuppressive treatment. The hospital describes weekly treatment for eight weeks, followed by reassessment.</p>
<h2>What the study covers</h2>
<p>IL-15 is provided at no charge. Owners are responsible for diagnostic testing, supportive medications and other veterinary expenses.</p>
<p>IL-15 is also being studied in human cancer care, and an IL-15 receptor agonist has been approved for one form of bladder cancer. Inhaled IL-15, however, remains an experimental veterinary approach. This is an unusual example of dogs participating at the front edge of immunotherapy research rather than receiving a veterinary adaptation of an established human treatment.</p>
<div class="article-cta"><a href="{TAIWAN_IL15_OFFICIAL}" target="_blank" rel="noopener">Read the official Evergreen recruitment page</a></div>
<p><a href="{TAIWAN_IL15_PHASE1}" target="_blank" rel="noopener">Read the published Phase I study</a> · <a href="{TAIWAN_IL15_PHASE2}" target="_blank" rel="noopener">Read the published Phase II study</a></p>
<p><a href="{MATCHER_URL}">Check this and other current cancer treatment trials in Vet Cancer Care Finder</a></p>'''
    write_article(root, "taiwan-inhaled-il15-lung-metastases", "Taiwan trial tests inhaled IL-15 for canine lung metastases", "A recruiting study in Taipei is testing inhaled IL-15 in dogs with melanoma or osteosarcoma and measurable lung metastases.", taiwan_il15_body, "Evergreen Animal Hospital and linked peer-reviewed studies", "September 25, 2026", "2026-09-25")

    barc_trials_body = f'''<p class="eyebrow">Recruiting in Washington · September 27, 2026</p>
<h1>BARC is recruiting dogs and cats for cancer treatment trials</h1>
<figure style="margin:18px 0 24px"><img src="{BARC_ARTICLE_IMAGE}" alt="Illustrative cover showing a dog and a cat beside the BARC cancer trials headline and Edmonds clinic address" width="1733" height="908" style="display:block;width:100%;height:auto;border-radius:12px"></figure>
<p>Bridge Animal Referral Center (BARC) in Edmonds, Washington, lists three current cancer treatment studies. One accepts selected dogs and cats; the other two are for dogs. The diagnosis alone does not establish eligibility: tumor location, size, stage and previous treatment can matter.</p>
<h2>Gold nanoparticles and laser heating: dogs and cats</h2>
<p>In this study, gold nanoparticles are given intravenously, then the superficial tumor is heated with a near-infrared laser. BARC lists dogs with mast cell tumors, soft tissue sarcomas or selected melanomas, with different size limits for each. Eligible cats may have oral squamous cell carcinoma that does not involve bone, or certain other superficial skin tumors, including mast cell tumors, sarcomas and carcinomas. BARC has not published current funding terms for this study. Its clinical benefit has not been established.</p>
<h2>Intratumoral carboplatin: dogs with superficial SCC</h2>
<p>BARC is also enrolling dogs with non-metastatic superficial squamous cell carcinoma (SCC) to test a new carboplatin formulation injected directly into the tumor. It is designed for longer local activity, but whether it improves tumor control has not yet been established.</p>
<p>Dogs need a confirmed SCC diagnosis and at least one measurable lesion 1 cm or larger. BARC requires chest imaging and lymph-node assessment to check for spread. Previous chemotherapy, immunotherapy or radiation for cancer excludes participation; significant illness or abnormal blood counts may also rule a dog out. BARC says study treatments and associated procedures are fully funded. The team can clarify any costs outside the study.</p>
<h2>EGFR/HER2 vaccine: selected dog cancers</h2>
<p>BARC also lists active enrollment for an experimental EGFR/HER2 peptide vaccine. The clinic names osteosarcoma, hemangiosarcoma and transitional cell carcinoma among the dog cancers it considers; some other tumor types require a records review. This is a participating site in a broader vaccine study already listed in Vet Cancer Care Finder, not a second copy of that trial. Ask BARC about eligibility and costs for this site.</p>
<p><strong>Location and contact:</strong> Bridge Animal Referral Center, Edmonds, Washington · 425-697-2272</p>
<div class="article-cta"><a href="{BARC_TRIALS_OFFICIAL}" target="_blank" rel="noopener">Read the official BARC study information</a></div>
<p><a href="{MATCHER_URL}">Check these and other current cancer treatment trials in Vet Cancer Care Finder</a></p>'''
    write_article(root, "barc-dog-cat-cancer-trials", "BARC is recruiting dogs and cats for cancer treatment trials", "BARC in Edmonds is recruiting dogs and cats for selected gold nanoparticle treatment and dogs for intratumoral carboplatin and an EGFR/HER2 vaccine.", barc_trials_body, "Bridge Animal Referral Center", "September 27, 2026", "2026-09-27", BARC_SOCIAL_IMAGE, (1733, 907))

    penn_car_t_body = f'''<p class="eyebrow">Recruiting in Pennsylvania · September 29, 2026</p>
<h1>Penn Vet opens a CAR-T study for dogs with histiocytic sarcoma</h1>
<figure style="margin:18px 0 24px"><img src="{PENN_CAR_T_IMAGE}" alt="Illustration of a dog with abstract immune cells; the dog is not a study participant" width="1200" height="630" style="display:block;width:100%;height:auto;border-radius:12px"></figure>
<p>Penn Vet is conducting a pilot CAR-T study for dogs with histiocytic sarcoma (HS). On September 29, investigator Matthew Atherton confirmed to Vet Cancer Care Finder that enrollment is open, although places are limited.</p>
<p>The team collects T cells from the dog's own blood and engineers them to recognize <strong>STEAP1, a protein found on the surface of some tumor cells</strong>. The cells are then infused back into the dog with the aim of attacking the cancer. Penn can test stored tumor tissue for STEAP1 first; a tumor without that target would not qualify. The prior consent form also includes two doses of bendamustine before the CAR-T infusion.</p>
<p>The idea is interesting, but this is the first time this CAR-T approach is being tested in dogs with HS. The pilot is primarily establishing safety and an appropriate dose. There are no published results showing how often it shrinks canine HS or extends survival. <strong>A measurable tumor is required for enrollment.</strong> A dog with no detectable tumor after surgery does not qualify under the current protocol.</p>
<p>Among current HS studies, <a href="{UF_HS_TRAMETINIB_OFFICIAL}" target="_blank" rel="noopener">the Phase II trametinib trial at the University of Florida and other sites</a> has a stronger foundation of preliminary disease-specific evidence. Trametinib interrupts a growth-signaling pathway inside cells. It inhibited canine HS cells in <a href="https://pubmed.ncbi.nlm.nih.gov/30135215/" target="_blank" rel="noopener">laboratory and mouse-model work</a> and was subsequently <a href="https://pubmed.ncbi.nlm.nih.gov/38889903/" target="_blank" rel="noopener">studied for tolerability in dogs</a> with different cancers. The Phase II study is now testing whether it actually shrinks HS in dogs. Those results are not yet available, and no validated test can reliably predict which dog will respond.</p>
<p>The distinction is how the treatments are intended to work: trametinib tries to interrupt growth signals within tumor cells, while CAR-T aims to direct immune cells to recognize and kill them. <strong>Both could theoretically shrink an existing tumor; neither has yet demonstrated a clinical benefit in dogs with HS.</strong> Trametinib has more preliminary evidence specific to this disease. CAR-T could become a powerful approach, but we do not yet know whether it will work in HS or for how many dogs.</p>
<p>Previous cancer treatment does not automatically rule out participation at Penn, but concurrent chemotherapy is not allowed. According to a previously issued consent form, the study covers protocol-specified testing and treatment, while coverage for complications directly caused by study treatment is limited to $1,000. Penn is revising the form, so owners should confirm the current schedule, eligibility and costs before enrollment.</p>
<p>Study details and investigator contact are on the <a href="{PENN_CAR_T_OFFICIAL}" target="_blank" rel="noopener">Atherton Laboratory's official page</a>: <a href="mailto:mattath@upenn.edu">mattath@upenn.edu</a>. To review trials that may fit a particular dog, use <a href="{MATCHER_URL}#autostart=1&amp;cancer=Histiocytic+sarcoma&amp;country=USA&amp;species=Dog">Vet Cancer Care Finder's free HS search</a>. A search result is only a starting point; the study team makes the final eligibility decision.</p>'''
    write_article(root, "penn-car-t-histiocytic-sarcoma", "Penn Vet opens a CAR-T study for dogs with histiocytic sarcoma", "Penn Vet is enrolling dogs with measurable histiocytic sarcoma in a pilot anti-STEAP1 CAR-T study. We compare its early evidence with the trametinib trial.", penn_car_t_body, "Penn Vet Atherton Laboratory, direct investigator correspondence and prior consent form; University of Florida trametinib trial", "September 29, 2026", "2026-09-29", PENN_CAR_T_IMAGE)

    tamu_gi_body = f'''<p class="eyebrow">Recruiting in Texas · September 30, 2026</p>
<h1>Texas A&M opens radiation trial for feline GI lymphoma</h1>
<p>Texas A&M is recruiting cats with small-cell gastrointestinal lymphoma for a clinical trial testing whole-abdomen radiation therapy.</p>
<p>Small-cell GI lymphoma is usually treated with long-term oral chemotherapy, most commonly chlorambucil together with a steroid. The Texas A&M study is testing a different approach: treating the abdomen with radiation instead of relying only on systemic medication.</p>
<p>The reason is that GI lymphoma may involve multiple areas of the intestinal tract rather than one clearly defined tumor. Whole-abdomen radiation is intended to treat that broader area at once.</p>
<p>The study is aimed at cats whose lymphoma has relapsed or has not improved sufficiently with standard chemotherapy. Researchers are evaluating how well cats tolerate the treatment and whether the disease responds.</p>
<p>Texas A&M is currently recruiting. Public information gives only limited details about the exact radiation schedule, full eligibility criteria and owner costs, so those need to be confirmed directly with the study team.</p>
<h2>Official source</h2>
<p><a href="{TAMU_GI_OFFICIAL}" target="_blank" rel="noopener">Texas A&M / StudyPages trial page</a></p>
<p><a href="{MATCHER_URL}">Check this and other current feline lymphoma treatment trials in Vet Cancer Care Finder</a></p>'''
    write_article(root, "texas-am-feline-gi-lymphoma-radiation", "Texas A&M opens radiation trial for feline GI lymphoma", "Texas A&M is recruiting cats with small-cell gastrointestinal lymphoma for a trial of whole-abdomen radiation therapy.", tamu_gi_body, "Texas A&M / StudyPages", "September 30, 2026", "2026-09-30")

    reachglio_body = f'''<p class="eyebrow">Recruiting in Madrid · September 30, 2026</p>
<h1>ReachGlio tests a different way to treat canine glioma</h1>
<p>A new canine glioma trial has opened in Madrid, and the basic idea behind it is fairly simple: sometimes the problem is not only finding a drug that can damage cancer cells. The problem is getting enough of that drug into the brain tumor in the first place.</p>
<p>Hospital Veterinario Puchol began recruiting dogs for the ReachGlio trial on September 1, 2026. The study is for dogs weighing at least 7 kg with MRI findings consistent with a high-grade glioma. It is testing SNGR-TNF together with temozolomide, a chemotherapy drug used in glioma treatment.</p>
<h2>Why getting drugs into glioma is difficult</h2>
<p>The brain is protected by the blood-brain barrier, which limits what can pass from the bloodstream into brain tissue.</p>
<p>That is normally useful. In cancer treatment, it can become a problem.</p>
<p>A drug may be capable of killing tumor cells but still have limited effect if too little of it actually reaches the tumor. Gliomas make this more complicated because the barrier is not equally disrupted throughout the whole tumor.</p>
<p>ReachGlio is testing whether SNGR-TNF can temporarily change the tumor blood vessels in a way that allows more temozolomide to reach the glioma.</p>
<p>The study is still exploratory. It is looking at safety, tolerability, pharmacodynamic effects and dosing, rather than starting from the assumption that this combination is already better than existing treatment.</p>
<p>Dogs receive six treatment cycles, 21 days apart, with intravenous treatment at Puchol and oral medication at home. Follow-up includes neurological examinations, blood tests and contrast MRI scans. Study-related treatment, follow-up MRI and laboratory testing are funded through the TRANSCAN-3 project.</p>
<h2>Similar problem, different approaches in the U.S.</h2>
<p>Johns Hopkins is currently recruiting dogs with suspected glioma for a trial combining radiation therapy with temozolomide.</p>
<p>This approach does not try to change the blood-brain barrier with SNGR-TNF. Instead, it combines two different ways of damaging the tumor: radiation plus chemotherapy. Dogs receive radiation on five consecutive workdays with temozolomide given at the same time. Radiation, chemotherapy, follow-up MRI and blood testing are covered by the study.</p>
<p>UC Davis is taking another approach in its CARE trial.</p>
<p>There, dogs receive standard radiation together with an experimental intravenous drug that blocks autophagy. Autophagy is one of the processes cells can use to survive stress. Cancer cells can use it to withstand treatment.</p>
<p>The idea is therefore different again: instead of improving chemotherapy delivery, researchers are trying to remove one of the tumor cell’s survival mechanisms and make it more vulnerable to radiation. The study is also checking whether the experimental drug actually reaches the brain tumor after being given intravenously.</p>
<h2>Why so many glioma trials use combinations</h2>
<p>Glioma creates several problems at once.</p>
<p>A treatment has to reach the tumor. It has to damage the cancer cells once it gets there. And those cells may still have ways of surviving that damage.</p>
<p>That is why many current glioma trials are not simply testing one new drug on its own.</p>
<p>ReachGlio is trying to improve access of chemotherapy to the tumor. Johns Hopkins combines chemotherapy with radiation. UC Davis CARE tries to make tumor cells less able to protect themselves from radiation.</p>
<p>Different mechanisms, but essentially the same problem from different directions.</p>
<h2>Official trial pages</h2>
<p><a href="{REACHGLIO_OFFICIAL}" target="_blank" rel="noopener">ReachGlio — Hospital Veterinario Puchol</a><br>
<a href="{HOPKINS_GLIOMA_OFFICIAL}" target="_blank" rel="noopener">Johns Hopkins canine glioma trial</a><br>
<a href="{UCD_CARE_OFFICIAL}" target="_blank" rel="noopener">UC Davis CARE trial</a></p>
<p><a href="{MATCHER_URL}">Check current canine glioma treatment trials in Vet Cancer Care Finder</a></p>'''
    write_article(root, "reachglio-canine-glioma-madrid", "ReachGlio tests a different way to treat canine glioma", "A new Madrid trial combines SNGR-TNF with temozolomide for canine high-grade glioma. We compare its mechanism with current U.S. glioma trials.", reachglio_body, "Hospital Veterinario Puchol, Johns Hopkins CIGAT and UC Davis CARE", "September 30, 2026", "2026-09-30")

    laverdia_body = f'''<p class="eyebrow">Treatment update · September 29, 2026</p>
<h1>How Laverdia works</h1>
<figure style="margin:18px 0 24px"><img src="{LAVERDIA_IMAGE}" alt="Laverdia verdinexor tablets packaging from Dechra" width="600" height="600" style="display:block;width:100%;height:auto;border-radius:12px"></figure>

<p>Laverdia (verdinexor) is an oral treatment for dogs with lymphoma. It blocks XPO1, a protein involved in moving growth-control proteins out of the cell nucleus. By inhibiting XPO1, verdinexor can keep those proteins in the nucleus, where they may help slow cancer-cell growth and promote cell death.</p>

<p>The practical advantage is that it is given at home as a tablet twice a week, with at least 72 hours between doses.</p>

<h2>What the FDA study showed</h2>

<p>The field study supporting full FDA approval was prospective, randomized, masked and placebo-controlled. It enrolled 160 dogs with measurable B-cell or T-cell lymphoma. Sixty percent were newly diagnosed and 40% had relapsed after previous chemotherapy. All 160 dogs were included in the safety analysis; 134 were included in the effectiveness analysis: 106 received Laverdia and 28 received placebo tablets.</p>

<p>The primary endpoint was time to progression. The median was <strong>37 days with Laverdia and 23 days with placebo</strong>. The difference was statistically significant.</p>

<p>An earlier single-arm study included 58 dogs. An objective response was reported in 20 dogs, or 34.5%, with a median response duration of 18 days. That study used earlier formulations and was not a direct comparison with standard chemotherapy.</p>

<p>These studies show that verdinexor has measurable anticancer activity in canine lymphoma. They do not show that it is equivalent to a multi-drug chemotherapy protocol such as CHOP.</p>

<h2>Side effects reported in the study</h2>

<p>Among 127 dogs treated with Laverdia in the pivotal study, anorexia was reported in 74%, vomiting in 61%, lethargy in 61%, weight loss in 52%, and diarrhea in 43%. Elevated ALT was reported in 22% and thrombocytopenia in 18%. Serious adverse events were reported in 22% of treated dogs.</p>

<p>More than half of the dogs that developed anorexia received additional medication to support appetite. The prescribing information also calls for regular blood and chemistry monitoring. Because verdinexor is an antineoplastic drug, owners are instructed to use chemotherapy-resistant gloves when handling the tablets and when cleaning up urine, feces, saliva or vomit during treatment and for three days after the last dose.</p>

<h2>Where it may fit</h2>

<p>Laverdia may be considered when an owner does not choose multi-drug chemotherapy, when a dog is not a good candidate for a more intensive protocol, or when an oncologist is looking for another systemic treatment option.</p>

<p>For owners comparing Laverdia with a standard lymphoma protocol, the useful numbers are in the FDA data: how many dogs were treated, how long disease control lasted, and how often side effects occurred.</p>

<div class="article-cta"><a href="{FDA_LAVERDIA_FOI}" target="_blank" rel="noopener">Read the FDA Freedom of Information summary</a></div>
<p><a href="{FDA_LAVERDIA_APPROVAL}" target="_blank" rel="noopener">FDA full-approval announcement</a> · <a href="{LAVERDIA_OFFICIAL}" target="_blank" rel="noopener">Official prescribing information from Dechra</a></p>'''
    write_article(root, "laverdia-canine-lymphoma", "How Laverdia works", "Laverdia is an oral FDA-approved treatment for canine lymphoma. The pivotal trial showed a median time to progression of 37 days versus 23 days with placebo.", laverdia_body, "FDA Freedom of Information Summary, FDA approval announcement and Dechra prescribing information", "September 29, 2026", "2026-09-29", LAVERDIA_IMAGE, (600, 600), False)

    # Laverdia article card: keep one canonical page in /news/, but surface it in the Articles library.
    articles_index = root / "articles" / "index.html"
    if articles_index.exists():
        articles_text = articles_index.read_text(encoding="utf-8")
        if LAVERDIA_URL not in articles_text:
            card = f'''<a class="directory-card" href="{LAVERDIA_URL}"><strong>How Laverdia works</strong><span>What the oral lymphoma drug does, what the FDA study showed, and the side effects reported in treated dogs.</span></a>'''
            articles_text = articles_text.replace('<div class="directory-grid">', '<div class="directory-grid">' + card, 1)
            articles_index.write_text(articles_text, encoding="utf-8")

    add_to_sitemap(root, (NEWS_URL, CANCAN_URL, REACHGLIO_URL, TAMU_GI_URL, CORNELL_URL, NC_STATE_URL, WISCONSIN_URL, PURDUE_URL, TAIWAN_IL15_URL, BARC_TRIALS_URL, PENN_CAR_T_URL, LAVERDIA_URL))
    rendered = "\n".join((root / "news" / slug / "index.html").read_text(encoding="utf-8") for slug in ("reachglio-canine-glioma-madrid", "texas-am-feline-gi-lymphoma-radiation", "cornell-smart-start-b-cell-lymphoma", "nc-state-il12-bladder-cancer-deadline", "wisconsin-ptcl-radiopharmaceutical-trial", "purdue-three-cancer-treatment-trials", "taiwan-inhaled-il15-lung-metastases", "barc-dog-cat-cancer-trials", "penn-car-t-histiocytic-sarcoma", "laverdia-canine-lymphoma"))
    required = ("There is no placebo.", "$1,000 toward chemotherapy costs", "September 30, 2026", "There is no placebo group.", "90Y-NM600", "initial screening visit and initial laboratory work are owner-paid", "HIFU followed by CHOP", "H-FIRE before surgery", "Osteosarcoma: HIFU", "has not been shown to improve remission, disease control or survival", "objective response rate was 11%", "phase, enrollment target and interim results have not been published", "whether it improves tumor control has not yet been established", "study treatments and associated procedures are fully funded", "Eligible cats may have oral squamous cell carcinoma that does not involve bone", "A measurable tumor is required for enrollment", "neither has yet demonstrated a clinical benefit in dogs with HS", PENN_CAR_T_OFFICIAL, UF_HS_TRAMETINIB_OFFICIAL, PENN_CAR_T_IMAGE, BARC_TRIALS_OFFICIAL, BARC_SOCIAL_IMAGE, PURDUE_SOCIAL_IMAGE, 'summary_large_image', PURDUE_ABLATION_OFFICIAL, TAIWAN_IL15_OFFICIAL, TAIWAN_IL15_PHASE1, TAIWAN_IL15_PHASE2, CORNELL_OFFICIAL, NC_STATE_OFFICIAL, WISCONSIN_OFFICIAL, '"@type": "NewsArticle"', "Texas A&M is recruiting cats with small-cell gastrointestinal lymphoma", "ReachGlio is testing whether SNGR-TNF can temporarily change the tumor blood vessels", TAMU_GI_OFFICIAL, REACHGLIO_OFFICIAL, HOPKINS_GLIOMA_OFFICIAL, UCD_CARE_OFFICIAL, "Laverdia (verdinexor) is an oral treatment for dogs with lymphoma.", "do not show that it is equivalent to a multi-drug chemotherapy protocol such as CHOP", LAVERDIA_OFFICIAL, LAVERDIA_IMAGE)
    missing = [marker for marker in required if marker not in rendered]
    if missing:
        raise AssertionError(f"News validation failed: {missing}")


if __name__ == "__main__":
    generate_news_section(Path(__file__).resolve().parent / "site")
