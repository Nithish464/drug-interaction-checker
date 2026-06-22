"""
gen_data.py
Generates data/drugs.json and data/interactions.json — a curated, FDA/DrugBank-style
sample dataset for the Drug Interaction Checker demo.

This is NOT a clinical database. Severity labels, mechanisms and recommendations are
simplified for educational/demo purposes only. Run once to (re)build the JSON files:
    python3 gen_data.py
"""
import json
import os

DRUGS = [
    # id, name, brand_names, drug_class, description
    ("warfarin", "Warfarin", ["Coumadin", "Jantoven"], "Anticoagulant", "Vitamin K antagonist used to prevent and treat blood clots."),
    ("aspirin", "Aspirin", ["Bayer", "Ecotrin"], "Antiplatelet / NSAID", "Irreversibly inhibits platelet aggregation; used for cardioprotection and pain."),
    ("clopidogrel", "Clopidogrel", ["Plavix"], "Antiplatelet", "P2Y12 inhibitor that prevents platelet aggregation."),
    ("apixaban", "Apixaban", ["Eliquis"], "Anticoagulant (DOAC)", "Direct factor Xa inhibitor used to prevent stroke and clots."),
    ("rivaroxaban", "Rivaroxaban", ["Xarelto"], "Anticoagulant (DOAC)", "Direct factor Xa inhibitor anticoagulant."),
    ("heparin", "Heparin", ["Hep-Lock"], "Anticoagulant", "Injectable anticoagulant that potentiates antithrombin."),

    ("atorvastatin", "Atorvastatin", ["Lipitor"], "Statin", "HMG-CoA reductase inhibitor used to lower LDL cholesterol."),
    ("simvastatin", "Simvastatin", ["Zocor"], "Statin", "HMG-CoA reductase inhibitor metabolized via CYP3A4."),
    ("rosuvastatin", "Rosuvastatin", ["Crestor"], "Statin", "High-potency statin for cholesterol management."),
    ("pravastatin", "Pravastatin", ["Pravachol"], "Statin", "Statin with minimal CYP450 metabolism."),

    ("ibuprofen", "Ibuprofen", ["Advil", "Motrin"], "NSAID", "Non-selective COX inhibitor used for pain and inflammation."),
    ("naproxen", "Naproxen", ["Aleve"], "NSAID", "Long-acting non-selective COX inhibitor."),
    ("diclofenac", "Diclofenac", ["Voltaren"], "NSAID", "COX inhibitor available topically and orally."),
    ("celecoxib", "Celecoxib", ["Celebrex"], "NSAID (COX-2)", "Selective COX-2 inhibitor with lower GI risk."),
    ("acetaminophen", "Acetaminophen", ["Tylenol", "Paracetamol"], "Analgesic/Antipyretic", "Centrally acting pain reliever, not an NSAID."),

    ("lisinopril", "Lisinopril", ["Zestril", "Prinivil"], "ACE Inhibitor", "Blocks ACE to reduce blood pressure."),
    ("enalapril", "Enalapril", ["Vasotec"], "ACE Inhibitor", "ACE inhibitor used for hypertension and heart failure."),
    ("losartan", "Losartan", ["Cozaar"], "ARB", "Angiotensin II receptor blocker for hypertension."),
    ("valsartan", "Valsartan", ["Diovan"], "ARB", "ARB used for hypertension and heart failure."),

    ("metoprolol", "Metoprolol", ["Lopressor", "Toprol-XL"], "Beta-blocker", "Cardioselective beta-1 blocker."),
    ("atenolol", "Atenolol", ["Tenormin"], "Beta-blocker", "Cardioselective beta-blocker."),
    ("propranolol", "Propranolol", ["Inderal"], "Beta-blocker", "Non-selective beta-blocker."),
    ("carvedilol", "Carvedilol", ["Coreg"], "Beta-blocker", "Combined alpha/beta-blocker for heart failure."),

    ("diltiazem", "Diltiazem", ["Cardizem"], "Calcium Channel Blocker", "Non-dihydropyridine CCB that slows AV conduction."),
    ("verapamil", "Verapamil", ["Calan"], "Calcium Channel Blocker", "Non-dihydropyridine CCB used for arrhythmia and hypertension."),

    ("furosemide", "Furosemide", ["Lasix"], "Loop Diuretic", "Potent diuretic acting on the loop of Henle."),
    ("hydrochlorothiazide", "Hydrochlorothiazide", ["Microzide", "HCTZ"], "Thiazide Diuretic", "Diuretic used for hypertension."),
    ("spironolactone", "Spironolactone", ["Aldactone"], "Potassium-Sparing Diuretic", "Aldosterone antagonist that conserves potassium."),

    ("fluoxetine", "Fluoxetine", ["Prozac"], "SSRI", "Selective serotonin reuptake inhibitor antidepressant."),
    ("sertraline", "Sertraline", ["Zoloft"], "SSRI", "SSRI used for depression and anxiety disorders."),
    ("citalopram", "Citalopram", ["Celexa"], "SSRI", "SSRI with dose-dependent QT prolongation risk."),
    ("escitalopram", "Escitalopram", ["Lexapro"], "SSRI", "Active enantiomer of citalopram."),
    ("amitriptyline", "Amitriptyline", ["Elavil"], "Tricyclic Antidepressant", "TCA used for depression and neuropathic pain."),
    ("phenelzine", "Phenelzine", ["Nardil"], "MAOI", "Monoamine oxidase inhibitor antidepressant."),
    ("tranylcypromine", "Tranylcypromine", ["Parnate"], "MAOI", "MAOI antidepressant with significant interaction risk."),

    ("diazepam", "Diazepam", ["Valium"], "Benzodiazepine", "Long-acting benzodiazepine for anxiety and seizures."),
    ("alprazolam", "Alprazolam", ["Xanax"], "Benzodiazepine", "Short-acting benzodiazepine for anxiety/panic disorder."),
    ("lorazepam", "Lorazepam", ["Ativan"], "Benzodiazepine", "Intermediate-acting benzodiazepine."),
    ("clonazepam", "Clonazepam", ["Klonopin"], "Benzodiazepine", "Long-acting benzodiazepine for seizures and panic disorder."),

    ("tramadol", "Tramadol", ["Ultram"], "Opioid", "Weak opioid agonist with serotonergic/noradrenergic activity."),
    ("morphine", "Morphine", ["MS Contin"], "Opioid", "Strong opioid analgesic, reference standard."),
    ("oxycodone", "Oxycodone", ["OxyContin", "Roxicodone"], "Opioid", "Semi-synthetic opioid analgesic."),
    ("codeine", "Codeine", ["Codeine Sulfate"], "Opioid", "Mild opioid, prodrug metabolized to morphine."),
    ("fentanyl", "Fentanyl", ["Duragesic"], "Opioid", "Potent synthetic opioid analgesic."),

    ("amoxicillin", "Amoxicillin", ["Amoxil"], "Penicillin Antibiotic", "Beta-lactam antibiotic for bacterial infections."),
    ("ciprofloxacin", "Ciprofloxacin", ["Cipro"], "Fluoroquinolone Antibiotic", "Broad-spectrum antibiotic, inhibits CYP1A2."),
    ("azithromycin", "Azithromycin", ["Zithromax", "Z-Pack"], "Macrolide Antibiotic", "Macrolide antibiotic with mild CYP interaction profile."),
    ("clarithromycin", "Clarithromycin", ["Biaxin"], "Macrolide Antibiotic", "Strong CYP3A4 inhibitor macrolide antibiotic."),
    ("metronidazole", "Metronidazole", ["Flagyl"], "Antibiotic", "Anti-anaerobic/antiprotozoal agent, CYP2C9 inhibitor."),
    ("doxycycline", "Doxycycline", ["Vibramycin"], "Tetracycline Antibiotic", "Broad-spectrum tetracycline antibiotic."),

    ("fluconazole", "Fluconazole", ["Diflucan"], "Antifungal", "Azole antifungal, potent CYP2C9/CYP3A4 inhibitor."),
    ("itraconazole", "Itraconazole", ["Sporanox"], "Antifungal", "Azole antifungal, strong CYP3A4 inhibitor."),

    ("metformin", "Metformin", ["Glucophage"], "Biguanide (Antidiabetic)", "First-line oral agent for type 2 diabetes."),
    ("glipizide", "Glipizide", ["Glucotrol"], "Sulfonylurea (Antidiabetic)", "Stimulates pancreatic insulin release."),
    ("insulin", "Insulin", ["Humulin", "Novolin"], "Insulin", "Hormone used to manage blood glucose."),
    ("sitagliptin", "Sitagliptin", ["Januvia"], "DPP-4 Inhibitor", "Incretin-based antidiabetic agent."),

    ("omeprazole", "Omeprazole", ["Prilosec"], "Proton Pump Inhibitor", "PPI that reduces gastric acid; inhibits CYP2C19."),
    ("pantoprazole", "Pantoprazole", ["Protonix"], "Proton Pump Inhibitor", "PPI with comparatively lower CYP2C19 inhibition."),
    ("famotidine", "Famotidine", ["Pepcid"], "H2 Blocker", "Histamine H2-receptor antagonist for acid suppression."),

    ("phenytoin", "Phenytoin", ["Dilantin"], "Antiepileptic", "Sodium-channel blocking anticonvulsant, strong CYP inducer."),
    ("carbamazepine", "Carbamazepine", ["Tegretol"], "Antiepileptic", "Anticonvulsant and mood stabilizer, strong CYP3A4 inducer."),
    ("valproate", "Valproate", ["Depakote"], "Antiepileptic", "Broad-spectrum anticonvulsant and mood stabilizer."),
    ("levetiracetam", "Levetiracetam", ["Keppra"], "Antiepileptic", "Anticonvulsant with minimal hepatic metabolism."),

    ("risperidone", "Risperidone", ["Risperdal"], "Antipsychotic", "Atypical antipsychotic for schizophrenia/bipolar disorder."),
    ("olanzapine", "Olanzapine", ["Zyprexa"], "Antipsychotic", "Atypical antipsychotic, metabolic side effect profile."),
    ("quetiapine", "Quetiapine", ["Seroquel"], "Antipsychotic", "Atypical antipsychotic metabolized via CYP3A4."),
    ("haloperidol", "Haloperidol", ["Haldol"], "Antipsychotic", "Typical antipsychotic with QT prolongation risk."),

    ("levothyroxine", "Levothyroxine", ["Synthroid"], "Thyroid Hormone", "Synthetic T4 used for hypothyroidism."),
    ("digoxin", "Digoxin", ["Lanoxin"], "Cardiac Glycoside", "Increases cardiac contractility; narrow therapeutic index."),
    ("lithium", "Lithium", ["Lithobid"], "Mood Stabilizer", "Mood stabilizer with narrow therapeutic index, renally cleared."),
    ("nitroglycerin", "Nitroglycerin", ["Nitrostat"], "Nitrate", "Vasodilator used for angina; causes profound hypotension with PDE5 inhibitors."),
    ("sildenafil", "Sildenafil", ["Viagra", "Revatio"], "PDE5 Inhibitor", "Phosphodiesterase-5 inhibitor for erectile dysfunction/pulmonary hypertension."),

    ("loratadine", "Loratadine", ["Claritin"], "Antihistamine", "Second-generation non-sedating antihistamine."),
    ("cetirizine", "Cetirizine", ["Zyrtec"], "Antihistamine", "Second-generation antihistamine, mildly sedating."),
    ("diphenhydramine", "Diphenhydramine", ["Benadryl"], "Antihistamine", "First-generation sedating antihistamine."),

    ("prednisone", "Prednisone", ["Deltasone"], "Corticosteroid", "Oral corticosteroid used for inflammation and immune suppression."),
    ("dexamethasone", "Dexamethasone", ["Decadron"], "Corticosteroid", "Potent long-acting corticosteroid."),

    ("albuterol", "Albuterol", ["Ventolin", "ProAir"], "Bronchodilator", "Short-acting beta-2 agonist for bronchospasm."),
    ("theophylline", "Theophylline", ["Theo-24"], "Bronchodilator", "Methylxanthine bronchodilator, narrow therapeutic index."),

    ("cyclobenzaprine", "Cyclobenzaprine", ["Flexeril"], "Muscle Relaxant", "Centrally acting skeletal muscle relaxant."),
]

# severity: "major" | "moderate" | "minor"
INTERACTIONS = [
    ("warfarin", "aspirin", "major", "Pharmacodynamic synergy",
     "Both drugs impair hemostasis through different pathways (clotting cascade inhibition + platelet inhibition), substantially raising bleeding risk.",
     "Avoid combination unless clearly indicated; if combined, monitor INR and watch closely for bleeding signs."),
    ("warfarin", "ibuprofen", "major", "Pharmacodynamic + protein-binding displacement",
     "NSAIDs impair platelet function and irritate the GI mucosa while also displacing warfarin from plasma proteins, increasing free drug levels.",
     "Avoid chronic NSAID use with warfarin; prefer acetaminophen for pain when possible."),
    ("warfarin", "fluconazole", "major", "CYP2C9 inhibition",
     "Fluconazole strongly inhibits CYP2C9, the primary enzyme that clears warfarin, raising warfarin plasma levels and bleeding risk.",
     "Reduce warfarin dose and monitor INR closely if co-administration is necessary."),
    ("warfarin", "metronidazole", "major", "CYP2C9 inhibition",
     "Metronidazole inhibits CYP2C9 metabolism of warfarin, significantly increasing anticoagulant effect.",
     "Monitor INR closely; consider temporary warfarin dose reduction."),
    ("warfarin", "carbamazepine", "moderate", "CYP induction",
     "Carbamazepine induces hepatic enzymes that metabolize warfarin, which can reduce anticoagulant effect.",
     "Monitor INR when starting or stopping carbamazepine and adjust warfarin dose accordingly."),
    ("warfarin", "phenytoin", "moderate", "Variable CYP interaction",
     "Phenytoin and warfarin mutually affect each other's metabolism and protein binding, producing unpredictable INR changes.",
     "Monitor INR and phenytoin levels closely with any dose change."),
    ("warfarin", "ciprofloxacin", "moderate", "CYP1A2/CYP2C9 inhibition",
     "Fluoroquinolones can inhibit warfarin metabolism and alter gut flora that synthesizes vitamin K, increasing INR.",
     "Monitor INR during and after the antibiotic course."),
    ("warfarin", "amoxicillin", "moderate", "Gut flora alteration",
     "Antibiotics can reduce vitamin K-producing gut bacteria, modestly increasing warfarin's effect.",
     "Monitor INR, especially with extended antibiotic courses."),
    ("warfarin", "azithromycin", "moderate", "Mild CYP interaction",
     "Macrolide antibiotics can modestly potentiate warfarin's anticoagulant effect.",
     "Monitor INR if therapy extends beyond a few days."),
    ("warfarin", "doxycycline", "moderate", "Gut flora / hepatic metabolism",
     "Doxycycline may enhance the anticoagulant effect of warfarin through altered gut flora and protein binding.",
     "Monitor INR during co-administration."),
    ("apixaban", "aspirin", "major", "Additive bleeding risk",
     "Combining an anticoagulant with an antiplatelet agent compounds bleeding risk through independent hemostatic pathways.",
     "Reserve combination for specific indications (e.g. post-stent) with close bleeding monitoring."),
    ("rivaroxaban", "ibuprofen", "major", "Additive bleeding risk + GI irritation",
     "NSAIDs impair platelet function and damage GI mucosa, compounding the bleeding risk from factor Xa inhibition.",
     "Avoid chronic NSAID use; consider acetaminophen for pain control instead."),
    ("apixaban", "fluconazole", "moderate", "CYP3A4 inhibition",
     "Fluconazole inhibits CYP3A4, increasing apixaban plasma concentration and bleeding risk.",
     "Use with caution; monitor for bleeding signs."),
    ("clopidogrel", "omeprazole", "major", "CYP2C19 inhibition",
     "Omeprazole inhibits CYP2C19, the enzyme that activates clopidogrel's prodrug, reducing its antiplatelet effectiveness.",
     "Consider pantoprazole or an H2 blocker as an alternative for acid suppression."),
    ("clopidogrel", "aspirin", "moderate", "Additive antiplatelet effect",
     "Dual antiplatelet therapy is sometimes intentional (e.g. post-stent) but increases bleeding risk versus either drug alone.",
     "Use only when clinically indicated; monitor for bruising or bleeding."),

    ("simvastatin", "clarithromycin", "major", "CYP3A4 inhibition",
     "Clarithromycin strongly inhibits CYP3A4, the enzyme that clears simvastatin, raising statin levels and the risk of myopathy/rhabdomyolysis.",
     "Avoid combination; suspend statin during antibiotic course or switch to a non-interacting statin."),
    ("atorvastatin", "clarithromycin", "major", "CYP3A4 inhibition",
     "Clarithromycin inhibits CYP3A4 metabolism of atorvastatin, increasing systemic exposure and myopathy risk.",
     "Consider temporary statin interruption or use pravastatin/rosuvastatin instead."),
    ("simvastatin", "itraconazole", "major", "CYP3A4 inhibition",
     "Itraconazole is a potent CYP3A4 inhibitor that can markedly raise simvastatin levels.",
     "Avoid combination; switch to a statin not dependent on CYP3A4 metabolism."),
    ("atorvastatin", "fluconazole", "moderate", "CYP3A4 inhibition",
     "Fluconazole moderately inhibits CYP3A4, raising atorvastatin levels and myopathy risk.",
     "Monitor for muscle pain/weakness; consider dose reduction."),
    ("rosuvastatin", "quetiapine", "minor", "Limited metabolic overlap",
     "These drugs have largely independent metabolic pathways; clinically significant interaction is unlikely but additive CNS effects are possible.",
     "No specific action typically required; monitor as clinically indicated."),

    ("lisinopril", "ibuprofen", "moderate", "Renal prostaglandin inhibition",
     "NSAIDs reduce renal prostaglandin synthesis, blunting the blood-pressure-lowering effect of ACE inhibitors and stressing kidney function.",
     "Use the lowest effective NSAID dose for the shortest time; monitor blood pressure and renal function."),
    ("losartan", "ibuprofen", "moderate", "Renal prostaglandin inhibition",
     "NSAIDs can reduce the antihypertensive efficacy of ARBs and impair renal perfusion, especially in dehydrated or elderly patients.",
     "Monitor blood pressure and kidney function; prefer acetaminophen when possible."),
    ("lisinopril", "spironolactone", "major", "Additive hyperkalemia",
     "Both drugs reduce potassium excretion, creating a significant risk of dangerous hyperkalemia, especially with renal impairment.",
     "Monitor serum potassium closely; avoid in patients with reduced renal function."),
    ("losartan", "spironolactone", "major", "Additive hyperkalemia",
     "ARBs and potassium-sparing diuretics both raise serum potassium, increasing risk of cardiac arrhythmia.",
     "Monitor potassium levels regularly during co-therapy."),
    ("furosemide", "ibuprofen", "moderate", "Reduced diuretic effect",
     "NSAIDs blunt the natriuretic and antihypertensive effects of loop diuretics via prostaglandin inhibition.",
     "Monitor blood pressure, fluid status, and renal function."),

    ("metoprolol", "diltiazem", "major", "Additive cardiac conduction depression",
     "Combining a beta-blocker with a non-dihydropyridine calcium channel blocker can cause severe bradycardia and AV block.",
     "Use cautiously with ECG monitoring; avoid in patients with existing conduction disease."),
    ("atenolol", "verapamil", "major", "Additive cardiac conduction depression",
     "Both drugs slow AV nodal conduction; together they risk profound bradycardia, hypotension, or heart block.",
     "Avoid combination where possible; if necessary, monitor heart rate and ECG closely."),
    ("propranolol", "albuterol", "major", "Opposing pharmacologic action",
     "Non-selective beta-blockade can antagonize the bronchodilating effect of beta-2 agonists, risking bronchospasm.",
     "Use a cardioselective beta-blocker if one is required, and monitor respiratory status."),
    ("metoprolol", "albuterol", "moderate", "Partial antagonism",
     "Beta-1 selective blockade reduces some albuterol bronchodilation effect, particularly at higher beta-blocker doses.",
     "Monitor respiratory symptoms; cardioselective blockers are generally preferred over non-selective agents."),
    ("propranolol", "insulin", "moderate", "Masked hypoglycemia symptoms",
     "Beta-blockers can blunt the adrenergic warning signs of hypoglycemia (tremor, tachycardia), delaying recognition.",
     "Educate patient on non-adrenergic hypoglycemia symptoms (sweating); monitor glucose closely."),

    ("digoxin", "furosemide", "major", "Hypokalemia-induced toxicity",
     "Loop diuretics can cause hypokalemia, which sensitizes the heart to digoxin's toxic effects, risking arrhythmia.",
     "Monitor serum potassium and digoxin levels; supplement potassium as needed."),
    ("digoxin", "clarithromycin", "major", "P-glycoprotein inhibition",
     "Clarithromycin inhibits P-glycoprotein transport, raising digoxin plasma concentration toward toxic levels.",
     "Monitor digoxin levels and watch for signs of toxicity (nausea, visual changes, arrhythmia)."),
    ("digoxin", "spironolactone", "moderate", "Renal clearance / assay interference",
     "Spironolactone can reduce digoxin renal clearance and interfere with some digoxin assays, complicating monitoring.",
     "Monitor digoxin levels with awareness of possible assay interference."),
    ("digoxin", "verapamil", "moderate", "P-glycoprotein inhibition + additive conduction effects",
     "Verapamil raises digoxin levels via P-glycoprotein inhibition and adds independent AV-nodal slowing.",
     "Monitor digoxin levels and heart rate; consider dose reduction."),

    ("phenelzine", "fluoxetine", "major", "Serotonin syndrome risk",
     "Combining an MAOI with an SSRI can cause life-threatening serotonin syndrome due to excessive serotonergic activity.",
     "Contraindicated; allow an adequate washout period (commonly several weeks) between agents."),
    ("phenelzine", "tramadol", "major", "Serotonin syndrome risk",
     "Tramadol's serotonergic activity combined with MAOI-induced monoamine accumulation creates a high risk of serotonin syndrome.",
     "Contraindicated; avoid opioids with serotonergic activity in patients on MAOIs."),
    ("tranylcypromine", "sertraline", "major", "Serotonin syndrome risk",
     "MAOIs combined with SSRIs can precipitate serotonin syndrome, a potentially fatal condition.",
     "Contraindicated; ensure full MAOI washout before starting an SSRI."),
    ("sertraline", "tramadol", "major", "Serotonin syndrome risk",
     "Both drugs increase synaptic serotonin; together they meaningfully raise the risk of serotonin syndrome.",
     "Use cautiously if combination is unavoidable; educate patient on serotonin syndrome symptoms."),
    ("amitriptyline", "tramadol", "major", "Serotonin syndrome + seizure threshold reduction",
     "TCAs and tramadol both affect serotonergic tone and lower seizure threshold, compounding risk.",
     "Avoid combination where possible; monitor closely if necessary."),
    ("cyclobenzaprine", "tramadol", "major", "Serotonin syndrome risk",
     "Cyclobenzaprine is structurally related to TCAs and adds serotonergic burden when combined with tramadol.",
     "Avoid combination; consider non-serotonergic muscle relaxant alternatives."),
    ("citalopram", "fluconazole", "moderate", "QT interval prolongation",
     "Fluconazole can increase citalopram levels and both drugs independently prolong the QT interval, raising arrhythmia risk.",
     "Consider ECG monitoring, especially with other QT-prolonging risk factors."),
    ("haloperidol", "citalopram", "moderate", "Additive QT prolongation",
     "Both drugs prolong the QT interval; combined use increases risk of torsades de pointes.",
     "Use the lowest effective doses and consider baseline/follow-up ECG."),
    ("quetiapine", "fluconazole", "moderate", "CYP3A4 inhibition",
     "Fluconazole inhibits CYP3A4 metabolism of quetiapine, increasing plasma levels and sedation/QT risk.",
     "Consider quetiapine dose reduction during concurrent azole therapy."),

    ("diazepam", "alprazolam", "moderate", "Additive CNS/respiratory depression",
     "Using two benzodiazepines together compounds sedation without added therapeutic benefit.",
     "Avoid duplicate benzodiazepine therapy; use a single agent at the lowest effective dose."),
    ("diazepam", "oxycodone", "major", "Additive respiratory depression",
     "Combining a benzodiazepine with an opioid significantly increases the risk of profound sedation and respiratory depression.",
     "Avoid combination when possible; if necessary, use the lowest doses with close monitoring."),
    ("alprazolam", "morphine", "major", "Additive respiratory depression",
     "Benzodiazepine and opioid co-use is a leading cause of overdose-related respiratory failure.",
     "Avoid combination; consider non-benzodiazepine anxiolytics if opioid therapy is required."),
    ("codeine", "diazepam", "major", "Additive CNS/respiratory depression",
     "Combined opioid and benzodiazepine sedation can lead to dangerous respiratory depression, particularly in older adults.",
     "Use the lowest effective doses for the shortest duration; monitor closely."),
    ("diphenhydramine", "alprazolam", "moderate", "Additive sedation",
     "Both drugs depress the CNS; concurrent use increases drowsiness, dizziness, and fall risk.",
     "Counsel patient on increased sedation; avoid driving/operating machinery."),
    ("lorazepam", "oxycodone", "major", "Additive respiratory depression",
     "Concurrent benzodiazepine and opioid use carries an FDA boxed-warning level risk of respiratory depression and death.",
     "Reserve combination for cases with no alternative; monitor respiratory status closely."),

    ("theophylline", "ciprofloxacin", "major", "CYP1A2 inhibition",
     "Ciprofloxacin inhibits CYP1A2, the main enzyme clearing theophylline, raising levels toward toxicity (seizures, arrhythmia).",
     "Avoid combination if possible; if needed, reduce theophylline dose and monitor levels."),
]

INTERACTIONS += [
    ("prednisone", "ibuprofen", "major", "Additive GI mucosal damage",
     "Corticosteroids and NSAIDs both irritate the gastric lining; combined use substantially raises the risk of GI ulcers and bleeding.",
     "Avoid chronic combination; use a proton pump inhibitor for GI protection if co-therapy is necessary."),
    ("prednisone", "aspirin", "major", "Additive GI mucosal damage",
     "Corticosteroids potentiate the ulcerogenic effect of aspirin, increasing bleeding risk.",
     "Consider gastroprotective therapy (PPI) if combination cannot be avoided."),
    ("glipizide", "fluconazole", "moderate", "CYP2C9 inhibition",
     "Fluconazole inhibits the metabolism of sulfonylureas, increasing the risk of hypoglycemia.",
     "Monitor blood glucose closely during concurrent azole therapy."),
    ("metformin", "furosemide", "minor", "Mild glycemic effect",
     "Loop diuretics can mildly raise blood glucose, slightly reducing metformin's glycemic control.",
     "Monitor blood glucose periodically; clinically significant effect is uncommon."),
    ("levothyroxine", "omeprazole", "minor", "Reduced absorption",
     "Acid suppression can modestly reduce levothyroxine absorption if doses aren't separated.",
     "Separate dosing by at least 4 hours and monitor thyroid function if levels seem inconsistent."),
    ("clopidogrel", "pantoprazole", "minor", "Lower CYP2C19 inhibition",
     "Pantoprazole has a weaker effect on CYP2C19 than omeprazole, so clopidogrel activation is less affected.",
     "Generally considered a safer PPI choice alongside clopidogrel; monitor as clinically appropriate."),
    ("famotidine", "omeprazole", "minor", "Redundant acid suppression",
     "Combining an H2 blocker with a PPI provides largely duplicate acid suppression without added benefit.",
     "Typically unnecessary to combine; consider using a single acid-suppressing agent."),
    ("acetaminophen", "ibuprofen", "minor", "Independent metabolic pathways",
     "These analgesics work through different mechanisms and are commonly used together safely for short-term pain relief.",
     "Generally considered safe in combination; monitor cumulative dosing with prolonged or high-dose use."),
    ("loratadine", "cetirizine", "minor", "Redundant antihistamine effect",
     "Combining two second-generation antihistamines duplicates effect without added benefit and may mildly increase sedation.",
     "Using a single antihistamine at the appropriate dose is generally preferred."),
    ("cetirizine", "diphenhydramine", "moderate", "Additive sedation",
     "Pairing a second-generation antihistamine with a first-generation one increases drowsiness and anticholinergic burden.",
     "Avoid routine combination; caution with driving or operating machinery."),
    ("sildenafil", "nitroglycerin", "major", "Profound hypotension",
     "PDE5 inhibitors dramatically potentiate the vasodilatory, nitric-oxide-mediated effect of nitrates, risking severe, life-threatening hypotension.",
     "Contraindicated together; do not use PDE5 inhibitors within 24-48 hours of nitrate administration."),
    ("lithium", "hydrochlorothiazide", "major", "Reduced renal lithium clearance",
     "Thiazide diuretics reduce renal lithium clearance, often raising lithium levels into the toxic range.",
     "Avoid combination if possible; if necessary, monitor lithium levels closely and adjust dose."),
    ("lithium", "lisinopril", "moderate", "Reduced renal lithium clearance",
     "ACE inhibitors can reduce renal lithium excretion, raising serum lithium levels.",
     "Monitor lithium levels when starting, stopping, or changing ACE inhibitor dose."),
    ("carbamazepine", "quetiapine", "moderate", "CYP3A4 induction",
     "Carbamazepine strongly induces CYP3A4, substantially lowering quetiapine plasma levels and reducing efficacy.",
     "Higher quetiapine doses may be needed; monitor clinical response."),
    ("phenytoin", "carbamazepine", "moderate", "Mutual CYP induction/competition",
     "These anticonvulsants can alter each other's metabolism, producing unpredictable serum levels.",
     "Monitor drug levels closely when used together."),
    ("valproate", "lorazepam", "moderate", "Additive CNS depression + metabolic inhibition",
     "Valproate can inhibit benzodiazepine clearance while both drugs add sedative burden.",
     "Use the lowest effective doses; monitor sedation level."),
    ("olanzapine", "diazepam", "moderate", "Additive sedation/respiratory depression",
     "Combining an antipsychotic with sedating properties and a benzodiazepine increases CNS and respiratory depression risk.",
     "Use cautiously, particularly in elderly patients; monitor respiratory status."),
    ("risperidone", "fluoxetine", "moderate", "CYP2D6 inhibition",
     "Fluoxetine inhibits CYP2D6 metabolism of risperidone, raising plasma levels and side-effect risk (extrapyramidal symptoms).",
     "Consider risperidone dose reduction; monitor for increased side effects."),
    ("doxycycline", "warfarin", "moderate", "Hepatic metabolism inhibition",
     "Doxycycline may potentiate warfarin's anticoagulant effect through hepatic enzyme interactions.",
     "Monitor INR during concurrent therapy."),
]

# de-duplicate exact (drug pair, regardless of order) — keep first occurrence
seen = set()
clean = []
for row in INTERACTIONS:
    a, b = row[0], row[1]
    key = tuple(sorted([a, b]))
    if key in seen:
        continue
    seen.add(key)
    clean.append(row)
INTERACTIONS = clean

# ---- build JSON structures ----
drugs_json = []
for did, name, brands, dclass, desc in DRUGS:
    drugs_json.append({
        "id": did,
        "name": name,
        "brand_names": brands,
        "drug_class": dclass,
        "description": desc,
    })

valid_ids = {d["id"] for d in drugs_json}

interactions_json = []
skipped = []
for a, b, severity, mechanism, explanation, recommendation in INTERACTIONS:
    if a not in valid_ids or b not in valid_ids:
        skipped.append((a, b))
        continue
    interactions_json.append({
        "drug_a": a,
        "drug_b": b,
        "severity": severity,
        "mechanism": mechanism,
        "explanation": explanation,
        "recommendation": recommendation,
    })

if skipped:
    print("Skipped (unknown id):", skipped)

os.makedirs("data", exist_ok=True)
with open("data/drugs.json", "w") as f:
    json.dump(drugs_json, f, indent=2)
with open("data/interactions.json", "w") as f:
    json.dump(interactions_json, f, indent=2)

print(f"Wrote {len(drugs_json)} drugs and {len(interactions_json)} interactions.")
