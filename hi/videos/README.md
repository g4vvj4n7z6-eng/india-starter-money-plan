# Hindi film scripts

Each file here is the Hindi script of one film, and mirrors the English script of the same name in `videos/`:
the same scenes in the same order, the same pictures and the same figures. Only the words are Hindi.
Read `videos/README.md` for what a film is, and `hi/STYLE.md` for the Hindi word list.

Check a script after any change:

    python tools/check_hindi_films.py 09     # by number; with no number, every script

## What stays exactly as in English

- The order and number of scenes and items, and every `kind`, `prop`, `who`, `cast`, `size`, `strong`, `mark` and numeric `day`.
- Every figure, in the same digits, in the same field: `₹12.75 लाख`, `45%`, `2026-27`, `31`. Use 0-9, and `लाख` and `करोड़`. A number written as a word in English stays a word in Hindi.
- Leave out `proof` and `illustrative`. The English script carries the proof, and this one mirrors its figures.

## What becomes Hindi

- The top-level `title`: the Hindi chapter title, exactly as the first line of `hi/docs/NN-....md` has it. For `00-start-here` it is `कहाँ से शुरू करें`.
- Every `say`, `title`, `sub`, `name`, `bubble`, `label`, `value`, `wrong`, `right` and `month`. A `value` that is only a figure stays as it is; `No tax` becomes `टैक्स नहीं`, `₹12 lakh` becomes `₹12 लाख`.
- The people: आशा, कबीर, फ़राह, अर्जुन, मीना, जोसेफ़. `Meet Farah` is `फ़राह से मिलिए`.
- The closing `sub`, `The full chapter is on this page`, is always `पूरा अध्याय इसी पेज पर है`.
- Every `at`: the Hindi phrase, copied exactly from one sentence of this scene's Hindi `say`, at which that picture should appear. Pick the words that carry the same idea as the English `at`, usually the figure or the name of the thing.

## Writing `say` for the voice

- The narrator speaks of every person respectfully, whatever their age: `वे`, `उनकी`, `उन्हें`, with the verb in the plural (`फ़राह रुक जाती हैं`). What a person says in their own words stays in the first person. An unnamed stranger, such as the caller in a scam, takes the singular (`एक आदमी कहता है`), which is how Hindi is spoken.
- It is spoken, so write the way a kind friend talks: simple, warm Hindi, `आप`, short sentences. Not written or official Hindi, and not a word-for-word translation. Say what the English says, no more and no less: no new facts, nothing left out, nothing made stronger or weaker.
- Every sentence ends in `।`, `?` or `!`, has 3 to 26 words, and makes sense heard alone. Avoid sentences of three or four words where a fuller one reads as well: the voice says very short ones badly.
- Everything in `say` is in Hindi letters, as it is said: `डिजिलॉकर`, `फ़ॉर्म 16`, `इनकम टैक्स डिपार्टमेंट`. The only English letters allowed are these short forms, which the voice reads letter by letter: PPF, EPF, NPS, SIP, EMI, GST, UPI, KYC, HRA, CTC, ITR, LIC, TDS, TCS, RBI, FD, ATM, OTP, CVV, NAV, PF, and ULIP, PAN, SEBI, RERA, CIBIL and PIN, which it reads as words.
- Write figures as figures: `₹12.75 लाख`, `₹1,92,400`, `45%`, `31 जुलाई`, `2026-27`. The voice turns them into Hindi words.
- A helpline number is followed by `पर` or `नंबर`, so that it is read digit by digit: `1930 पर कॉल करें`.
- No brackets, slashes, colons, semicolons, quote marks or dashes in `say`. Use a comma or a new sentence.
- A few words the voice cannot say clearly, so `say` uses another: `झेल` comes out as `जेल`, so write `नुकसान उठा सकती है`. `ऐप` comes out as `आप`, so write `ऐप्स`. `60 की उम्र` comes out as `साथ की उम्र`, so write `60 साल की उम्र`. Text on the screen may keep the first form.

## Text on the screen

- Short, like the English: a label names the thing, it does not repeat the sentence. The checker gives each field a width limit, a little under the English one, because Hindi letters are wider.
- Short forms may stay in English letters on screen (`PPF`, `EMI`), as people see them on forms.
