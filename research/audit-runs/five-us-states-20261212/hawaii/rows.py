"""Hawaii care candidates reconciled to exact source scope."""
from collections import Counter
from pathlib import Path
import json
import subprocess

base = Path(__file__).resolve().parent
repo = base.parent / 'vet-trial-matcher'
date = '2026-12-12'
run = 'hi-care-20261212'
reference = f'research/audit-runs/{run}/review.json'
vca = 'https://vcahospitals.com'
verc = 'https://www.verchawaii.com'
family = vca + '/family/specialty'
surgery = ['Surgery']
chemo = ['Local oncology care', 'Chemotherapy']

def row(id, name, city, street, postal, phone, site, verification, services, note, *support):
    return dict(source_id='hi-'+id, name=name, city=city, street=street, postal_code=postal,
                region='HI', country='USA', phone=phone, website=site, verification_url=verification,
                services=services, availability_note=note, supporting_urls=list(support),
                latitude=None, longitude=None, coordinates_unknown=True,
                coordinate_source='Exact building coordinates were not verified.',
                source='Published clinic, location and treatment documentation',
                last_verified=date, audit_run_id=run, review_reference=reference)

rows = [
row('feather-and-fur','Feather & Fur Animal Hospital','Kailua','25 Kaneohe Bay Drive, Suite 260','96734','808-254-1548','https://featherandfur.com/','https://featherandfur.com/pet-oncology-and-chemotherapy-kailua-hi/',chemo+surgery,'The Kailua hospital describes administering chemotherapy and performing tumor removals. Confirm the protocol and treating veterinarian.','https://featherandfur.com/kailua-hi-veterinary-services/','https://featherandfur.com/pet-surgery-kailua-hi/'),
row('at-home-animal-hospital-kahului','At Home Animal Hospital','Kahului','48 Lono Avenue','96732','808-873-0102','https://mauivet.com/','https://mauivet.com/services/pet-chemotherapy',chemo+surgery,'The Kahului hospital lists on-site chemotherapy injections, take-home oral medications and mass removal. Confirm the treating veterinarian and appointment.','https://mauivet.com/hours-location','https://mauivet.com/services/pet-soft-tissue-surgery'),
row('animal-care-and-wellness-center-kula','Animal Care and Wellness Center','Kula','4640 Lower Kula Road','96790','808-876-1000','https://warmvet.com/','https://warmvet.com/services/pet-chemotherapy',chemo,'The Kula practice lists on-site chemotherapy injections and take-home oral medications. Ask which drugs the team can give.'),
row('makawao-veterinary-clinic','Makawao Veterinary Clinic','Makawao','444 Makawao Avenue, Suite A','96768','808-572-9003','https://makawaovet.com/','https://makawaovet.com/chemotherapy-cancer-care/',chemo+['Immunotherapy','Surgery'],'The clinic lists chemotherapy for certain cancers in dogs and cats, cancer immunotherapy and mass removal. Ask which drugs and cancer vaccines are available.','https://makawaovet.com/location-hours/','https://makawaovet.com/surgical-services/'),
row('keauhou-veterinary-hospital','Keauhou Veterinary Hospital','Kailua-Kona','78-6728 Walua Road','96740','808-322-2988','https://keauhouvet.com/','https://keauhouvet.com/comprehensive-care/oncology/',chemo,'The Kona hospital lists chemotherapy and oncology care. Confirm which regimens it administers locally.','https://keauhouvet.com/comprehensive-care/'),
row('petvet-animal-hospital-honolulu','PetVet Animal Hospital','Honolulu','848 Ala Lilikoi Street, Suite 101','96818','808-834-7387','https://petvethawaii.com/','https://petvethawaii.com/services/pet-soft-tissue-surgery',surgery,'The hospital lists mass and tumor removal as part of soft-tissue surgery. Ask about evaluation and pathology.'),
row('pearls-veterinary-surgery','Pearl’s Veterinary Surgery','Honolulu','534 Ohohia Street','96819','808-374-2939','https://pearlsveterinarysurgery.com/','https://pearlsveterinarysurgery.com/services/',surgery,'The Honolulu practice lists mass removal among its outpatient procedures. Ask what the estimate includes and whether your pet’s case is suitable.','https://pearlsveterinarysurgery.com/contact/'),
row('honolulu-pet-clinic','The Honolulu Pet Clinic','Honolulu','1115 Young Street','96814','808-593-9336','https://www.thehonolulupetclinic.com/','https://www.thehonolulupetclinic.com/services/surgery.html',surgery,'The clinic describes local biopsy and removal of masses. Ask which veterinarian will see your pet.'),
row('island-veterinary-care','Island Veterinary Care','Honolulu','830 Coolidge Street','96826','808-944-0003','https://www.islandveterinarycare.com/','https://www.islandveterinarycare.com/surgery',surgery,'The practice lists mass and tumor surgery and names Bert Lau and Rachael Lau in its surgical description. Call to confirm the procedure and availability.','https://www.islandveterinarycare.com/dr-rachael-lau'),
row('oahu-veterinary-clinic','Oahu Veterinary Clinic','Honolulu','1347 Kapiolani Boulevard, Suite 101','96814','808-427-1000','https://oahuvc.com/','https://oahuvc.com/services/',surgery,'The practice lists mass removal and asks owners to book a surgical consultation.'),
row('kakaako-pet-hospital','Kakaʻako Pet Hospital','Honolulu','815 Queen Street','96813','808-592-9999','https://www.kakaakopethospital.com/','https://www.kakaakopethospital.com/service-categories/surgeries-and-dentals',surgery,'The hospital lists mass removals. Ask about evaluation, case scope and biopsy.','https://www.kakaakopethospital.com/team'),
row('aloha-affordable-veterinary-services','Aloha Affordable Veterinary Services','Aiea','98-199 Kamehameha Highway, Suite F2','96701','808-445-3624','https://alohaaffordablevet.com/','https://alohaaffordablevet.com/services/pet-soft-tissue-surgery',surgery,'The Aiea clinic lists mass removal and cryosurgery for small skin lesions. Confirm whether its team can take your pet’s case.','https://alohaaffordablevet.com/location-and-hours','https://alohaaffordablevet.com/services/pet-cryotherapy'),
row('purradise-cat-care','Purradise Cat Care','Honolulu','1131 Kapahulu Avenue','96816','808-732-8884','https://www.purradisecatcare.com/','https://www.purradisecatcare.com/cryosurgery',surgery,'The cat-only practice lists cryosurgery for selected lesions. Ask whether it applies to your cat’s mass.','https://www.purradisecatcare.com/contact-9'),
row('vca-university-animal-hospital','VCA University Animal Hospital','Honolulu','2728 Woodlawn Drive','96822','808-988-2111',vca+'/university-hi',vca+'/university-hi/services/primary-care/general-surgery',surgery,'The branch lists lump removal and biopsy. Ask the branch if it currently gives chemotherapy or refers those cases. A legacy directory lists chemotherapy.',vca+'/university-hi/contact-us'),
row('vca-kaneohe-animal-hospital','VCA Kaneohe Animal Hospital','Kaneohe','45-608 Kamehameha Highway','96744','808-236-2414',vca+'/kaneohe',vca+'/kaneohe/services/primary-care/general-surgery',surgery,'The branch lists lump removal and biopsy. Ask about the procedure and appointment.',vca+'/kaneohe/contact-us'),
row('vca-waipahu-animal-hospital','VCA Waipahu Animal Hospital','Waipahu','94-810 Moloalo Street, Suite 115','96797','808-671-1751',vca+'/waipahu',vca+'/waipahu/services/primary-care/general-surgery',surgery,'The branch lists lump removal and biopsy. Contact the team about surgical evaluation.',vca+'/waipahu/contact-us'),
row('kauai-veterinary-clinic','Kauai Veterinary Clinic','Lihue','1864 Haleukana Street','96766','808-245-4748','https://www.kauaiveterinary.com/','https://www.kauaiveterinary.com/services/',surgery,'The Lihue clinic lists tumor removal, outside laboratory biopsy analysis and cryosurgery. Ask about suitability and scheduling.','https://www.kauaiveterinary.com/contact/'),
row('kauai-north-shore-animal-clinic','Kauaʻi North Shore Animal Clinic','Kilauea','2555 Ala Namahana Parkway, Suite 900','96754','808-755-8728','https://www.kauainorthshoreanimalclinic.com/','https://www.kauainorthshoreanimalclinic.com/services/surgical.html',surgery,'The clinic lists mass removal and cryosurgery for selected lesions. Ask whether the procedure would be done by its regular team or a visiting surgeon.'),
row('paradise-animal-clinic-kalaheo','Paradise Animal Clinic','Kalaheo','2-2514 Kaumualii Highway, Suite 109','96741','808-332-7315','https://www.paradiseanimalclinic.com/','https://paradiseanimalclinic.com/surgical-faqs.pml',surgery,'The Kalaheo clinic describes tumor removals in its surgical instructions. Confirm case scope and access.'),
row('kahului-animal-hospital','Kahului Animal Hospital','Kahului','111 Hana Highway, Suite 106','96732','808-871-7387','https://kahuluianimalhospital.com/','https://kahuluianimalhospital.com/10-2/',surgery,'The practice lists cancer surgery among its operations and describes Terry Smith’s surgical experience. Call to confirm the procedure and appointment.','https://kahuluianimalhospital.com/our-team/'),
row('maui-lani-veterinary-hospital','Maui Lani Veterinary Hospital','Kahului','40 Paʻa Street','96732','808-868-2552','https://www.mauilaniveterinaryhospital.com/','https://www.mauilaniveterinaryhospital.com/services/pets/pet-surgery-maui',surgery,'The Kahului hospital lists tumor and mass removals. The practice requires an exam before surgery.','https://www.mauilaniveterinaryhospital.com/contact-us'),
row('south-maui-animal-clinic','South Maui Animal Clinic','Kihei','115 Kio Loop','96753','808-446-4010','https://www.thrivepetcare.com/locations/hawaii/kihei/south-maui-animal-clinic','https://electives.vet.osu.edu/offsite-electives/south-maui-animal-clinic-hi',surgery,'The clinic’s veterinary elective description lists mass removal. Confirm which cases the Kihei team can take.'),
row('ali-i-veterinary-hospital-kona','Aliʻi Veterinary Hospital','Kailua-Kona','75-349 Hualalai Road','96740','808-329-8999','https://aliivet.com/','https://aliivet.com/surgical-faq/',surgery,'The Kona hospital describes tumor removals in its surgical instructions. Ask which procedures it can perform locally.','https://aliivet.com/contact-us/'),
row('big-island-pet-care-center','Big Island Pet Care Center','Keaau','15-1518 28th Street','96749','808-966-5402','https://bigislandpetcarecenter.org/','https://bigislandpetcarecenter.org/pet-surgery-keeau-hawaiian-paradise-park/',surgery,'The Keaau clinic lists mass removal for dogs and cats and says it accepts new patients. Ask about the proposed procedure and booking.'),
row('kohala-vet-clinic','Kohala Vet Clinic','Kapaau','54-3695 Akoni Pule Highway','96755','808-889-6405','https://www.kohalavetclinic.com/','https://www.kohalavetclinic.com/',surgery,'The North Kohala practice lists outpatient mass removal. Call to confirm the procedure and appointment.'),
]
mobile = row('sunrise-veterinary-surgical-services','Sunrise Veterinary Surgical Services','','','','','https://www.sunrisevetsurg.com/','https://www.sunrisevetsurg.com/',surgery,'Lisa Anderson, DACVS-SA, provides mobile surgery and lists extensive mass removal and reconstruction. The service works through referring veterinarians on Kauaʻi, Maui and Hawaiʻi Island.','https://www.sunrisevetsurg.com/about','https://online.acvs.org/acvsssa/rflcustomdisplay.detail_page?p_vendor_serno=112171')
mobile.update(location_type='mobile', service_area='Kauaʻi, Maui and Hawaiʻi Island', care_delivery='veterinarian-coordinated surgery at host clinic')
rows.append(mobile)

def write(name,value):
    (base / name).write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n')

def main():
    catalog = json.loads((repo/'data/oncology_centers.json').read_text())
    baseline = subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip()
    originals = {r['name']:r for r in catalog['centers'] if r['country']=='USA' and r['region']=='HI'}
    field_sets = {
        'VCA Gentle Vets Animal Hospital':dict(source_id='vca-gentle-vets-animal-hospital',services=['Chemotherapy','Surgery'],
            supporting_urls=[vca+'/gentle-vets/services/primary-care/general-surgery',vca+'/gentle-vets'],
            availability_note='The Hawaiʻi Kai branch lists chemotherapy, lump removal and biopsy. Ask which drugs it can give and whether it can take your pet’s case.'),
        'Veterinary Emergency + Referral Center of Hawaii':dict(source_id='veterinary-emergency-referral-center-of-hawaii',
            services=['Medical oncology','Chemotherapy','Immunotherapy','Surgery','Targeted therapy','Surgical oncology'],
            supporting_urls=[verc+'/staff/kaitlin-esson',verc+'/staff/kathryn-a-pitt',verc+'/our-referral-process','https://online.acvs.org/acvsssa/rflcustomdisplay.detail_page?p_vendor_serno=110944'],
            availability_note='Kaitlin Esson, DACVIM (Oncology), and Kathryn Pitt, DACVS-SA and Fellow, Surgical Oncology, are on the Honolulu team. For stable cases, ask your veterinarian to send a referral and records, then call to book.'),
        'VCA Family and Oahu Veterinary Specialty Center':dict(source_id='vca-family-and-oahu-veterinary-specialty-center',
            services=['Medical oncology','Chemotherapy','Immunotherapy','Radiation oncology','Surgery'],
            supporting_urls=[family+'/team/lucy-teddy',family+'/departments/oncology/chemotherapy',family+'/departments/surgery',family+'/departments/oncology/radiation-oncology-services-overview'],
            availability_note='Lucy Teddy, DACVIM (Oncology), is listed for medical oncology. The Pearl City hospital describes chemotherapy and tumor surgery. Confirm whether radiation and ONCEPT are currently given at this address before planning travel.'),
    }
    updates = []
    for name, fields in field_sets.items():
        old = originals[name]
        new = dict(old)
        new.update(fields)
        new.update(last_verified=date, audit_run_id=run, review_reference=reference)
        updates.append(dict(identity={k:old[k] for k in ('name','street','city','region','country')},old=old,new=new))
    others = [x for x in originals.values() if x['name'] not in field_sets]
    existing = {(x['name'].casefold(),x['postal_code']) for x in catalog['centers']}
    assert not any((x['name'].casefold(),x['postal_code']) in existing for x in rows)
    all_rows = [*rows, *(u['new'] for u in updates), *others]
    write('proposed_changes.json',dict(run_id=run,territory='HI',baseline_sha=baseline,add=rows,update=updates))
    print(Counter(r.get('location_type','physical') for r in all_rows), sum('Chemotherapy' in r['services'] for r in all_rows))

if __name__ == '__main__':
    main()
