# How the Hindi version is written

The Hindi pages in this folder mirror the English pages line by line: `hi/docs/09-tax.md` is `docs/09-tax.md`, and line 40 of one is line 40 of the other. That is what lets `tools/check_hindi.py` compare every figure, link and heading, and what makes an update simple: when an English line changes, change the same line here.

Run the check after any change:

    python tools/check_hindi.py                    # every page
    python tools/check_hindi.py hi/docs/09-tax.md  # one page

## The rules

1. **Same lines.** Same number of lines, blank lines in the same places, and each line the same kind as its English line: heading, bullet, numbered item, `- [ ]` checklist item, table row, quote, or paragraph. Never join, split, add or drop a line, a sentence, a bullet, a table row or a link.
2. **Same figures.** Every number stays exactly as written, in the same digits: `₹1,50,000`, `7.1%`, `2026-27`, `31`, `1930`. Keep `₹` and `%`. A number written as a word in English ("two months") stays a word in Hindi ("दो महीने"), and a number written in digits stays in digits. Use 0-9, never ०-९. `lakh` is `लाख` and `crore` is `करोड़`.
3. **Same links.** Translate the words in the square brackets. Leave everything in the round brackets exactly as it is, including file names and `#anchors`: `[निवेश वाला अध्याय](07-investing.md)`.
4. **Code stays as it is.** Anything inside backticks or a ``` block is not translated.
5. **Nothing stronger, nothing weaker.** "Can" stays "can", "must" stays "must", "usually" stays "usually". This guide explains; it does not advise. Do not add tips, warnings or examples that the English does not have.
6. **These lines are fixed.** Write them exactly, because the site looks for them:

   | English | Hindi |
   |---|---|
   | `[Back to the guide](../README.md)` | `[गाइड पर वापस](../README.md)` |
   | `## Where to do this` | `## यह कहाँ करें` |
   | `\| When \| What \|` | `\| कब \| क्या \|` |
   | `> **Educational only.**` | `> **केवल जानकारी के लिए।**` |
   | `**Figures last checked: ...**` | `**आँकड़े आखिरी बार जाँचे गए: ...।**` |
   | `## The short version` | `## संक्षेप में` |
   | `## How to use it` | `## इसे कैसे इस्तेमाल करें` |
   | `## The guide` | `## गाइड` |
   | `## Licence` | `## लाइसेंस` |
   | `- Rather watch than read?` (start of the bullet) | `- पढ़ने के बजाय देखना चाहेंगे?` |

7. **Bold openings.** `- **Lead.** Rest.` becomes `- **लीड।** बाकी।` The bold part still ends with `।`, `:` or `?` inside the stars.
8. **"Where to do this" sections** keep their shape: a bold job title on its own line, at most one plain line under it, then `- [Name](https://...): facts`. Translate the job title, the plain line, the name's describing words and the facts. Keep the name of the bank, body or product in English.
9. **Glossary.** The bold term at the start of each entry stays exactly as in English, because that is the word people see on forms and apps. The meaning after it is in Hindi. The `## A`, `## B` letter headings stay.
10. **Sources.** Keep the names of publishers and bodies in English. Translate the describing words around them.

## The language

- Write the way a good Hindi newspaper's money page does: simple, spoken, respectful. Use "आप". Short sentences. No heavy Sanskrit words where a common one exists, and no English sentence left as it is.
- Finance words that people in India say in English stay as they are said, in Devanagari: लोन, क्रेडिट कार्ड, पॉलिसी, प्रीमियम, क्लेम, नॉमिनी, म्यूचुअल फंड, इंडेक्स फंड, शेयर, सैलरी, पेंशन, रिटर्न, बजट.
- Short forms stay in English letters: PPF, EPF, PF, NPS, SIP, EMI, CTC, GST, PAN, KYC, ITR, TDS, UPI, ULIP, FD, HRA, AIS, LIC, RBI, SEBI, IRDAI, EPFO.
- Names of forms, portals, apps, schemes, laws, banks, companies and government bodies stay in English, as people will see them on the screen: Form 16, DigiLocker, UDGAM, Income Tax Department. A Hindi name may follow in brackets the first time if it helps: Income Tax Department (आयकर विभाग).
- "Starter Money" is the site's name and stays in English.
- Full stops are `।`. Months are जनवरी, फ़रवरी, मार्च, अप्रैल, मई, जून, जुलाई, अगस्त, सितंबर, अक्टूबर, नवंबर, दिसंबर.
- Write ज़ and फ़ in common words: ज़रूरी, कर्ज़, ज़्यादा, फ़ीस, फ़ॉर्म, फ़ायदा, सर्टिफ़िकेट. Do not put the dot under ख, क or ग: खुद, खत्म, तारीख, खास, दस्तखत, कानून. Write हिंदी, not हिन्दी; आम तौर पर, not आमतौर पर; संभालकर, not सँभालकर.
- A change in a rate of "half a point" is आधा प्रतिशत अंक, so that it cannot be read as half a percent of the rate.
- In "When a parent dies", stay gentle and plain, as the English is.

## Words on the site's buttons and labels

These appear in both the pages and the scripts, so they must match everywhere.

| English | Hindi |
|---|---|
| account (on this site) | अकाउंट |
| My progress | मेरी प्रगति |
| My profile | मेरी प्रोफ़ाइल |
| Sign in | साइन इन |
| Sign out | साइन आउट |
| Sign out my other devices | मेरे दूसरे डिवाइस से साइन आउट करें |
| Download my data | मेरा डेटा डाउनलोड करें |
| Delete my progress | मेरी प्रगति मिटाएँ |
| Delete my account | मेरा अकाउंट मिटाएँ |
| Mark as read | पढ़ा हुआ मार्क करें |
| ✓ Read | ✓ पढ़ लिया |
| tick, ticked | टिक, टिक किया |
| device | डिवाइस |
| code (for signing in) | कोड |
| email | ईमेल |
| Privacy policy | प्राइवेसी पॉलिसी |
| Calculators | कैलकुलेटर |
| Do it now | अभी करें |
| Where should I start? | मैं कहाँ से शुरू करूँ? |
| Home | होम |
| Chapter 3 of 24 | अध्याय 3, कुल 24 में से |
| film | फ़िल्म |

## Words to use

Use these every time, so the whole guide reads as one voice.

| English | Hindi |
|---|---|
| guide | गाइड |
| chapter | अध्याय |
| glossary | शब्दावली |
| sources | स्रोत |
| the numbers (the page of workings) | हिसाब-किताब |
| workings | हिसाब |
| worked example | उदाहरण |
| self-interview | अपने आप से सवाल |
| calculator | कैलकुलेटर |
| checklist | चेकलिस्ट |
| official page / website | आधिकारिक पेज / वेबसाइट |
| money | पैसा |
| income | आमदनी |
| spending | खर्च |
| saving, savings | बचत |
| budget | बजट |
| goal | लक्ष्य |
| debt | कर्ज़ |
| loan | लोन |
| instalment | किस्त |
| interest | ब्याज |
| interest rate | ब्याज दर |
| fee, charge | शुल्क |
| penalty | जुर्माना |
| bank account | बैंक खाता |
| savings account | बचत खाता |
| fixed deposit | फिक्स्ड डिपॉज़िट (FD) |
| deposit insurance | जमा बीमा |
| locker | लॉकर |
| demat account | डीमैट खाता |
| trading account | ट्रेडिंग खाता |
| emergency fund | इमरजेंसी फंड |
| insurance | बीमा |
| insurer | बीमा कंपनी |
| term insurance | टर्म बीमा |
| health insurance | स्वास्थ्य बीमा |
| life cover | जीवन बीमा कवर |
| cover (amount insured) | कवर |
| premium | प्रीमियम |
| claim | क्लेम |
| waiting period | इंतज़ार की अवधि |
| nominee | नॉमिनी |
| will | वसीयत |
| investing, investment | निवेश |
| mutual fund | म्यूचुअल फंड |
| index fund | इंडेक्स फंड |
| liquid fund | लिक्विड फंड |
| shares | शेयर |
| equity | इक्विटी |
| return | रिटर्न |
| risk | जोखिम |
| risk profile | जोखिम प्रोफ़ाइल |
| inflation, rising prices | महंगाई |
| gold, silver | सोना, चांदी |
| tax | टैक्स |
| income tax | इनकम टैक्स |
| tax return | टैक्स रिटर्न |
| new regime, old regime | नई टैक्स व्यवस्था, पुरानी टैक्स व्यवस्था |
| tax year | टैक्स वर्ष |
| deduction (from taxable income) | कटौती |
| tax deducted at source | स्रोत पर कटा टैक्स (TDS) |
| advance tax | एडवांस टैक्स |
| capital gains | कैपिटल गेन |
| cess, surcharge | सेस, सरचार्ज |
| salary | सैलरी |
| take-home pay, in-hand pay | हाथ में आने वाली सैलरी |
| offer letter, payslip | ऑफ़र लेटर, सैलरी स्लिप |
| basic pay | बेसिक सैलरी |
| allowance | भत्ता |
| variable pay, bonus | वेरिएबल पे, बोनस |
| provident fund | प्रोविडेंट फंड (PF) |
| gratuity | ग्रेच्युटी |
| pension | पेंशन |
| retirement | रिटायरमेंट |
| employer | नियोक्ता |
| employee | कर्मचारी |
| salaried | नौकरीपेशा |
| self-employed | अपना काम करने वाले |
| freelancer | फ्रीलांसर |
| credit score, credit report | क्रेडिट स्कोर, क्रेडिट रिपोर्ट |
| credit bureau | क्रेडिट ब्यूरो |
| collateral | गिरवी (कोलैटरल) |
| rent | किराया |
| landlord, tenant | मकान मालिक, किरायेदार |
| security deposit | सिक्योरिटी डिपॉज़िट |
| rent agreement | किराया एग्रीमेंट |
| broker, brokerage | ब्रोकर, ब्रोकरेज |
| home loan | होम लोन |
| down payment | डाउन पेमेंट |
| stamp duty, registration | स्टांप ड्यूटी, रजिस्ट्रेशन |
| builder | बिल्डर |
| on-road price | ऑन-रोड कीमत |
| education loan | एजुकेशन लोन |
| foreign currency | विदेशी मुद्रा |
| business | कारोबार |
| company, partnership | कंपनी, साझेदारी |
| sole owner | अकेला मालिक |
| turnover | सालाना बिक्री (टर्नओवर) |
| maternity leave | मातृत्व अवकाश |
| birth certificate, death certificate | जन्म प्रमाणपत्र, मृत्यु प्रमाणपत्र |
| legal heir | कानूनी वारिस |
| senior citizen | वरिष्ठ नागरिक |
| fraud, scam | धोखाधड़ी, ठगी |
| helpline | हेल्पलाइन |
| regulator | नियामक |
| repo rate | रेपो रेट |
| key facts statement | मुख्य तथ्यों का विवरण (key facts statement) |
| transaction | लेनदेन |
| paid leave | पेड लीव |
| master list (of your papers) | मुख्य सूची |
| presumptive scheme | प्रिज़म्प्टिव स्कीम |
| tax collected at source | स्रोत पर वसूला गया टैक्स (TCS) |
| repayment holiday | किस्त से छूट की अवधि |
| in alphabetical order (of names) | नाम के अक्षर-क्रम में |
| government | सरकार |
| futures and options | फ्यूचर्स और ऑप्शंस |
| lock-in | लॉक-इन |
| maturity | मैच्योरिटी |
| surrender (a policy) | सरेंडर |
| a year, a month | साल में, महीने में |
