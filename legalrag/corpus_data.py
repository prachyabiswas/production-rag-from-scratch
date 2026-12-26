"""The fictional law of Northmark. Nothing here is real law.

Every clause has a stable concept id (for example "PORT.start"). The clause
NUMBER changes between editions; the concept id does not. The concept id is the
ground truth that lets us grade retrieval.
"""
from dataclasses import dataclass, field


@dataclass
class Concept:
    cid: str
    title: str
    text: str
    q: list            # two natural questions that avoid the clause title
    topic: str         # noun phrase used inside case decisions
    fact: str          # fact sentence used inside case decisions
    grant: str         # holding when the applicant wins
    deny: str          # holding when the applicant loses
    amend: dict = field(default_factory=dict)   # {edition: replacement text}


SECTIONS = {
    1: "Work Permission for Dependent Spouses",
    2: "Change to Student Status",
    3: "Stay Extensions Beyond the Six-Year Limit",
    4: "Skilled Worker Petitions and Employer Duties",
    5: "Job Change and Portability",
    6: "Residence Queue and Priority Dates",
    7: "Fees, Forms and Filing Rules",
    8: "Status Violations and Reinstatement",
    9: "Travel and Re-entry",
    10: "Evidence, Appeals and Reopening",
}

_ALL = [
    # ------------------------------------------------------------------ 1
    Concept("D4.elig", "Overview and eligibility",
        "A D-4 dependent spouse of a W-1 skilled worker may apply for a Work Permission "
        "Card. The W-1 principal must either hold an approved Form N-88 residence petition "
        "or have been granted a stay beyond the six-year limit under section 12(a) or "
        "section 12(b) of the Long Queue Relief Act (LQRA). Dependent children in D-4 "
        "status do not qualify.",
        ["Can the husband or wife of a W-1 holder get permission to take a job?",
         "My partner is on a skilled worker visa and I am the dependant. Am I allowed to work?"],
        "whether a D-4 spouse qualified for a Work Permission Card",
        "The couple had married after the principal filed for residence.",
        "The principal's petition was approved, and the date of the marriage did not matter.",
        "The principal had no approved petition and no LQRA stay, so the spouse did not qualify."),
    Concept("D4.apply", "How to apply",
        "An eligible spouse must file Form N-210 with proof of D-4 status, proof of the "
        "marriage to the W-1 principal, and evidence of the approved Form N-88 or of the "
        "LQRA stay. The fee is set by clause {FEE.table}. The Service recommends filing "
        "the form together with any D-4 extension request, so that there is no gap in work "
        "permission.",
        ["What paperwork does a dependent spouse send in to get the work card?",
         "Which form and supporting documents are needed for a spouse's work card?"],
        "the documents a D-4 spouse must file for a Work Permission Card",
        "The spouse filed the form without a copy of the marriage certificate.",
        "The missing certificate was supplied on request and the filing was accepted.",
        "Proof of the marriage was never supplied and the filing was properly refused."),
    Concept("D4.scope", "Scope of work permission",
        "A Work Permission Card issued to a D-4 spouse is open. The holder may work for any "
        "employer in any occupation and may be self-employed. The card is valid for the "
        "period printed on it, which normally matches the end date of the D-4 stay and never "
        "exceeds three years.",
        ["Once the spouse has the card, is she tied to one company?",
         "Can a dependent spouse with a work card start her own business?"],
        "what kinds of work a D-4 card holder may do",
        "The card holder ran a small catering business from home.",
        "Self-employment is covered by an open card, so no violation occurred.",
        "The work was done outside the dates printed on the card and was not covered."),
    Concept("D4.maintain", "Maintaining valid status",
        "The spouse may work only while both the D-4 status and the card are valid. If the "
        "W-1 principal loses status, the D-4 status and the work permission end on the same "
        "day. Working after the card has expired is unauthorised employment and may bar a "
        "later application.",
        ["If the main visa holder is laid off and loses status, what happens to the spouse's job?",
         "Does the wife's work card survive if the husband's skilled worker status ends?"],
        "the effect of the principal's loss of status on a D-4 card holder",
        "The principal's status ended while the spouse held a job.",
        "The spouse stopped work the same day and resumed only after the principal had regained status.",
        "The spouse's work permission ended on the same day as the principal's status."),
    Concept("D4.renew", "Renewal and gaps",
        "A spouse who files a renewal on Form N-210 before the card expires receives an "
        "automatic extension of up to 540 days while the renewal is pending. The filing "
        "receipt together with the old card is proof of work permission.",
        ["My spouse work card runs out next month and the new one has not arrived. Can I keep working?",
         "How early should the dependent spouse's card be renewed, and is there cover while waiting?"],
        "work done by a D-4 spouse while a renewal was pending",
        "The card had expired before the renewal was decided.",
        "The renewal was filed in time and the work was covered.",
        "The renewal had been filed only after the card expired, so the work was not covered.",
        amend={2026: "A renewal on Form N-210 must be filed before the card expires and may be "
        "filed up to 180 days early. For renewals filed on or after 1 January 2026 there is no "
        "automatic extension. A spouse whose card expires while the renewal is pending must stop "
        "working until the new card is issued."}),
    # ------------------------------------------------------------------ 2
    Concept("STU.overview", "Overview of the change of status process",
        "A person lawfully present in Northmark in another temporary class may ask to change "
        "to S-1 (academic student) or S-2 (vocational student) without leaving the country. "
        "The request is made on Form N-339. The person must be in valid status on the filing "
        "date and must not have broken any condition of the current class.",
        ["I am here as a visitor. Can I become a student without flying home first?",
         "How does someone already in the country switch over to an academic visa?"],
        "a request to change to student status from inside Northmark",
        "The applicant had entered as a visitor and asked to become a student eight weeks later.",
        "The applicant was in valid status on the filing date and the change was allowed.",
        "The visitor stay had already ended on the filing date, so the change was refused."),
    Concept("STU.elig", "Eligibility requirements",
        "The applicant must have been accepted by an approved school, must hold an enrolment "
        "certificate issued by that school, must show enough money for the first year of "
        "study, and must intend to leave Northmark when the studies end.",
        ["How much money and which school papers must a future student show?",
         "What does an applicant need to prove before the switch to an academic visa is granted?"],
        "the financial and enrolment proof required of a student applicant",
        "The bank statements covered only four months of tuition.",
        "A sponsor's sworn support letter closed the gap in funds.",
        "The funds shown did not cover the first year of study."),
    Concept("STU.start", "When studies may begin",
        "A person changing to S-2 may not begin a course of study until the request is "
        "approved. A person changing to S-1 from visitor status also may not begin until "
        "approval. Starting classes early breaks status and ends the request.",
        ["Can classes start before the decision on the switch arrives?",
         "The semester begins next week but my change request is still pending. May I attend?"],
        "attending classes before a change to student status was approved",
        "The applicant attended two weeks of sessions at the school while the request was pending.",
        "The sessions were an orientation and did not count as a course of study.",
        "The sessions were regular lectures, and attending them before approval broke the conditions of stay."),
    Concept("STU.work", "Work during studies",
        "An S-1 student may work on campus for up to 20 hours a week while classes are in "
        "session and full time during official breaks. An S-2 student may not work on campus. "
        "Work off campus needs written approval from both the school and the Service.",
        ["How many hours can an academic student work in the university library during term?",
         "Is a vocational student allowed to take a job at the school canteen?"],
        "the hours an S-1 student may work on campus",
        "Pay records showed 31 hours of library work in one week.",
        "That week fell inside an official break, so full-time work was permitted.",
        "Classes were in session that week and the student went over the limit."),
    Concept("STU.bridge", "Bridging the gap before the course starts",
        "If the course starts more than 30 days after the current stay ends, the applicant "
        "must file a separate request to extend the current status up to the date 30 days "
        "before the course begins.",
        ["Must I extend my visitor stay to cover the months before the course begins?",
         "Is a separate bridge extension needed before the student programme start date?"],
        "the duty to extend a prior status until shortly before the course start",
        "The course began four months after the visitor stay was due to end.",
        "A bridge extension had been filed in time.",
        "No bridge extension was filed and a gap in status followed."),
    # ------------------------------------------------------------------ 3
    Concept("SIX.limit", "Maximum stay and recaptured time",
        "A W-1 worker may stay for a total of six years. Whole days spent outside Northmark "
        "do not count and may be claimed back with proof of travel. After six years the "
        "worker must leave for one full year before a new six-year period can begin.",
        [], "the six-year limit and days spent abroad",
        "The worker claimed 214 days spent outside the country on business trips.",
        "The travel records supported the claim and the days were added back.",
        "The passport stamps did not prove the claimed days abroad."),
    Concept("SIX.max", "Maximum stay",
        "A W-1 worker may stay for a total of six years. After six years the worker must "
        "leave for one full year before a new six-year period can begin, unless clause "
        "{SIX.12a} or clause {SIX.12b} applies.",
        ["For how long in total can a skilled worker remain in the country?",
         "After hitting the cap, how long must a skilled worker stay away to start again?"],
        "whether a W-1 worker had used up the six-year maximum",
        "The worker had already spent six years in W-1 status with two employers.",
        "A full year abroad had reset the clock.",
        "The six years were used up and no exception applied."),
    Concept("SIX.recapture", "Recapturing days spent abroad",
        "Whole days spent outside Northmark do not count toward the six years. The worker may "
        "claim them back in any later petition by listing each trip and attaching proof such "
        "as passport stamps, boarding passes or entry records.",
        ["Do holidays and business trips overseas count against the skilled worker time cap?",
         "What evidence do I need to add my foreign travel days back to my stay?"],
        "a claim to add back days spent outside Northmark",
        "The worker listed 11 trips but attached boarding passes for only six of them.",
        "Entry records filled the gaps and every claimed day was added back.",
        "Days without proof of travel could not be added back."),
    Concept("SIX.12a", "One-year extensions under LQRA 12(a)",
        "A W-1 worker may extend in one-year steps beyond the sixth year if at least 365 days "
        "have passed since a labour certificate application or a Form N-88 was filed for the "
        "worker. Extensions under LQRA section 12(a) continue until the residence case is "
        "finally decided.",
        ["My labour certificate has been pending for over a year. Can I stay past year six?",
         "How long is each extension when the green light on residence is still being decided?"],
        "a one-year extension based on a long-pending labour certificate",
        "The parties disagreed about how long the labour certificate had been pending.",
        "It had been pending for 371 days, so a one-year step was allowed.",
        "It had been pending for only 298 days, so the extension was refused."),
    Concept("SIX.12b", "Three-year extensions under LQRA 12(b)",
        "A W-1 worker with an approved Form N-88 who cannot file for residence only because no "
        "visa number is available may extend for up to three years at a time under LQRA section "
        "12(b), until a number becomes available.",
        ["My residence petition is approved but the queue is years long. How long an extension can I get?",
         "Can a skilled worker stuck in the visa number backlog get more than one year at a time?"],
        "a three-year extension where no visa number was available",
        "The worker held an approved petition and asked for three more years.",
        "The monthly chart showed a nine-year backlog, so three years were granted.",
        "A visa number was available on the filing date, so this extension did not apply."),
    Concept("SIX.docs", "Evidence for an extension",
        "The employer files Form N-129E no more than six months before the current stay ends. "
        "The filing must include the N-88 approval notice or proof of its filing date, pay "
        "records for the last three months, and a letter confirming the job offer.",
        ["What does the company attach when it asks for more time for a skilled worker?",
         "How early can the employer send in the skilled worker extension papers?"],
        "the evidence an employer must file with an extension request",
        "The employer filed the request without pay records.",
        "The records were provided in the reply and showed steady employment.",
        "The request was filed seven months early and the pay records were never supplied."),
    # ------------------------------------------------------------------ 4
    Concept("EMP.occupation", "Specialised occupation test",
        "The job must normally require at least a bachelor's degree, or its equivalent, in a "
        "field directly related to the duties. A general degree without specialisation is not "
        "enough. The employer must explain how the field of study relates to the daily tasks.",
        ["Does a marketing job that accepts any degree count for a skilled worker visa?",
         "How closely must the university subject match the job duties?"],
        "whether the position was a specialised occupation",
        "The job advertisement accepted a degree in any field.",
        "The advertisement was a clerical error, and the duties required one specific degree.",
        "A position open to any degree is not a specialised occupation."),
    Concept("EMP.wage", "Required wage",
        "The employer must pay the higher of the actual wage paid to similar staff and the "
        "prevailing wage for the occupation in the area. Unpaid benching is not allowed: wages "
        "remain due even when there is no work to assign.",
        ["Can a consulting firm stop paying a skilled worker between two projects?",
         "What is the lowest salary a sponsor may legally pay?"],
        "unpaid time between projects",
        "The worker received no pay for nine weeks between two client projects.",
        "The gap was unpaid leave requested by the worker in writing.",
        "Wages were due for the idle weeks and the employer had not paid them."),
    Concept("EMP.worksite", "Change of worksite",
        "If the worker moves to a worksite outside the commuting area named in the petition, "
        "the employer must file an amended petition before the move. Short placements of up to "
        "30 working days a year do not need an amendment.",
        ["We want to relocate a sponsored engineer to another city. Do we need to tell the Service first?",
         "Is a three-week assignment at a client office in a different region a problem?"],
        "a move to a new worksite without an amended petition",
        "The worker was sent to a client site 400 kilometres away.",
        "The placement lasted 24 working days and needed no amendment.",
        "The placement lasted five months, and no amended petition was filed before the move."),
    Concept("EMP.terminate", "End of employment by the employer",
        "An employer that ends the job before the petition expires must notify the Service "
        "within 10 days, withdraw the petition, and offer the reasonable cost of return travel "
        "to the worker's last foreign residence.",
        ["The company let a sponsored employee go early. What must it do and what must it pay for?",
         "Who pays for the flight home if a skilled worker is dismissed?"],
        "the employer's duties after an early dismissal",
        "The employer ended the job eight months before the petition expired.",
        "Notice was given within 10 days and return travel was offered in writing.",
        "Notice came three months late and no return travel was offered."),
    Concept("EMP.records", "Public access file",
        "The employer must keep a public access file for each W-1 worker, containing the wage "
        "attestation, the wage source and proof of notice to staff. The file must be kept for "
        "one year after the last day the worker is employed under the petition.",
        ["Which wage documents must a sponsor keep, and for how long?",
         "An inspector asked for our file on a sponsored worker who left last year. Must we still have it?"],
        "a missing public access file",
        "The employer could not produce the wage attestation during an inspection.",
        "The file was complete although it was stored at another office.",
        "The file had been destroyed four months after the worker left."),
    # ------------------------------------------------------------------ 5
    Concept("PORT.defs", "Definitions used in this section",
        "In this section, a non-frivolous petition is one with an arguable basis in law and "
        "fact. A new employer is any employer other than the one named in the latest approved "
        "petition. A bridge petition is a later petition filed while an earlier one is pending.",
        ["What makes a transfer filing count as non-frivolous?",
         "What is meant by a bridge petition when someone changes sponsor twice?"],
        "the meaning of a non-frivolous petition",
        "The second employer's filing had no job description attached.",
        "The description was supplied, and the filing had an arguable basis.",
        "The filing had no factual basis and did not count as a petition."),
    Concept("PORT.scope", "Who may use portability",
        "Portability applies to W-1 workers who are present in Northmark after a lawful "
        "admission. It does not apply to D-4 dependants, to visitors, or to workers whose "
        "status had already ended when the new petition was filed.",
        ["Can a dependant or a tourist use the fast job-switch rule?",
         "Does the job transfer rule help someone whose skilled worker status had already run out?"],
        "whether a person was covered by the portability rules at all",
        "The date on which the worker's stay had ended was in dispute.",
        "The stay ran until nine days after the new petition was filed, so the worker was covered.",
        "The stay had ended nine days before the new petition was filed, so portability was not available."),
    Concept("PORT.start", "Starting work for the new employer",
        "A W-1 worker may start work for a new employer as soon as that employer files a "
        "non-frivolous petition. The worker does not have to wait for approval. The worker must "
        "have been lawfully admitted and must not have worked without permission since that "
        "admission.",
        ["How soon after the transfer is filed can a skilled worker join the new company?",
         "Do I need to wait for the transfer approval before my first day at the new firm?"],
        "when a W-1 worker may begin working for a new employer",
        "The worker joined the new company without waiting for approval.",
        "The petition had been received two days before the first working day, so the work was lawful.",
        "The worker had started eleven days before the petition was filed, so that work was without permission."),
    Concept("PORT.denied", "If the new petition is denied",
        "Permission to work for the new employer ends on the date of the denial. The worker may "
        "return to the earlier employer if that petition is still valid and the job is still "
        "open.",
        ["The transfer was refused after I had already joined. What now?",
         "Can I go back to my old company if the new sponsor's filing fails?"],
        "work continued after the new petition was denied",
        "The new petition was denied five weeks after the worker had joined.",
        "The worker returned to the first employer on the day of the denial.",
        "The worker stayed on the new payroll for a month after the denial, without permission."),
    Concept("PORT.residence", "Keeping the residence case when changing jobs",
        "A worker whose residence application has been pending for 180 days or more may change "
        "jobs and keep the case if the new job is in the same or a similar occupation. The new "
        "employer confirms the offer on Form N-485J.",
        ["Will a new job ruin my pending permanent residence application?",
         "My residence application has been waiting eight months. Can I move to a similar role elsewhere?"],
        "a job change while a residence application was pending",
        "The application had been pending for 204 days when the worker changed employer.",
        "The new role was in a similar occupation and the case could continue.",
        "The new role was in a different occupation, so the case could not continue."),
    Concept("PORT.grace", "Grace period after job loss",
        "A worker whose job ends may remain for up to 60 days in a row, or until the end of the "
        "authorised stay if that is sooner, to find a new sponsor, change status or leave. No "
        "work is allowed during this period.",
        ["I was laid off today. How long can I stay and look for another sponsor?",
         "Is there a window to find a new job after a skilled worker is made redundant?"],
        "the period allowed after a W-1 worker lost a job",
        "A new employer filed its petition some weeks after the last working day.",
        "The petition was filed on day 44, inside the period.",
        "The petition was filed on day 71, after the period had run out."),
    # ------------------------------------------------------------------ 6
    Concept("Q.priority", "Priority date",
        "The priority date is the date on which the labour certificate application was filed, "
        "or the date of the Form N-88 if no certificate is needed. It fixes the worker's place "
        "in the residence queue.",
        ["What decides my position in the line for permanent residence?",
         "Which filing date counts for the residence waiting list?"],
        "which date fixed the worker's place in the residence queue",
        "The worker claimed a place in the queue from March, eight months before the petition was filed.",
        "A labour certificate had been filed in March, and that date fixed the place.",
        "No certificate had been filed in March, so the petition date applied."),
    Concept("Q.retain", "Keeping an earlier priority date",
        "Once a Form N-88 has been approved, the worker keeps that priority date for every later "
        "petition, even with a different employer, unless the approval was revoked for fraud or "
        "for a serious error by the Service.",
        ["If I switch sponsor, do I lose my place in the residence line?",
         "Can my old queue date be carried over to a petition from another company?"],
        "use of an earlier priority date in a later petition",
        "The worker asked to use the date from a former employer's petition.",
        "That petition had been approved, so its date carried over.",
        "The approval had been revoked for fraud, so its date was lost."),
    Concept("Q.bulletin", "Monthly queue bulletin",
        "Each month the Service publishes two charts: final action dates, which show when a "
        "residence case can be decided, and filing dates, which show when the application may be "
        "submitted. The Service states which chart applies that month.",
        ["Where do I check whether my place in the residence line has come up?",
         "What is the difference between the two charts published every month?"],
        "which monthly chart governed a residence filing",
        "The application was submitted under the filing chart.",
        "The Service had announced that the filing chart applied that month.",
        "The final action chart applied that month and the date was not yet current."),
    Concept("Q.withdraw", "Withdrawal of an approved petition",
        "If the employer withdraws a Form N-88 180 days or more after its approval, the petition "
        "stays approved for the purposes of the priority date, LQRA extensions and a spouse's "
        "eligibility under clause {D4.elig}. An earlier withdrawal cancels it.",
        ["My former boss pulled the residence petition a year after it was approved. Is it dead?",
         "What happens if the sponsor cancels an approved residence petition after only two months?"],
        "the effect of an employer withdrawing an approved residence petition",
        "The former employer withdrew the petition after a dispute.",
        "The withdrawal came 233 days after approval, so the petition kept its effect.",
        "The withdrawal came 95 days after approval and cancelled the petition."),
    Concept("Q.child", "Children who turn 21",
        "A child's age is reduced by the number of days the Form N-88 was pending. If the result "
        "is under 21 on the date a visa number becomes available, the child still counts as a "
        "child, provided residence is sought within one year.",
        ["My daughter is about to turn 21 while we wait for residence. Will she be dropped?",
         "How is a son's age worked out when the residence petition took a long time to process?"],
        "whether a son or daughter over 21 still counted as a child",
        "The daughter was 21 years and 5 months old when a visa number became available.",
        "The petition had been pending for 260 days, which brought the adjusted age below 21.",
        "The petition had been pending for only 40 days, so the adjusted age stayed above 21."),
    # ------------------------------------------------------------------ 7
    Concept("FEE.table", "Fee schedule",
        "Form N-210 costs 410 marks. Form N-339 costs 370 marks. Form N-129E costs 460 marks. A "
        "form filed with the wrong fee is rejected and does not keep its filing date.",
        ["How much does the spouse work card application cost?",
         "What happens if I pay the wrong amount with my form?"],
        "a form rejected because of the wrong fee",
        "The applicant paid the older of two published amounts.",
        "The form arrived the day before the fee changed, so the amount was right.",
        "The form arrived two days after the fee had changed, so it was rejected and lost its filing date.",
        amend={2024: "Form N-210 costs 520 marks on paper and 470 marks online. Form N-339 costs 470 "
        "marks on paper and 420 marks online. Form N-129E costs 780 marks. A form filed with the "
        "wrong fee is rejected and does not keep its filing date."}),
    Concept("FEE.waiver", "Fee waivers",
        "A person who cannot pay may ask for a waiver on Form N-912 with proof of household "
        "income below 150 percent of the poverty line. Waivers are not available for employer "
        "petitions or for fast-track requests.",
        ["I cannot afford the government charge. Is there a way to have it removed?",
         "Can a company ask to be excused from paying its petition charge?"],
        "a request to be excused from paying a fee",
        "A request to waive the fee was filed together with the form.",
        "Household income was 138 percent of the poverty line, so the fee was waived.",
        "The request came from an employer, for whom no waiver exists."),
    Concept("FEE.sign", "Signatures and rejected filings",
        "Every form needs a valid signature. A scanned or photocopied image of a handwritten "
        "signature is accepted. A typed name is not. An unsigned form is rejected and returned "
        "with the fee.",
        ["Is it fine to type my name at the bottom of the form?",
         "Will the Service take a scanned copy of a page I signed by hand?"],
        "whether a form had been validly signed",
        "The officer doubted the mark in the signature box.",
        "It was a photocopy of a handwritten signature, which is enough.",
        "It was a name typed in a script font, which is not a signature."),
    Concept("FEE.fast", "Fast-track processing",
        "For an extra 2,800 marks the Service decides a W-1 petition or a Form N-88 within 15 "
        "business days. Fast-track is not available for Form N-210.",
        ["Can I pay extra to get a skilled worker petition decided in a few weeks?",
         "Is there a priority service for the spouse work card?"],
        "a fast-track request",
        "The employer paid the extra charge and the deadline passed without a decision.",
        "The deadline had passed, so the extra charge was refunded.",
        "The form was not one that can be fast-tracked."),
    Concept("FEE.address", "Reporting a change of address",
        "Every person who is not a citizen must report a new address on Form N-11 within 10 days "
        "of moving. Failure to report may be excused if it was not wilful.",
        ["I moved flat last month. Do I have to tell the immigration office?",
         "What is the deadline for notifying the Service about a new home?"],
        "a missed notice caused by an unreported move",
        "The applicant moved and the hearing notice went to the old flat.",
        "The failure to report was not wilful and was excused.",
        "The applicant never reported the move and the notice was validly sent."),
    Concept("FEE.translate", "Translations",
        "A document in a foreign language must be filed with a full English translation. The "
        "translator must certify that the translation is complete and that he or she is "
        "competent in both languages.",
        ["My birth certificate is not in English. What do I need to attach?",
         "Can I translate my own diploma, and does the translator have to sign anything?"],
        "a foreign document filed without a certified translation",
        "The marriage record was translated by a cousin who signed no certificate.",
        "A certified translation was supplied before the decision.",
        "Without a translator's certificate the document had no weight."),
    # ------------------------------------------------------------------ 8
    Concept("VIO.unlawful", "Unlawful presence and re-entry bars",
        "A person who stays without permission for more than 180 days but less than one year and "
        "then leaves may not return for three years. After one year or more the bar is ten "
        "years.",
        ["I overstayed by seven months and then left. When can I come back?",
         "How long is someone shut out after living in the country illegally for two years?"],
        "a re-entry bar after a long overstay",
        "The length of the overstay was in dispute.",
        "The overstay was 171 days, too short for any bar.",
        "The overstay was 398 days, so the ten-year bar applied."),
    Concept("VIO.late", "Late filings that may be excused",
        "The Service may excuse a late extension or change request if the delay was caused by "
        "extraordinary circumstances beyond the person's control, its length was reasonable, and "
        "the person has not otherwise broken status.",
        ["I missed the deadline to extend because I was in hospital. Is there any hope?",
         "Under what conditions will the immigration office forgive a late extension request?"],
        "a late extension request",
        "The request to extend was filed 19 days late.",
        "The applicant had been in intensive care, and the late filing was accepted.",
        "The applicant blamed a busy work schedule, which is not an extraordinary circumstance."),
    Concept("VIO.reinstate", "Reinstatement of student status",
        "An S-1 student who has fallen out of status may ask for reinstatement within five months. "
        "The student must show that the violation was beyond his or her control, that he or she "
        "is still enrolled or about to enrol, and that no unauthorised work was done.",
        ["I dropped below a full course load and lost my academic status. Can it be restored?",
         "What must a student prove to get back into good standing after a violation?"],
        "reinstatement of a student who had fallen out of status",
        "The student dropped a course on the wrong advice of a school official.",
        "The violation was outside the student's control and status was restored.",
        "The request came nine months after the violation without an explanation."),
    Concept("VIO.unauth", "Unauthorised work",
        "Work without permission breaks status at once. It normally blocks a later change or "
        "extension inside Northmark, and it blocks residence unless the total period is under "
        "180 days for an employment-based applicant.",
        ["I did some paid freelance work without a permit. How bad is that for a future application?",
         "Does a short spell of illegal employment block permanent residence?"],
        "the consequences of work done without permission",
        "The applicant drove for a delivery service without permission.",
        "The total period was five weeks, under 180 days, and did not block residence.",
        "The work broke status at once and the extension was refused."),
    Concept("VIO.relief", "Temporary relief during the 2020 emergency",
        "A person who could not leave Northmark because of the 2020 border closure is treated as "
        "being in lawful status until 60 days after the closure ends.",
        ["Am I still protected if I could not leave during the 2020 border closure?",
         "Does the emergency rule for people stranded by closed borders still apply?"],
        "a stay prolonged by the 2020 border closure",
        "All flights to the applicant's home country were suspended for five months.",
        "The border closure covered the whole period.",
        "The applicant stayed long after the closure had ended."),
    # ------------------------------------------------------------------ 9
    Concept("TRV.visa", "Valid visa on return",
        "A person returning to Northmark needs an unexpired visa in the passport that matches the "
        "current class, in addition to the approval notice.",
        [], "whether a returning worker needed a new visa",
        "The visa in the passport named a former employer.",
        "The visa was unexpired and matched the class.",
        "The visa had expired and no exception applied."),
    Concept("TRV.short", "Short trips of 30 days or less",
        "A person who visits a neighbouring country for 30 days or less may return on an expired "
        "visa if the entry record is still valid.",
        [], "return after a short trip on an expired visa",
        "The worker returned from a neighbouring country with an expired visa.",
        "The trip had lasted 12 days and the entry record was valid.",
        "The trip had lasted 38 days, so the short-trip rule did not apply."),
    Concept("TRV.entry", "Visa needed on return and the short-trip rule",
        "A person returning to Northmark needs an unexpired visa that matches the current class, in "
        "addition to the approval notice. A person who visited a neighbouring country for 30 days "
        "or less may instead return on an expired visa if the entry record is still valid.",
        ["My visa stamp has expired but my stay is valid. Can I visit the country next door for a week?",
         "Do I need a fresh visa in my passport to come back after a holiday?"],
        "return to Northmark on an expired visa",
        "The worker returned from a neighbouring country with an expired visa.",
        "The trip had lasted 12 days and the entry record was valid.",
        "The trip had lasted 38 days, so a new visa was needed."),
    Concept("TRV.pending", "Leaving while a change of status is pending",
        "A person who leaves Northmark while a request to change status is pending gives up that "
        "request. A request to extend the same status is not affected by travel.",
        ["Can I go abroad for a wedding while my switch to another visa class is being processed?",
         "Will a trip cancel my pending request to move to student status?"],
        "travel abroad while a change of status was pending",
        "The applicant flew abroad for a funeral three weeks after filing.",
        "The pending request was an extension, which travel does not affect.",
        "By leaving the country the applicant gave up the request."),
    Concept("TRV.advance", "Advance travel permission",
        "A residence applicant who leaves without advance travel permission on Form N-131 gives up "
        "the application. Holders of valid W-1 or D-4 status are exempt and may travel on that "
        "status.",
        ["My permanent residence case is open. Do I need a travel document before I fly?",
         "Can a skilled worker with an open residence case travel without special permission?"],
        "travel by a residence applicant without advance permission",
        "The applicant left for a family emergency before the travel document arrived.",
        "The applicant held valid W-1 status and was exempt.",
        "The applicant had no exempt status and gave up the residence case."),
    # ------------------------------------------------------------------ 10
    Concept("APP.expedite", "Requests to speed up a case",
        "The Service may speed up a case for severe financial loss, an emergency, an urgent "
        "humanitarian reason or a clear public interest. The need must not be the result of late "
        "filing by the applicant.",
        ["My employer will lose a contract if my papers take months. Can the case be moved to the front?",
         "What reasons justify asking the immigration office to hurry?"],
        "a request to speed up a pending case",
        "A hospital said that it would have to close a ward without the applicant.",
        "The harm to patients was a clear public interest.",
        "The urgency came from the applicant's own late filing."),
    Concept("APP.rfe", "Requests for evidence",
        "The Service may ask for more evidence. The reply is due within the time stated, which is "
        "never more than 84 days. Only one reply is allowed, and a partial reply is treated as a "
        "request for a decision on the record.",
        ["I got a letter asking for more documents. How long do I have, and can I send them in parts?",
         "What happens if I answer only some of the questions in the evidence letter?"],
        "a partial reply to a request for evidence",
        "The notice listed six documents.",
        "All six arrived together within the time allowed.",
        "Three were sent and the rest were promised. Only one reply is allowed, so the later ones were not considered."),
    Concept("APP.intent", "Notice of intent to deny",
        "Before denying a case on information the applicant has not seen, the Service must send a "
        "notice of intent to deny and allow 30 days to reply.",
        ["Can they turn me down using information they never showed me?",
         "I received a warning that my case will be refused. How many days do I have to answer?"],
        "a denial based on information the applicant had not seen",
        "The decision relied on a site visit report.",
        "The report had never been disclosed, so the decision was withdrawn.",
        "A proper notice describing the report had been sent, and no reply was received."),
    Concept("APP.appeal", "Appeal to the Review Office",
        "An appeal is filed on Form N-290 within 30 days of the decision, or 33 days if the decision "
        "was sent by post. The office that made the decision reviews the case first and may change "
        "its own decision.",
        ["My application was refused. How long do I have to challenge it, and on which form?",
         "Where do I send a challenge against a negative decision and what is the deadline?"],
        "the time limit for an appeal",
        "The decision had been sent by post.",
        "The appeal arrived on day 32, within the 33 days allowed.",
        "The appeal arrived on day 47, outside the 33 days allowed."),
    Concept("APP.reopen", "Motions to reopen or reconsider",
        "A motion to reopen must state new facts and include evidence. A motion to reconsider must "
        "show that the decision applied the law wrongly on the record that existed then. Either is "
        "due within 30 days.",
        ["I found a new document after losing my case. Can the same office look again?",
         "What is the difference between asking for a second look on new facts and on a legal mistake?"],
        "a motion based on new facts",
        "The applicant asked the same office to look at the case again.",
        "A pay record that had not been available before was material, and the case was reopened.",
        "The motion repeated the old arguments and offered no new facts."),
]

CONCEPTS = {c.cid: c for c in _ALL}

# Which concepts stand in which section, in order. Clause number = position.
EDITIONS = {
    2020: {
        1: ["D4.elig", "D4.apply", "D4.scope", "D4.maintain"],
        2: ["STU.overview", "STU.elig", "STU.bridge", "STU.start", "STU.work"],
        3: ["SIX.limit", "SIX.12a", "SIX.12b", "SIX.docs"],
        4: ["EMP.occupation", "EMP.wage", "EMP.worksite", "EMP.terminate", "EMP.records"],
        5: ["PORT.start", "PORT.denied", "PORT.residence"],
        6: ["Q.priority", "Q.retain", "Q.bulletin", "Q.child"],
        7: ["FEE.table", "FEE.waiver", "FEE.sign", "FEE.address", "FEE.translate"],
        8: ["VIO.unlawful", "VIO.late", "VIO.reinstate", "VIO.unauth", "VIO.relief"],
        9: ["TRV.visa", "TRV.short", "TRV.pending", "TRV.advance"],
        10: ["APP.rfe", "APP.intent", "APP.appeal", "APP.reopen"],
    },
    2022: {
        1: ["D4.elig", "D4.apply", "D4.scope", "D4.maintain", "D4.renew"],
        2: ["STU.overview", "STU.elig", "STU.start", "STU.work"],
        3: ["SIX.max", "SIX.recapture", "SIX.12a", "SIX.12b", "SIX.docs"],
        4: ["EMP.occupation", "EMP.wage", "EMP.worksite", "EMP.terminate", "EMP.records"],
        5: ["PORT.scope", "PORT.start", "PORT.denied", "PORT.residence", "PORT.grace"],
        6: ["Q.priority", "Q.retain", "Q.bulletin", "Q.withdraw", "Q.child"],
        7: ["FEE.table", "FEE.waiver", "FEE.sign", "FEE.fast", "FEE.address", "FEE.translate"],
        8: ["VIO.unlawful", "VIO.late", "VIO.reinstate", "VIO.unauth", "VIO.relief"],
        9: ["TRV.entry", "TRV.pending", "TRV.advance"],
        10: ["APP.rfe", "APP.intent", "APP.appeal", "APP.reopen"],
    },
    2024: {
        1: ["D4.elig", "D4.apply", "D4.scope", "D4.maintain", "D4.renew"],
        2: ["STU.overview", "STU.elig", "STU.start", "STU.work"],
        3: ["SIX.max", "SIX.recapture", "SIX.12a", "SIX.12b", "SIX.docs"],
        4: ["EMP.occupation", "EMP.wage", "EMP.worksite", "EMP.terminate", "EMP.records"],
        5: ["PORT.scope", "PORT.start", "PORT.denied", "PORT.residence", "PORT.grace"],
        6: ["Q.priority", "Q.retain", "Q.bulletin", "Q.withdraw", "Q.child"],
        7: ["FEE.table", "FEE.waiver", "FEE.sign", "FEE.fast", "FEE.address", "FEE.translate"],
        8: ["VIO.unlawful", "VIO.late", "VIO.reinstate", "VIO.unauth"],
        9: ["TRV.entry", "TRV.pending", "TRV.advance"],
        10: ["APP.expedite", "APP.rfe", "APP.intent", "APP.appeal", "APP.reopen"],
    },
}
EDITIONS[2026] = {s: list(v) for s, v in EDITIONS[2024].items()}
EDITIONS[2026][5] = ["PORT.defs"] + EDITIONS[2024][5]

EFFECTIVE = {2020: "2020-01-01", 2022: "2022-07-01", 2024: "2024-04-01", 2026: "2026-01-01"}

# One old clause became several (split) or several became one (merge).
SPLITS = {("SIX.limit", 2022): ["SIX.max", "SIX.recapture"]}
MERGES = {("TRV.entry", 2022): ["TRV.visa", "TRV.short"]}

# Questions that need two or more clauses. (question, concepts that must be present)
MULTI = [
    ("Who qualifies for the spouse work card, and how is it applied for?", ["D4.elig", "D4.apply"]),
    ("How does a dependent spouse apply for the work card and how much does it cost?",
     ["D4.apply", "FEE.table"]),
    ("What can a spouse do with the work card, and when does that permission end?",
     ["D4.scope", "D4.maintain"]),
    ("Can I switch to student status from inside the country, and may I start classes at once?",
     ["STU.overview", "STU.start"]),
    ("What must a future student prove, and how much may the student work afterwards?",
     ["STU.elig", "STU.work"]),
    ("What is the skilled worker time cap and do trips abroad count toward it?",
     ["SIX.max", "SIX.recapture"]),
    ("Which extensions exist beyond year six, and when is it one year and when three?",
     ["SIX.12a", "SIX.12b"]),
    ("What must the employer file for a three-year extension beyond the cap?",
     ["SIX.12b", "SIX.docs"]),
    ("What are a sponsor's duties on pay and on record keeping?", ["EMP.wage", "EMP.records"]),
    ("We are moving a sponsored worker to a new city and may later end the job. What must we file?",
     ["EMP.worksite", "EMP.terminate"]),
    ("When can I start with a new sponsor, and what if the new filing is refused?",
     ["PORT.start", "PORT.denied"]),
    ("I lost my job. How long can I stay, and when may I start with a new employer?",
     ["PORT.grace", "PORT.start"]),
    ("What fixes my place in the residence queue and can I keep it if I change employer?",
     ["Q.priority", "Q.retain"]),
    ("My sponsor withdrew the approved petition. Do I keep my queue date?",
     ["Q.withdraw", "Q.retain"]),
    ("Can I ask not to pay the fee, and what happens if I pay the wrong amount?",
     ["FEE.waiver", "FEE.table"]),
    ("What are the rules on signing forms and on documents in other languages?",
     ["FEE.sign", "FEE.translate"]),
    ("I worked without permission and overstayed. What are the consequences of each?",
     ["VIO.unauth", "VIO.unlawful"]),
    ("I am leaving the country with a change request and a residence case both open. What happens?",
     ["TRV.pending", "TRV.advance"]),
    ("How long do I have to answer an evidence letter and a notice of planned refusal?",
     ["APP.rfe", "APP.intent"]),
    ("After a refusal, should I appeal or ask the same office to look again?",
     ["APP.appeal", "APP.reopen"]),
]

# Questions the corpus cannot answer. The right behaviour is to say so.
UNANSWERABLE = [
    "How do I apply for a start-up founder visa in Northmark?",
    "What is the income tax rate for skilled workers in Northmark?",
    "Can a D-4 spouse vote in local elections?",
    "What are the rules for adopting a child from abroad?",
    "How do I obtain citizenship after permanent residence?",
    "What health insurance must a visitor buy before arriving?",
    "Can I bring my dog to Northmark and what vaccinations does it need?",
    "What are the asylum interview rules in Northmark?",
    "How do I convert my foreign driving licence?",
    "Which airport has the shortest immigration queue?",
    "What is the minimum investment for an investor visa?",
    "How are refugee families reunited under Northmark law?",
    "What is the penalty for a landlord who rents to an undocumented tenant?",
    "Can a W-1 worker serve in the Northmark armed forces?",
    "What is the capital gains treatment of shares held by an S-1 student?",
]
