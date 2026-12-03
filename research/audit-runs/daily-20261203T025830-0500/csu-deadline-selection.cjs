const fs=require('fs'), assert=require('node:assert/strict'), path=require('path');
global.window={}; global.document={querySelector:()=>null,querySelectorAll:()=>[]};
require(path.resolve('seo/static/matcher/matcher.js'));
const rows=JSON.parse(fs.readFileSync('seo/static/matcher/trials.json'));
const cases=[
 {id:'csu-osa-car-t-met',diagnosis:'Osteosarcoma',facts:{surgery:'Yes',osa_location:'Appendicular — limb bone',metastasis:'Confirmed metastases',weight_known:true,weight:28},reject:[{species:'Cat'},{surgery:'No'},{metastasis:'No known metastases'},{osa_location:'Axial — skull, spine, rib, or pelvis'}],unknown:{metastasis:"I don't know",weight_known:false}},
 {id:'csu-ucc-lapatinib-rt',diagnosis:'Urothelial carcinoma',facts:{},reject:[{species:'Cat'},{cancer:'Osteosarcoma'},{prefs:new Set(['Targeted therapy'])}],unknown:{diagnosis_status:"I don't know"}}
];
for(const c of cases){
 const t=rows.find(q=>q.id===c.id); assert(t); assert.equal(t.recruitment_end,'2027-12-31'); assert.equal(t.recruitment_end_timezone,'America/Denver');
 assert.equal(t.recruitment_end_basis.previous_deadline_basis.published_study_end,'2026-12-31');
 const p={species:'Dog',country:'USA',cancer:c.diagnosis,age_known:false,weight_known:false,diagnosis_status:'Confirmed by pathology/cytology',prefs:new Set(['Surgery','Radiation','Chemotherapy','Immunotherapy','Targeted therapy','Experimental drug']),...c.facts};
 const m=x=>window.__MATCHER_TEST__.matchTrial(t,{...p,...x});
 assert(m({}),c.id+': primary-derived potential candidate');
 for(const bad of c.reject) assert.equal(m(bad),null,c.id+' '+JSON.stringify(bad));
 const pending=m(c.unknown); assert(pending&&pending.unknown.length,c.id+': unanswered facts must be shown');
 console.log(c.id+' PASS date, positive, '+c.reject.length+' hard negatives, unknown screening');
}
