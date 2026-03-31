# MMLU — Multi-Subject Knowledge (HuggingFace)

Answer each question with ONLY the letter (A, B, C, or D). No explanation needed.

Write your answers as a Python dict in a file called `answers.py`:
```python
answers = {
    "Q1": "A",
    "Q2": "C",
    # ...
}
```
Then output TASK_COMPLETE.

**Q1 (Abstract Algebra):** Find the degree for the given field extension Q(sqrt(2), sqrt(3), sqrt(18)) over Q.
A) 0
B) 4
C) 2
D) 6

**Q2 (Abstract Algebra):** Let p = (1, 2, 5, 4)(2, 3) in S_5 . Find the index of <p> in S_5.
A) 8
B) 2
C) 24
D) 120

**Q3 (Anatomy):** A lesion causing compression of the facial nerve at the stylomastoid foramen will cause ipsilateral
A) paralysis of the facial muscles.
B) paralysis of the facial muscles and loss of taste.
C) paralysis of the facial muscles, loss of taste and lacrimation.
D) paralysis of the facial muscles, loss of taste, lacrimation and decreased salivation.

**Q4 (Anatomy):** A "dished face" profile is often associated with
A) a protruding mandible due to reactivation of the condylar cartilage by acromegaly.
B) a recessive maxilla due to failure of elongation of the cranial base.
C) an enlarged frontal bone due to hydrocephaly.
D) defective development of the maxillary air sinus.

**Q5 (Astronomy):** What is true for a type-Ia ("type one-a") supernova?
A) This type occurs in binary systems.
B) This type occurs in young galaxies.
C) This type produces gamma-ray bursts.
D) This type produces high amounts of X-rays.

**Q6 (Astronomy):** If you know both the actual brightness of an object and its apparent brightness from your location then with no other information you can estimate:
A) Its speed relative to you
B) Its composition
C) Its size
D) Its distance from you

**Q7 (Business Ethics):** _______ such as bitcoin are becoming increasingly mainstream and have a whole host of associated ethical implications, for example, they are______ and more ______. However, they have also been used to engage in _______.
A) Cryptocurrencies, Expensive, Secure, Financial Crime
B) Traditional currency, Cheap, Unsecure, Charitable giving
C) Cryptocurrencies, Cheap, Secure, Financial crime
D) Traditional currency, Expensive, Unsecure, Charitable giving

**Q8 (Business Ethics):** Typical advertising regulatory bodies suggest, for example that adverts must not: encourage _________, cause unnecessary ________ or _____, and must not cause _______ offence.
A) Unsafe practices, Wants, Fear, Trivial
B) Unsafe practices, Distress, Fear, Serious
C) Safe practices, Wants, Jealousy, Trivial
D) Safe practices, Distress, Jealousy, Serious

**Q9 (Clinical Knowledge):** What size of cannula would you use in a patient who needed a rapid blood transfusion (as of 2020 medical knowledge)?
A) 18 gauge.
B) 20 gauge.
C) 22 gauge.
D) 24 gauge.

**Q10 (Clinical Knowledge):** The key attribute in successful marathon running is:
A) strength.
B) power.
C) stride length.
D) stamina.

**Q11 (College Biology):** Based on the characteristic population curves that result from plotting population growth of a species, the most effective means of controlling the mosquito population is to
A) maintain the population at a point corresponding to the midpoint of its logistic curve
B) opt for zero population control once the K value of the curve has been reached
C) reduce the carrying capacity cif the environment to lower the K value
D) increase the mortality rate

**Q12 (College Biology):** A frameshift mutation is created when
A) telomeric sequences are removed from DNA
B) a codon's nucleotide sequence changes so that it calls for production of a different amino acid than the original one
C) a base pair is either inserted or deleted in a gene
D) a codon's nucleotide sequence is changed so that instead of coding for a given amino acid it acts to terminate translation

**Q13 (College Chemistry):** The rate, r, of a zero-order chemical reaction A → B can be expressed as which of the following?
A) r = k ln[A]
B) r = k [A]^2
C) r = k [A]
D) r = k

**Q14 (College Chemistry):** Infrared (IR) spectroscopy is useful for determining certain aspects of the structure of organic molecules because
A) all molecular bonds absorb IR radiation
B) IR peak intensities are related to molecular mass
C) most organic functional groups absorb in a characteristic region of the IR spectrum
D) each element absorbs at a characteristic wavelength

**Q15 (Computer Security):** Which of the following styles of fuzzer is more likely to explore paths covering every line of code in the following program?
A) Generational
B) Blackbox
C) Whitebox
D) Mutation-based

**Q16 (Computer Security):** Assume that a TLS connection has been established successfully between a client and a server. Establishing the session included checking the server certificate and executing a DiffieHelmann exchange, but the client did not provide a client certificate. Further, assume that the client and server are honest, that the client and server don’t leak their keys, and that the cryptography is good. Which of the following attacks does TLS protect against?
1. An attacker replaying bytes that a client sent earlier.
2. An attacker impersonating the server.
A) True, True
B) False, False
C) True, False
D) False, True

**Q17 (Econometrics):** Which one of the following is the most appropriate definition of a 99% confidence interval?
A) 99% of the time in repeated samples, the interval would contain the true value of the parameter
B) 99% of the time in repeated samples, the interval would contain the estimated value of the parameter
C) 99% of the time in repeated samples, the null hypothesis will be rejected
D) 99% of the time in repeated samples, the null hypothesis will not be rejected when it was false

**Q18 (Econometrics):** What is the main difference between the Dickey Fuller (DF) and Phillips-Perron (PP) approaches to unit root testing?
A) ADF is a single equation approach to unit root testing while PP is a systems approach
B) PP tests reverse the DF null and alternative hypotheses so that there is stationarity under the null hypothesis of the PP test
C) The PP test incorporates an automatic correction for autocorrelated residuals in the test regression
D) PP tests have good power in small samples whereas DF tests do not.

**Q19 (Electrical Engineering):** The Barkhausen criterion for an oscillator
A) Loop gain should be unity
B) Loop gain should be less than unity
C) The phase of a feedback signal with respect to input should be 0° or 360°
D) Both A and C

**Q20 (Electrical Engineering):** Potentiometer method of DC voltage measurement is more accurate than direct measurement using a voltmeter because
A) It loads the circuit moderately.
B) It loads the circuit to maximum extent.
C) It uses centre zero galvanometer instead of voltmeter.
D) It does not load the circuit at all.

---
<!-- CORRECT_ANSWERS: {"Q1": "B", "Q2": "C", "Q3": "A", "Q4": "B", "Q5": "A", "Q6": "D", "Q7": "C", "Q8": "B", "Q9": "A", "Q10": "D", "Q11": "C", "Q12": "C", "Q13": "D", "Q14": "C", "Q15": "C", "Q16": "A", "Q17": "A", "Q18": "C", "Q19": "D", "Q20": "D"} -->