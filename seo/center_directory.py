"""Central physical-location directory for institution pages and study sites.

All center-page and participating-site addresses come from this file whenever
we know the physical location. Catalog spelling variants are resolved through
one shared normalizer so address lookup behaves the same everywhere.
"""
from __future__ import annotations
import re

LOCATIONS = {
    # Universities / teaching hospitals — USA
    "Colorado State University Flint Animal Cancer Center": "Flint Animal Cancer Center, 300 W Drake Rd, Fort Collins, CO 80523",
    "Auburn University College of Veterinary Medicine": "Bailey Small Animal Teaching Hospital, 1220 Wire Rd, Auburn, AL 36849",
    "Cornell University College of Veterinary Medicine": "Cornell University Hospital for Animals, 930 Campus Rd, Ithaca, NY 14853",
    "Iowa State University College of Veterinary Medicine": "Lloyd Veterinary Medical Center, 1800 S Riverside Dr, Ames, IA 50011",
    "Kansas State University College of Veterinary Medicine": "Veterinary Health Center, 1800 Denison Ave, Manhattan, KS 66506",
    "Louisiana State University School of Veterinary Medicine": "LSU Veterinary Teaching Hospital, 1909 Skip Bertman Dr, Baton Rouge, LA 70803",
    "Michigan State University College of Veterinary Medicine": "Michigan State University Veterinary Medical Center, 736 Wilson Rd, East Lansing, MI 48824",
    "Mississippi State University College of Veterinary Medicine": "Animal Health Center, 240 Wise Center Dr, Mississippi State, MS 39762",
    "NC State College of Veterinary Medicine": "NC State Veterinary Hospital, 1052 William Moore Dr, Raleigh, NC 27607",
    "Ohio State University College of Veterinary Medicine": "The Ohio State University Veterinary Medical Center, 601 Vernon L Tharp St, Columbus, OH 43210",
    "Oklahoma State University College of Veterinary Medicine": "Boren Veterinary Medical Teaching Hospital, 2065 W Farm Rd, Stillwater, OK 74078",
    "Oregon State University Carlson College of Veterinary Medicine": "Lois Bates Acheson Veterinary Teaching Hospital, Magruder Hall, 700 SW 30th St, Corvallis, OR 97331",
    "Purdue University College of Veterinary Medicine": "Purdue University Veterinary Hospital, 625 Harrison St, West Lafayette, IN 47907",
    "Texas A&M School of Veterinary Medicine": "Texas A&M Small Animal Teaching Hospital, 408 Raymond Stotzer Pkwy, College Station, TX 77845",
    "Tufts University Cummings School of Veterinary Medicine": "Henry and Lois Foster Hospital for Small Animals, 200 Westboro Rd, North Grafton, MA 01536",
    "UC Davis Veterinary Center for Clinical Trials": "UC Davis Veterinary Medical Teaching Hospital, 1 Garrod Dr, Davis, CA 95616",
    "University of Florida College of Veterinary Medicine": "UF Small Animal Hospital, 2015 SW 16th Ave, Gainesville, FL 32608",
    "University of Georgia College of Veterinary Medicine": "UGA Veterinary Teaching Hospital, 2200 College Station Rd, Athens, GA 30602",
    "University of Illinois College of Veterinary Medicine": "University of Illinois Veterinary Teaching Hospital, 1008 W Hazelwood Dr, Urbana, IL 61802",
    "University of Minnesota College of Veterinary Medicine": "University of Minnesota Veterinary Medical Center, 1365 Gortner Ave, St Paul, MN 55108",
    "University of Missouri College of Veterinary Medicine": "University of Missouri Veterinary Health Center, 900 E Campus Dr, Columbia, MO 65211",
    "University of Pennsylvania School of Veterinary Medicine": "Penn Vet Ryan Veterinary Hospital, 3900 Spruce St, Philadelphia, PA 19104",
    "University of Tennessee College of Veterinary Medicine": "UT Veterinary Medical Center, 2407 River Dr, Knoxville, TN 37996",
    "University of Wisconsin–Madison School of Veterinary Medicine": "UW Veterinary Care, 2015 Linden Dr, Madison, WI 53706",
    "Virginia-Maryland College of Veterinary Medicine / Virginia Tech": "Veterinary Teaching Hospital, 245 Duck Pond Dr, Blacksburg, VA 24061",
    "Washington State University College of Veterinary Medicine": "WSU Veterinary Teaching Hospital, 205 Ott Rd, Pullman, WA 99164",
    "UT Southwestern Veterinary Research and Oncology Clinic": "Veterinary Research and Oncology Clinic, 5801 Forest Park Rd, Dallas, TX 75235",

    # Universities / teaching hospitals — international
    "University of Évora Veterinary Hospital": "Hospital Veterinário, Universidade de Évora, Herdade da Mitra, Apartado 94, 7002-554 Évora, Portugal",
    "University of Zurich Veterinary Hospital": "Universitäres Tierspital Zürich, Winterthurerstrasse 260, 8057 Zürich, Switzerland",
    "University of Milan Veterinary Teaching Hospital (Lodi)": "Ospedale Veterinario Universitario, Via dell'Università 6, 26900 Lodi LO, Italy",
    "Ontario Veterinary College — University of Guelph": "Ontario Veterinary College, University of Guelph, 50 Stone Rd E, Guelph, ON N1G 2W1, Canada",
    "Hospital for Sick Children": "The Hospital for Sick Children, 555 University Ave, Toronto, ON M5G 1X8, Canada",
    "University Hospital for Companion Animals — University of Copenhagen": "University Hospital for Companion Animals, Dyrlægevej 16, 1870 Frederiksberg C, Denmark",
    "Ghent University Faculty of Veterinary Medicine": "Ghent University Faculty of Veterinary Medicine, Salisburylaan 133, 9820 Merelbeke, Belgium",
    "AniCura Ospedale Veterinario I Portoni Rossi": "Ospedale Veterinario I Portoni Rossi, Via Roma 57/A, 40069 Zola Predosa BO, Italy",
    "National Taiwan University Veterinary Hospital": "National Taiwan University Veterinary Hospital, No. 153, Sec. 3, Keelung Rd, Da'an Dist, Taipei City 10672, Taiwan",
    "National Chung Hsing University Veterinary Teaching Hospital": "National Chung Hsing University Veterinary Teaching Hospital, No. 21, Sec. 1, Xiangshang Rd, West Dist, Taichung City, Taiwan",
    "AniCura Atlântico Hospital Veterinário": "AniCura Atlântico Hospital Veterinário, Rua Quintino António Gomes 12, 2640-402 Mafra, Portugal",
    "CHV AniCura Armonia": "CHV AniCura Armonia, 500 rue le Chatelier, 38090 Vaulx-Milieu, France",
    "VetAgro Sup CHUVAC": "Centre hospitalier universitaire vétérinaire des animaux de compagnie, 1 avenue Bourgelat, 69280 Marcy-l'Étoile, France",
    "North Downs Specialist Referrals": "North Downs Specialist Referrals, The Friesian Buildings 3 & 4, Brewerstreet Dairy Business Park, Brewer Street, Bletchingley, Surrey RH1 4QP, UK",
    "Royal Veterinary College Queen Mother Hospital for Animals": "Queen Mother Hospital for Animals, Hawkshead Lane, North Mymms, Hatfield, Hertfordshire AL9 7TA, UK",
    "University of Liverpool Small Animal Teaching Hospital": "Small Animal Teaching Hospital, Leahurst Campus, Chester High Road, Neston, Wirral CH64 7TE, UK",
    "Royal (Dick) School of Veterinary Studies": "Royal (Dick) School of Veterinary Studies, Easter Bush Campus, Midlothian EH25 9RG, UK",
    "Southfields Veterinary Specialists": "Southfields Veterinary Specialists, Cranes Point, Gardiners Lane South, Basildon, Essex SS14 3AP, UK",
    "Dick White Referrals": "Dick White Referrals, Station Farm, London Road, Six Mile Bottom, Cambridgeshire CB8 0UH, UK",
    "AniCura AOI - Animal Oncology and Imaging Center": "AniCura AOI - Animal Oncology and Imaging Center, Rothusstrasse 2a, 6331 Hünenberg, Switzerland",
    "CHV Frégis": "Centre Hospitalier Vétérinaire Frégis, 9 rue de Verdun, 94250 Gentilly, France",
    "Evidensia Veterinary Hospital Nieuwegein": "Evidensia Veterinary Hospital Nieuwegein, Yalelaan 108, 3584 CM Utrecht, Netherlands",
    "Utrecht University Faculty of Veterinary Medicine": "University Clinic for Companion Animal Health, Yalelaan 108, 3584 CM Utrecht, Netherlands",

    # Independent / specialty / research centers
    "Aurelius Biotherapeutics": "Aurelius Biotherapeutics, 720 Virginia St, Bellingham, WA 98225",
    "Colorado Animal Specialty & Emergency (CASE)": "Colorado Animal Specialty & Emergency, 2972 Iris Ave, Boulder, CO 80301",
    "Overland Park Veterinary Emergency & Specialty": "Overland Park Veterinary Emergency & Specialty, 8301 W 163rd St, Overland Park, KS 66223",
    "Massachusetts Veterinary Referral Hospital": "Massachusetts Veterinary Referral Hospital, 20 Cabot Rd, Woburn, MA 01801",
    "Peak Veterinary Referral Center": "Peak Veterinary Referral Center, 158 Hurricane Ln, Williston, VT 05495",
    "Mission Veterinary Emergency & Specialty": "Mission Veterinary Emergency & Specialty, 5914 Johnson Dr, Mission, KS 66202",
    "Gulf Coast Veterinary Specialists": "Gulf Coast Veterinary Specialists, 8042 Katy Fwy, Houston, TX 77024",
    "First Coast Veterinary Specialists & Emergency": "First Coast Veterinary Specialists & Emergency, 301 Jacksonville Dr, Jacksonville Beach, FL 32250",
    "Summit Veterinary Referral Center": "Summit Veterinary Referral Center, 2505 S 80th St, Tacoma, WA 98409",
    "CARE Center Cincinnati": "CARE Center, 6995 E Kemper Rd, Cincinnati, OH 45249",
    "SAGE Veterinary Centers": "SAGE Veterinary Centers, 600 Alabama St, San Francisco, CA 94110",
    "Schwarzman Animal Medical Center": "Schwarzman Animal Medical Center, 510 E 62nd St, New York, NY 10065",
    "Veterinary Specialty Hospital - Sorrento Valley": "Veterinary Specialty Hospital, 10435 Sorrento Valley Rd, San Diego, CA 92121",
    "Veterinary Specialty Hospital - North County": "Veterinary Specialty Hospital - North County, 2055 Montiel Rd, San Marcos, CA 92069",
    "Veterinary Emergency + Referral Center": "Veterinary Emergency + Referral Center, 4800 N Davis Hwy, Pensacola, FL 32503",
    "Veterinary Emergency + Referral Center - Honolulu": "Veterinary Emergency + Referral Center of Hawaii, 345 N Nimitz Highway, Unit C, Honolulu, HI 96817",
    "Pet Emergency and Specialty Center of Marin": "Pet Emergency and Specialty Center of Marin, 901 Francisco Blvd E, San Rafael, CA 94901",
    "Veterinary Referral Center of Central Oregon": "VRCCO East, 62889 NE Oxford Ct, Bend, OR 97701",
    "Johns Hopkins Center for Image-Guided Animal Therapy (CIGAT)": "Johns Hopkins CIGAT, 600 N Wolfe St, Park 311, Baltimore, MD 21287",
    "Metropolitan Veterinary Hospital - Akron": "Metropolitan Veterinary Hospital, 1053 S Cleveland-Massillon Rd, Akron, OH 44321",
    "Metropolitan Veterinary Hospital - Cleveland East": "Metropolitan Veterinary Hospital, 734 Alpha Dr, Highland Heights, OH 44143",
    "WVRC Grafton": "WVRC Grafton, 1381 Port Washington Rd, Grafton, WI 53024",
    "WVRC Racine Kenosha": "WVRC Racine/Kenosha, 1123 58th Ave, Somers, WI 53144",
    "WVRC Waukesha": "WVRC Waukesha, W239 N1046 Pewaukee Rd, Waukesha, WI 53188",
    "Southeast Veterinary Oncology & Internal Medicine - Orange Park": "Southeast Veterinary Oncology & Internal Medicine, 304 Corporate Way, Orange Park, FL 32073",
    "Southeast Veterinary Oncology & Internal Medicine - Jacksonville": "Southeast Veterinary Oncology & Internal Medicine, 14333 Beach Blvd, Suite 42, Jacksonville, FL 32250",
    "Atlantic Veterinary Internal Medicine & Oncology - Annapolis": "Atlantic Veterinary Internal Medicine & Oncology, 808 Bestgate Rd, Annapolis, MD 21401",
    "Atlantic Veterinary Internal Medicine & Oncology - Hunt Valley": "Atlantic Veterinary Internal Medicine & Oncology, 10626 York Rd, Cockeysville, MD 21030",
    "Hospital Veterinario Peña Jasso": "Hospital Veterinario Peña Jasso, Blvd Costero 1548, Playa de Ensenada, Ensenada, Baja California 22880, Mexico",
    "Evergreen Animal Hospital": "Evergreen Animal Hospital, No. 78 Guangzhou St, Wanhua Dist, Taipei City, Taiwan",
    "Duma Animal Hospital": "Duma Animal Hospital, No. 136 Zhongyuan St, Zhonghe Dist, New Taipei City, Taiwan",
    "Bubble Animal Hospital": "Bubble Animal Hospital, No. 102, Sec. 1, Longde Rd, Nantun Dist, Taichung City, Taiwan",
    "Jimmy Harry Animal Hospital": "Jimmy Harry Animal Hospital, No. 250 Dasheng St, Nantun Dist, Taichung City 408, Taiwan",
    "Woke Animal Hospital": "Woke Animal Hospital, No. 776, Sec. 4, Wenxin Rd, Beitun Dist, Taichung City, Taiwan",
    "中興梅西動物醫療中心": "中興梅西動物醫療中心, No. 498, Wenfu Rd, Zuoying Dist., Kaohsiung City, Taiwan",

    # MedVet study locations
    "MedVet Salt Lake City": "MedVet Salt Lake City, 331 W Bearcat Dr, Salt Lake City, UT 84115",
    "MedVet Cincinnati": "MedVet Cincinnati, 3964 Red Bank Rd, Cincinnati, OH 45227",
    "MedVet Cleveland": "MedVet Cleveland, 20400 Emerald Pkwy, Cleveland, OH 44135",
    "MedVet Pittsburgh": "MedVet Pittsburgh, 2810 Washington Rd, McMurray, PA 15317",
    "MedVet Chicago": "MedVet Chicago, 3305 N California Ave, Chicago, IL 60618",
}

LOCATION_GROUPS = {
    "Southeast Veterinary Oncology & Internal Medicine": (
        "Southeast Veterinary Oncology & Internal Medicine - Orange Park",
    ),
    "Atlantic Veterinary Internal Medicine & Oncology": (
        "Atlantic Veterinary Internal Medicine & Oncology - Annapolis",
        "Atlantic Veterinary Internal Medicine & Oncology - Hunt Valley",
    ),
}

ALIASES = {
    "Massachusetts Veterinary Referral Hospital (MVRH)": "Massachusetts Veterinary Referral Hospital",
    "Gulf Coast Veterinary Specialists (GCVS)": "Gulf Coast Veterinary Specialists",
    "SAGE": "SAGE Veterinary Centers",
    "SAGE – San Francisco": "SAGE Veterinary Centers",
    "Colorado Animal Specialty & Emergency (CASE) / Ethos Discovery": "Colorado Animal Specialty & Emergency (CASE)",
    "CASE": "Colorado Animal Specialty & Emergency (CASE)",
    "Veterinary Specialty Hospital": "Veterinary Specialty Hospital - Sorrento Valley",
    "Veterinary Specialty Hospital – North County": "Veterinary Specialty Hospital - North County",
    "Veterinary Emergency Referral Center": "Veterinary Emergency + Referral Center",
    "Veterinary Referral Center of Central Oregon / CASTR Alliance": "Veterinary Referral Center of Central Oregon",
    "Veterinary Referral Center of Central Oregon (VRCCO)": "Veterinary Referral Center of Central Oregon",
    "WVRC Racine/Kenosha": "WVRC Racine Kenosha",
    "Metropolitan Veterinary Hospital": "Metropolitan Veterinary Hospital - Akron",
    "University of Florida": "University of Florida College of Veterinary Medicine",
    "University of Florida Veterinary Hospitals": "University of Florida College of Veterinary Medicine",
    "University of Florida Vet Med": "University of Florida College of Veterinary Medicine",
    "University of Illinois": "University of Illinois College of Veterinary Medicine",
    "University of Illinois Veterinary Teaching Hospital": "University of Illinois College of Veterinary Medicine",
    "University of Illinois Vet Med": "University of Illinois College of Veterinary Medicine",
    "University of Pennsylvania": "University of Pennsylvania School of Veterinary Medicine",
    "University of Pennsylvania School of Veterinary Medicine — Comparative Immunotherapy Program": "University of Pennsylvania School of Veterinary Medicine",
    "University of Pennsylvania School of Veterinary Medicine — Atherton Laboratory": "University of Pennsylvania School of Veterinary Medicine",
    "Penn Vet": "University of Pennsylvania School of Veterinary Medicine",
    "University of Minnesota": "University of Minnesota College of Veterinary Medicine",
    "University of Minnesota Veterinary Medical Center": "University of Minnesota College of Veterinary Medicine",
    "University of Minnesota Canine Brain Tumor Program": "University of Minnesota College of Veterinary Medicine",
    "University of Minnesota Vet Med": "University of Minnesota College of Veterinary Medicine",
    "Tufts University": "Tufts University Cummings School of Veterinary Medicine",
    "Tufts Cummings School of Veterinary Medicine": "Tufts University Cummings School of Veterinary Medicine",
    "Cummings School of Veterinary Medicine, Tufts University": "Tufts University Cummings School of Veterinary Medicine",
    "Tufts Cummings Vet": "Tufts University Cummings School of Veterinary Medicine",
    "Tufts University Foster Hospital for Small Animals": "Tufts University Cummings School of Veterinary Medicine",
    "Michigan State University": "Michigan State University College of Veterinary Medicine",
    "Michigan State University Veterinary Medical Center": "Michigan State University College of Veterinary Medicine",
    "Michigan State Vet Med": "Michigan State University College of Veterinary Medicine",
    "Cornell University": "Cornell University College of Veterinary Medicine",
    "Cornell Vet": "Cornell University College of Veterinary Medicine",
    "University of Georgia": "University of Georgia College of Veterinary Medicine",
    "University of Georgia Vet Med": "University of Georgia College of Veterinary Medicine",
    "Purdue University": "Purdue University College of Veterinary Medicine",
    "Purdue University Veterinary Hospital": "Purdue University College of Veterinary Medicine",
    "Ohio State University": "Ohio State University College of Veterinary Medicine",
    "Ohio State University Veterinary Medical Center": "Ohio State University College of Veterinary Medicine",
    "The Ohio State University Veterinary Medical Center": "Ohio State University College of Veterinary Medicine",
    "Ohio State Vet Medical Center": "Ohio State University College of Veterinary Medicine",
    "Texas A&M University": "Texas A&M School of Veterinary Medicine",
    "Texas A&M Small Animal Teaching Hospital": "Texas A&M School of Veterinary Medicine",
    "Texas A&M Veterinary Medical Teaching Hospital": "Texas A&M School of Veterinary Medicine",
    "Texas A&M Vet Med": "Texas A&M School of Veterinary Medicine",
    "Colorado State University": "Colorado State University Flint Animal Cancer Center",
    "Colorado State University Veterinary Teaching Hospital": "Colorado State University Flint Animal Cancer Center",
    "Colorado State Flint Animal Cancer Center": "Colorado State University Flint Animal Cancer Center",
    "University of Missouri Veterinary Health Center": "University of Missouri College of Veterinary Medicine",
    "University of Missouri Vet Med": "University of Missouri College of Veterinary Medicine",
    "LSU Veterinary Teaching Hospital": "Louisiana State University School of Veterinary Medicine",
    "LSU Vet Med": "Louisiana State University School of Veterinary Medicine",
    "Washington State University Veterinary Teaching Hospital": "Washington State University College of Veterinary Medicine",
    "NC State Veterinary Hospital": "NC State College of Veterinary Medicine",
    "NC State Vet Hospital": "NC State College of Veterinary Medicine",
    "UC Davis": "UC Davis Veterinary Center for Clinical Trials",
    "UC Davis Veterinary Medical Teaching Hospital": "UC Davis Veterinary Center for Clinical Trials",
    "Virginia Tech Vet Med": "Virginia-Maryland College of Veterinary Medicine / Virginia Tech",
    "Johns Hopkins CIGAT": "Johns Hopkins Center for Image-Guided Animal Therapy (CIGAT)",
    "Auburn Vet Med": "Auburn University College of Veterinary Medicine",
    "University of Zurich — Division of Radiation Oncology": "University of Zurich Veterinary Hospital",
    "Universitäres Tierspital Zürich / University of Zurich": "University of Zurich Veterinary Hospital",
    "University of Zurich Vet Hospital": "University of Zurich Veterinary Hospital",
    "University of Zurich Veterinary Teaching Hospital": "University of Zurich Veterinary Hospital",
    "Universitäres Tierspital Zürich": "University of Zurich Veterinary Hospital",
    "AniCura I Portoni Rossi / University of Teramo": "AniCura Ospedale Veterinario I Portoni Rossi",
    "University of Milan Vet Hospital": "University of Milan Veterinary Teaching Hospital (Lodi)",
    "Ontario Veterinary College": "Ontario Veterinary College — University of Guelph",
    "University Hospital for Companion Animals, University of Copenhagen": "University Hospital for Companion Animals — University of Copenhagen",
    "VetAgro Sup — Service of Cancerology": "VetAgro Sup CHUVAC",
    "North Downs Specialist Referrals (NDSR)": "North Downs Specialist Referrals",
    "Royal (Dick) School of Veterinary Studies — Kelly Blacklock": "Royal (Dick) School of Veterinary Studies",
    "UK multicenter study — Royal Veterinary College lead": "Royal Veterinary College Queen Mother Hospital for Animals",
    "AniCura AOI – Animal Oncology and Imaging Center / ETH Zürich": "AniCura AOI - Animal Oncology and Imaging Center",
    "Evergreen Animal Hospital (長青動物醫院), Taipei": "Evergreen Animal Hospital",
    "Evergreen Animal Hospital — Taipei": "Evergreen Animal Hospital",
    "Duma Animal Hospital (中和杜瑪動物醫院)": "Duma Animal Hospital",
    "Bubble Animal Hospital (泡泡動物醫院)": "Bubble Animal Hospital",
    "Jimmy Harry Animal Hospital (吉米哈利動物醫院)": "Jimmy Harry Animal Hospital",
    "沃可動物醫院": "Woke Animal Hospital",
    "中興梅西動物醫院": "中興梅西動物醫療中心",
}


def normalize(value):
    text = str(value or "").casefold().replace("&", " and ")
    # Keep Unicode letters and numbers: discarding them can assign the address
    # of one clinic to every other clinic whose name is written in that script.
    return re.sub(r"[\W_]+", " ", text).strip()


_CANONICAL_INDEX = {key: name for name in LOCATIONS if (key := normalize(name))}
for alias, canonical in ALIASES.items():
    if (key := normalize(alias)) and canonical in LOCATIONS:
        _CANONICAL_INDEX[key] = canonical
_INDEX = {key: LOCATIONS[canonical] for key, canonical in _CANONICAL_INDEX.items()}
_GROUP_INDEX = {normalize(k): tuple(v) for k, v in LOCATION_GROUPS.items()}


def canonical_name_for(name):
    return _CANONICAL_INDEX.get(normalize(name), "")


def addresses_for(name, city=""):
    key=normalize(name)
    # The current branch catalog distinguishes Cleveland East from Akron.
    # A shared hospital name must not replace an explicit study-site city.
    if key == normalize("Metropolitan Veterinary Hospital"):
        if normalize(city) in {"cleveland", "cleveland east", "highland heights"}:
            return [LOCATIONS["Metropolitan Veterinary Hospital - Cleveland East"]]
        if normalize(city) in {"akron", "copley"}:
            return [LOCATIONS["Metropolitan Veterinary Hospital - Akron"]]
    if key in {normalize("Veterinary Emergency + Referral Center"), normalize("Veterinary Emergency Referral Center")} and normalize(city) == "honolulu":
        return [LOCATIONS["Veterinary Emergency + Referral Center - Honolulu"]]
    if key in _GROUP_INDEX:
        return [LOCATIONS[x] for x in _GROUP_INDEX[key] if x in LOCATIONS]
    one=_INDEX.get(key, "")
    return [one] if one else []


def address_for(name, city=""):
    vals=addresses_for(name, city)
    return vals[0] if len(vals)==1 else ""


def address_is_complete(address, country=""):
    text = " ".join(str(address or "").split())
    if not text or not re.search(r"\d", text):
        return False
    country_key = normalize(country)
    if country_key in {"usa", "united states", "united states of america"}:
        return bool(re.search(r"\b[A-Z]{2}\s+\d{5}(?:-\d{4})?\b", text, re.I))
    if country_key == "canada":
        return bool(re.search(r"\b[A-Z]\d[A-Z][ -]?\d[A-Z]\d\b", text, re.I))
    if country_key in {"uk", "united kingdom", "great britain", "england", "scotland", "wales"}:
        return bool(re.search(r"\b[A-Z]{1,2}\d[A-Z\d]?\s*\d[A-Z]{2}\b", text, re.I))
    return len([p for p in text.split(",") if p.strip()]) >= 3
