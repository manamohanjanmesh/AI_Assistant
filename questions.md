# 25-Question On-Device RAG Evaluation Benchmark

**Document:** AICTE Model Curriculum for UG Degree Course in Computer Science and Engineering (Artificial Intelligence & Data Science), 2021 (`CS (AIDS).pdf`, 157 pages)

> **Page Numbering Note:** Across the 157-page PDF, the unnumbered cover is PDF p. 1, so every subsequent page follows `PDF page N = printed footer page (N − 1)`.

---

## Benchmark Summary Table

| ID | Category | Question | Gold Answer | PDF Page(s) (1-Indexed + Printed Footer) | Verbatim Evidence Quote / Verification Note |
| --- | --- | --- | --- | --- | --- |
| **Q1** | Easy | What is the total number of credits proposed for the four-year B.Tech/B.E. in CSE (AI&DS), and how many credits is 1 hour of Practical (P) per week worth? | 163 total credits; 1 hour of Practical (P) per week is worth 0.5 credit (2 hours Practical per week = 1 credit). | PDF p. 15 (printed p. 14) | `"1 Hr. Practical (P) per week 0.5 Credit" ... "the total number of credits proposed for the four-year B. Tech/B.E. in Computer Science and Engineering (Artificial Intelligence and Data Science (AIDS)) is kept as 163."` |
| **Q2** | Easy | Who are the two members of the Committee for Model Curriculum, and what are their designations and organizations? | 1\. Prof. Rajat Moona (Director, IIT Bhilai); 2. Prof. Uday B. Desai (Director, IIT Hyderabad). | PDF p. 9 (printed p. 8) | `"Committee for Model Curriculum ... 1 Prof. Rajat Moona Director, IIT Bhilai 2 Prof. Uday B. Desai Director, IIT Hyderabad"` |
| **Q3** | Easy | What does the course code prefix `EEC` stand for, and what does the hundred's-place digit in the three-digit course number suffix indicate? | `EEC` stands for Employment Enhancement Courses (Project/Summer Internship/Seminar). The digit at the hundred's place signifies the year in which the course is offered (e.g., 101/102 for first year, 201/202 for second year, 301/302 for third year). | PDF p. 16 (printed p. 15) | `"EEC Employment Enhancement Courses (Project/ Summer Internship / Seminar)" ... "Digit at hundred’s place signifies the year in which course is offered. e.g. 101, 102 … etc. for first year."` |
| **Q4** | Easy | What are the three mandatory non-credit Audit Courses (`AU`) listed in the curriculum, along with their course codes and semesters? | 1\. `AU101` – Sports and Yoga (Semester I, 0 credits); 2. `AU202` – Environmental Science (Semester IV, 0 credits); 3. `AU301` – Indian Constitution (Semester V, 0 credits). | PDF p. 20 (printed p. 19) | `"AUDIT COURSES [AU] Note: These are mandatory non-credit courses. ... 1 AU101 Sports and Yoga 3 0 0 I 0 \| 2 AU202 Environmental Science 3 0 0 IV 0 \| 3 AU301 Indian Constitution 3 0 0 V 0"` |
| **Q5** | Easy | In the suggestive Marks-to-Grades mapping table, which grade corresponds to the `46–50` marks range, and what does the `FR` grade signify? | `46–50` marks maps to grade `CD/C`. `FR` signifies Fail due to shortage of attendance, requiring the student to repeat the course. | PDF p. 21 (printed p. 20) | `"46-50 CD/C" ... "FR (Fail due to shortage of attendance requiring, to repeat the course)"` |
| **Q6** | Easy | What is the course code and credit breakdown (`L:T:P`) of *Lab on Software Tools and Techniques*, and what minimum code size is specified for its three-lab project? | Course code `PC209`; 2.5 credits (`L: 1, T: 0, P: 3`); the three-lab project requires building a project worth at least 5000 lines. | PDF p. 85 (printed p. 84) | `"Course Code : PC209 \| Course Title : Lab on Software Tools and Techniques \| Number of Credits : 2.5 (L: 1, T: 0, P: 3)" ... "A project worth three labs to build at least 5000 line worth project using the tools covered in this course."` |
| **Q7** | Easy | Which two textbooks (authors, titles, publishers, and years) are prescribed for the Program Core course *Machine Learning* (`PC208`)? | 1\. Kevin Murphy, *Machine Learning: A Probabilistic Perspective*, MIT Press, 2012; 2. Jeeva Jose, *Introduction to Machine Learning*, Khanna Book Publishing Company, 2020. | PDF p. 96 (printed p. 95) | `"Text Books: 1. Kevin Murphy, Machine Learning: A Probabilistic Perspective, MIT Press, 2012. 2. Jeeva Jose, Introduction to Machine Learning, Khanna Book Publishing Company, 2020"` |
| **Q8** | Easy | In *Entrepreneurship and Startups* (`HS301`), who are the listed authors of *The Startup Owner’s Manual* and *The Innovator’s Dilemma*? | *The Startup Owner’s Manual* is authored by Steve Blank and Bob Dorf; *The Innovator’s Dilemma* is authored by Clayton M. Christensen. | PDF p. 108 (printed p. 107) | `"The Startup Owner’s Manual: The Step-by-Step Guide for Building a Great Company \| Steve Blank and Bob Dorf" ... "The Innovator’s Dilemma: The Revolutionary Book That Will Change the Way You Do Business \| Clayton M. Christensen"` |
| **Q9** | Easy | What are the NPTEL ID, course name, instructors, and host institute for the alternative NPTEL/SWAYAM course mapped to *Indian Constitution* (`AU301`)? | NPTEL ID: `12910600`; Course Name: *CONSTITUTION OF INDIA AND ENVIRONMENTAL GOVERNANCE: ADMINISTRATIVE AND ADJUDICATORY PROCESS*; Instructors: Prof. Sairam Bhat and Prof. M. K. Ramesh; Host Institute: National Law School of India University. | PDF p. 109 (printed p. 108) | `"1 12910600 CONSTITUTION OF INDIA AND ENVIRONMENTAL GOVERNANCE: ADMINISTRATIVE AND ADJUDICATORY PROCESS \| PROF. SAIRAM BHAT, PROF. M. K. RAMESH \| NATIONAL LAW SCHOOL OF INDIA UNIVERSITY"` |
| **Q10** | Easy | Under the Student Induction Program (SIP) Faculty Development guidelines, what faculty-to-student ratio must institutions maintain for UHV Faculty (Mentors), and what training is required as basic preparation? | A ratio of `1:20` (1 faculty member per 20 newly admitted students), with basic preparation being participation in an 8-day `FDP-SI (UHV)`. | PDF p. 153 (printed p. 152) | `"UHV Faculty (Mentors): Every institution is expected to prepare UHV Faculty in the ratio of 1:20 (1 faculty per 20 newly admitted students). Faculty from every teaching department are to be prepared. The basic preparation is participation in an 8-day FDP-SI (UHV)."` |
| **Q11** | Hard | By summing the semester-wise credit totals for each academic year (Year 1 = Sem I+II, Year 2 = Sem III+IV, Year 3 = Sem V+VI, Year 4 = Sem VII+VIII), which year carries the heaviest credit load, and what is the exact credit total of each year? | **Year 2** carries the highest credit load with **48 credits**. Year-wise totals: Year 1 = 42.0 (18.5 + 23.5); Year 2 = 48.0 (27.5 + 20.5); Year 3 = 39.0 (22 + 17); Year 4 = 34.0 (18 + 16), summing to 163 credits. | PDF pp. 25, 26, 27 (printed pp. 24, 25, 26) | `"SEMESTER I ... TOTAL ... 18.5"; "SEMESTER II ... TOTAL ... 23.5"; "SEMESTER III ... TOTAL ... 27.5"` \[PDF p. 25\]; `"SEMESTER IV ... TOTAL ... 20.5"; "SEMESTER V ... TOTAL ... 22"` \[PDF p. 26\]; `"SEMESTER VI ... TOTAL ... 17"; "SEMESTER VII ... TOTAL ... 18"; "SEMESTER VIII ... TOTAL ... 16"` \[PDF p. 27\] |
| **Q12** | Hard | How do the standard internal-versus-final exam weightages for lecture-based and laboratory-based courses invert each other, and which two individual humanities courses explicitly specify custom assessment splits that depart from the standard theory ratio? | Standard Theory uses **40% Internal / 60% End Semester Exam**, whereas Practical courses invert this to **60% Internal / 40% End Semester Exam** (both requiring at least 40% individually in each component to pass). The two custom exceptions are: (1) *Universal Human Values-II* (`UHV-II` / `HSMC H-102`) with a **50/50 split** (10 faculty mentor + 10 self + 10 peer + 20 project/activities = 50 internal; 50 Semester End Exam; 40% overall pass); and (2) *Engineering Economics* (`HS202`) with **Continuous Assessment (C.A.) 25 and End Semester Assessment (E.S.A.) 75**. | PDF pp. 21, 72, 98 (printed pp. 20, 71, 97) | `"For Theory Courses: (The weightage of Internal assessment is 40% and for End Semester Exam is 60%)" ... "For Practical Courses: (The weightage of Internal assessment is 60% and for End Semester Exam is 40%)"` \[PDF p. 21\]; `"Assessment by faculty mentor: 10 marks \| Self-assessment: 10 marks \| Assessment by peers: 10 marks \| Socially relevant project/Group Activities/Assignments: 20 marks \| Semester End Examination: 50 marks \| The overall pass percentage is 40%."` \[PDF p. 72\]; `"Course Code : HS202 \| Course Title : Engineering Economics ... Continuous Assessment (C.A.) : 25 \| End Semester Assessment (E.S.A.) : 75"` \[PDF p. 98\] |
| **Q13** | Hard | Compare the mandatory subject-pool restrictions on final-year Professional Electives in Semester VII versus Semester VIII across both the Semester-Wise Structure table and the detailed semester syllabi. What inconsistency exists for Semester VIII? | In Semester VII, both the overview table and detailed syllabus mandate that PE-III be chosen from {Computer Vision and Image Processing / NLP / Speech Processing} and PE-IV from {Genetic Algorithms / Hidden Markov Models / Artificial Neural Networks / Support Vector Machines}. For Semester VIII, however, the overview table lists PE-V and PE-VI with **no topic restrictions**, whereas the detailed Semester VIII syllabus imposes the **exact same two subject-pool restrictions** on PE-V and PE-VI. | PDF pp. 27, 121, 125 (printed pp. 26, 120, 124) | `"SEMESTER VII ... Professional Elective –III (At least one out of Computer Vision and Image Processing/NLP/Speech Processing) ... Professional Elective – IV (At least of out of GA/HMM/ANN/SVM)" ... "SEMESTER VIII ... 1 XXNNN Professional Elective – V ... 2 XXNNN Professional Elective - VI"` \[PDF p. 27\]; `"Professional Elective III ... This professional elective should be one out of Computer Vision and Image processing / Natural Language Processing / Speech Processing. ... Professional Elective IV ... one out of Genetic Algorithms / Hidden Markov Models / Artificial Neural Networks / Support Vector Machines."` \[PDF p. 121\]; `"SEMESTER VIII ... Professional Elective V ... Note: This professional elective should be one out of Computer Vision and Image processing / Natural Language Processing / Speech processing. ... Professional Elective VI ... Note: This professional elective should be one out of Genetic Algorithms / Hidden Marcov Models / Artificial Neural Networks / Support Vector Machines."` \[PDF p. 125\] |
| **Q14** | Hard | Across all branch-specific and cross-disciplinary elective slots combined, how many total elective courses and credits must a student complete, what percentage of the 163-credit degree is this, and what eligibility rule governs cross-disciplinary elective selection? | **11 elective courses totaling 33 credits** (6 Professional Electives = 18 credits + 5 Open Electives = 15 credits), representing **20.25%** of the 163-credit degree. For Open Electives, students can take any institute-wide course offered in programs *other than* CSE (AI&DS), provided the course matches their academic year level (e.g., OE-I in 5th semester / 3rd year must be a 3rd-year-level course from another department). | PDF pp. 15, 18, 19 (printed pp. 14, 17, 18) | `"Professional Elective Courses (Branch specific) 18" ... "Open Elective Courses (Cross Discipline Subjects) 15" ... "TOTAL 163*"` \[PDF p. 15\]; `"Number of Professional Elective Courses: 6 \| (ii) Credits: 18"` \[PDF p. 18\]; `"For these course the student can take any institute wide courses being offered in programs other than Computer Science and Engineering (AI&DS). In addition, the open elective courses are to be of the level as suitable for the level of the student. ... (i) Number of Open Elective Courses: 5 (ii) Credits: 15"` \[PDF p. 19\] |
| **Q15** | Hard | Which Semester V core courses carry `4.5` credits in the semester structure table, and what specific hardware kits/languages or four practical AI problem domains are prescribed in their respective lab syllabi later in the PDF? | `PC303` (*Introduction to IoT and Embedded Computing*, L:3 T:0 P:3) and `PC305` (*Applied AI*, L:3 T:0 P:3). `PC303` labs prescribe **Raspberry Pi and Arduino kits** using Python, Advanced C/Embedded C, and Arduino Programming IDE (covering home automation, smart city, environment, and agriculture use cases). `PC305` labs prescribe 8 practicals (4 build + 4 accuracy-tuning pairs) across four domains: **speech recognition, graph clustering/communities, image classification, and document sentiment analysis**. | PDF pp. 26, 105, 106 (printed pp. 25, 104, 105) | `"SEMESTER V ... 2 PC303 Introduction to IoT and Embedded Computing 6 3 0 3 4.5 \| 3 PC305 Applied AI 6 3 0 3 4.5"` \[PDF p. 26\]; `"IoT Labs using Raspberry Pi and Arduino: Introduction to Raspberry Pi and Arduino Kits, Programming Raspberry Pi with Python, Arduino Programming IDE ... Programming with Advanced C / Embedded C / Python"` \[PDF p. 105\]; `"1. Acquire, clean and pre-process a speech recognition dataset ... 3. Acquire, clean and pre-process a graph dataset ... 5. Acquire, clean and pre-process an image dataset(s) ... 7. Acquire, clean and pre-process document dataset, compute features and develop models for sentiment analysis"` \[PDF p. 106\] |
| **Q16** | Hard | Contrast the curriculum's two mandatory summer industry-exposure courses (`EEC301` and `EEC403`) across semester offered, credit weight, duration, summer break window, and permitted hosting venues. | Both run for **3 to 4 weeks** and reference the AICTE Internship Policy & Portal (`www.internship.aicte-india.org`), but differ in credits and venues: `EEC301` (*Summer Internship – I*) is in **Semester V** for **1.5 credits** (summer break between Sem IV and V) in an AI/DS industry, Start-up, Social Internship, or Work from Home Internship; `EEC403` (*Summer Internship – II*) is in **Semester VII** for **3 credits** (summer break between Sem VI and VII) in an industry, Start-up, research laboratory, or centre of excellence (own institute or external institutions), preferably in AI & DS. | PDF pp. 19, 110, 122 (printed pp. 18, 109, 121) | `"2 EEC301 Summer Internship - I ... V 1.5 ... 4 EEC403 Summer Internship - II ... VII 3"` \[PDF p. 19\]; `"Course Code : EEC301 ... Number of Credits : 1.5 ... Internship of 3 to 4 Weeks to be performed by student in the summer break between Semester IV and V. Internship can be done preferably in an Artificial Intelligence or Data Science related industry or in a Start-up or a Social Internship or Work from Home Internship etc."` \[PDF p. 110\]; `"Course Code : EEC403 ... Number of Credits : 3 ... Internship of 3 to 4 Weeks may be taken up by the student in the summer break between Semester VI and VII. Internship can be done in an industry OR Start-up OR at research laboratories OR centres of excellence in own institute or other institutions outside"` \[PDF p. 122\] |
| **Q17** | Hard | If a college implements all nine recommended modules of the three-week Student Induction Program in Appendix II at their full recommended hour allocations, what is the combined total of hours, and which two modules together account for over 50% of the entire program? | **186 total hours** (22 + 51 + 6 + 10 + 6 + 6 + 30 + 49 + 6). **Module 2** (*Physical Health and Related Activities*, 51 hours) and **Module 8** (*Creative Practices*, 49 hours) together total **100 hours**, accounting for **53.76%** of the entire program. | PDF pp. 150, 151 (printed pp. 149, 150) | `"SIP Module 1: Universal Human Values I (UHV I) 22 hours"` \[PDF p. 150\]; `"SIP Module 2: Physical Health and Related Activities 51 hours ... SIP Module 3: Familiarization of Department/ Branch and Innovation 06 hours ... SIP Module 4: Visit to a Local Area 10 hours ... SIP Module 5: Lectures by Eminent People 06 hours ... SIP Module 6: Proficiency Modules 06 hours ... SIP Module 7: Literature / Literary Activities 30 hours ... SIP Module 8: Creative Practices 49 hours ... SIP Module 9: Extra Curricular Activities 06 hours"` \[PDF p. 151\] |
| **Q18** | Hard | Identify the Semester IV core course dedicated to distributed big-data storage and processing platforms, and list every textbook it shares in common with the Semester V lab course `PC301` (*Programming with Large Datasets Lab*). | The Semester IV course is **`PC210`** (*Architectures for Management of Large Datasets*, 3 credits). It shares **all three textbooks** listed for `PC301`: (1) Michael Minelli, Michelle Chambers, and Ambiga Dhiraj, *Big Data, Big Analytics* (Wiley, 2013); (2) P. J. Sadalage and M. Fowler, *NoSQL Distilled* (Addison-Wesley Professional, 2012); and (3) Tom White, *Hadoop: The Definitive Guide* (3/e, O'Reilly, 2012). | PDF pp. 26, 97, 104 (printed pp. 25, 96, 103) | `"6 PC210 Architectures for Management of Large Datasets 3 3 0 0 3"` \[PDF p. 26\]; `"Text Books: 1. Michael Minelli, Michelle Chambers, and Ambiga Dhiraj, \"Big Data, Big Analytics...\", Wiley, 2013. ... 4. P. J. Sadalage, M. Fowler, \"NoSQL Distilled...\", Addison-Wesley Professional, 2012. 5. Tom White, \"Hadoop: The Definitive Guide\", 3/e, O'Reilly, 2012."` \[PDF p. 97\]; `"Text Books: 1. Michael Minelli, Michelle Chambers, and Ambiga Dhiraj, \"Big Data, Big Analytics...\", Wiley, 2013. 2. P. J. Sadalage, M. Fowler, \"NoSQL Distilled...\", Addison-Wesley Professional, 2012. 3. Tom White, \"Hadoop: The Definitive Guide\", 3/e, O'Reilly, 2012."` \[PDF p. 104\] |
| **Q19** | Hard | Beyond formal credit courses and the 3-week induction, what three recurring industry-engagement activities are mandatory under Section E, and what three-unit campus governance structure (plus student-buddy group size) does Appendix II specify to run ongoing induction, UHV, and club activities? | Section E mandates: (1) **one industrial visit every semester** per branch, (2) a **one-week workshop during the winter break after 5th semester** on professional/industry/entrepreneurial orientation, and (3) **at least one domain-specific industry expert lecture per semester** per branch. Appendix II prescribes a **Student Activity Cell (SAC)** chaired by the Director/Principal/Dean of Student Affairs with three units—**Fostering Unit** (student-managed with 1 faculty mentor across UHV, Health, and Career axes), **SIP Cell** (5 to 7 faculty members + student volunteers), and **UHV Cell** (UHV Convener/Coordinator under Director/Principal)—supported by **1 faculty mentor per \~20 students** and **1 senior student buddy per \~5 students**. | PDF pp. 20, 152, 153, 154 (printed pp. 19, 151, 152, 153) | `"a. It is mandatory to arrange one industrial visit every semester for the students of each branch. b. It is mandatory to conduct a One-week workshop during the winter break after fifth semester on professional/industry/entrepreneurial orientation. c. It is mandatory to organize at least one expert lecture per semester for each branch by inviting resource persons from domain specific industry."` \[PDF p. 20\]; `"associate one faculty mentor to every small groups of about 20 students; and also associate one senior student buddy to an even smaller groups of about 5 students"` \[PDF p. 152\]; `"Student Activity Cell will have three cells or units: Fostering Unit ... SIP Cell ... UHV Cell"` \[PDF p. 153\]; `"Director or Principal or Dean of Student affairs will be the Chairman of Student Activity Cell • SIP Cell (or Induction Unit) ... 5 to 7 faculty members will be the members."` \[PDF p. 154\] |
| **Q20** | Hard | Cross-checking the summary curriculum tables against the detailed course syllabus pages, what internal credit-value contradictions appear for *Mathematics – III* (`BS201`) and *Project – II* (`EEC402`), and what header-versus-sum mismatch appears in the Program Core (`PC`) category table? | 1\. `BS201` (*Mathematics-III*) is listed as **4 credits** (`L:3, T:1, P:0`) in both the BS category table and Semester III table, but as **3 credits** (`L:3, T:0, P:0`) in its detailed syllabus. 2. `EEC402` (*Project-II*) is listed as **7 credits** in both the EEC category table and Semester VIII table, but as **7.5 credits** in its detailed syllabus. 3. The Program Core (`PC`) header states **Credits: 55**, whereas its 16 courses sum to **54** and the table footer prints **54**. | PDF pp. 17, 18, 19, 25, 27, 76, 125 (printed pp. 16, 17, 18, 24, 26, 75, 124) | `"5 BS201 Mathematics-III 3 1 0 III 4 ... PROGRAM CORE COURSES [PC] (i) Number of Program Core Courses: 16 (ii) Credits: 55"` \[PDF p. 17\]; `"Total Credits 54"` \[PDF p. 18\]; `"5 EEC402 Project - II - - - VIII 7"` \[PDF p. 19\]; `"2 BS201 Mathematics – III (Probability and Statistics) 4 3 1 0 4"` \[PDF p. 25\]; `"4 EEC402 Project – II ... 7"` \[PDF p. 27\]; `"Course Code : BS201 ... Number of Credits : 3 (L: 3, T: 0, P: 0)"` \[PDF p. 76\]; `"Course Code : EEC402 Course Title : Project II Number of Credits : 7.5"` \[PDF p. 125\] |
| **Q21** | Unanswerable | What minimum attendance percentage (e.g., 75% or 80%) must a B.Tech AI&DS student maintain in each semester to avoid receiving the `FR` grade? | Not found in the document | None *(Near-miss: PDF p. 21 / printed p. 20)* | **Verification Note (Near-Miss Trap):** Searched all 157 pages for `attendance`, `75%`, `80%`, and `85%`. `Attendance` appears only twice—both on PDF p. 21 (printed p. 20), listing attendance as one factor in internal assessment and defining `FR` as *"Fail due to shortage of attendance requiring, to repeat the course"*—but no numeric attendance percentage cutoff is stated anywhere in the document. |
| **Q22** | Unanswerable | What is the minimum monthly stipend or compensation that host companies or startups are required to pay students during Summer Internship – I (`EEC301`) and Summer Internship – II (`EEC403`)? | Not found in the document | None *(Near-miss: PDF pp. 21, 110, 122)* | **Verification Note (Near-Miss Trap):** Checked all internship guidelines on PDF p. 21 (printed p. 20), PDF p. 110 (printed p. 109, `EEC301`), and PDF p. 122 (printed p. 121, `EEC403`), and searched all 157 pages for `stipend`, `remuneration`, `salary`, `paid internship`, and `unpaid` (all 0 hits). Duration (3–4 weeks), credit weights, venues, and the AICTE Internship Portal are specified, but compensation/stipend rules are absent. |
| **Q23** | Unanswerable | Which exact Python version (e.g., Python 3.8+) and minimum GPU VRAM / NVIDIA CUDA hardware specifications are mandated by AICTE for the Machine Learning (`PC208`) and Applied AI (`PC305`) labs? | Not found in the document | None *(Near-miss: PDF pp. 85, 93, 96, 105)* | **Verification Note (Near-Miss Trap):** Searched all 157 pages for `Python` (6 pages: PDF pp. 85, 93, 95, 97, 103, 105), `GPU` (1 mention on PDF p. 96 / printed p. 95: *"How GPUs are used in Deep Learning Networks"*), `CUDA`, `VRAM`, `NVIDIA`, and version numbers (`Python 3`, `TensorFlow 2`, `PyTorch`). No software version or GPU hardware/VRAM requirement is prescribed anywhere. |
| **Q24** | Unanswerable | What are the maximum annual tuition fees and hostel accommodation charges prescribed by AICTE for engineering colleges offering this B.Tech CSE (AI&DS) curriculum? | Not found in the document | None *(Near-miss: PDF pp. 150, 152)* | **Verification Note (Near-Miss Trap):** Searched all 157 pages for `fee`/`fees` (0 hits), `tuition` (0 hits; only matched inside `intuition` on PDF p. 94), and `hostel` (only 2 passing mentions in Appendix II SIP—*"Hostel life"* on PDF p. 150 and *"hostellers and day scholars"* on PDF p. 152). Tuition and hostel fee caps/structures are absent from the document. |
| **Q25** | Unanswerable | How do the letter grades (`AA/A+` through `DD/D`) convert to numeric 10-point Grade Points for calculating SGPA/CGPA, and what minimum CGPA is required to graduate with the B.Tech (AI&DS) degree? | Not found in the document | None *(Near-miss: PDF p. 21 / printed p. 20)* | **Verification Note (Near-Miss Trap):** Checked Section G (*Mapping of Marks to Grades*) on PDF p. 21 (printed p. 20) and searched all 157 pages for `CGPA`, `SGPA`, `grade point`, `credit point`, and `10-point` (all 0 hits). While the document maps 100-mark ranges to letter grades and sets a 40% course pass cutoff, it never defines numeric grade points or a minimum graduation CGPA. |

---

## Machine-Readable JSON Benchmark

```json
[
  {
    "id": "Q1",
    "category": "Easy",
    "question": "What is the total number of credits proposed for the four-year B.Tech/B.E. in CSE (AI&DS), and how many credits is 1 hour of Practical (P) per week worth?",
    "gold_answer": "163 total credits; 1 hour of Practical (P) per week is worth 0.5 credit (2 hours Practical per week = 1 credit).",
    "pdf_pages": [
      "PDF p. 15 (printed p. 14)"
    ],
    "evidence_quote": "1 Hr. Practical (P) per week 0.5 Credit ... the total number of credits proposed for the four-year B. Tech/B.E. in Computer Science and Engineering (Artificial Intelligence and Data Science (AIDS)) is kept as 163."
  },
  {
    "id": "Q2",
    "category": "Easy",
    "question": "Who are the two members of the Committee for Model Curriculum, and what are their designations and organizations?",
    "gold_answer": "1. Prof. Rajat Moona (Director, IIT Bhilai); 2. Prof. Uday B. Desai (Director, IIT Hyderabad).",
    "pdf_pages": [
      "PDF p. 9 (printed p. 8)"
    ],
    "evidence_quote": "Committee for Model Curriculum ... 1 Prof. Rajat Moona Director, IIT Bhilai 2 Prof. Uday B. Desai Director, IIT Hyderabad"
  },
  {
    "id": "Q3",
    "category": "Easy",
    "question": "What does the course code prefix 'EEC' stand for, and what does the hundred's-place digit in the three-digit course number suffix indicate?",
    "gold_answer": "EEC stands for Employment Enhancement Courses (Project/Summer Internship/Seminar). The digit at the hundred's place signifies the year in which the course is offered (e.g., 101/102 for first year, 201/202 for second year, 301/302 for third year).",
    "pdf_pages": [
      "PDF p. 16 (printed p. 15)"
    ],
    "evidence_quote": "EEC Employment Enhancement Courses (Project/ Summer Internship / Seminar) ... Digit at hundred’s place signifies the year in which course is offered. e.g. 101, 102 … etc. for first year."
  },
  {
    "id": "Q4",
    "category": "Easy",
    "question": "What are the three mandatory non-credit Audit Courses (AU) listed in the curriculum, along with their course codes and semesters?",
    "gold_answer": "1. AU101 – Sports and Yoga (Semester I, 0 credits); 2. AU202 – Environmental Science (Semester IV, 0 credits); 3. AU301 – Indian Constitution (Semester V, 0 credits).",
    "pdf_pages": [
      "PDF p. 20 (printed p. 19)"
    ],
    "evidence_quote": "AUDIT COURSES [AU] Note: These are mandatory non-credit courses. ... 1 AU101 Sports and Yoga 3 0 0 I 0 2 AU202 Environmental Science 3 0 0 IV 0 3 AU301 Indian Constitution 3 0 0 V 0"
  },
  {
    "id": "Q5",
    "category": "Easy",
    "question": "In the suggestive Marks-to-Grades mapping table, which grade corresponds to the 46–50 marks range, and what does the 'FR' grade signify?",
    "gold_answer": "46–50 marks maps to grade CD/C. 'FR' signifies Fail due to shortage of attendance, requiring the student to repeat the course.",
    "pdf_pages": [
      "PDF p. 21 (printed p. 20)"
    ],
    "evidence_quote": "46-50 CD/C ... FR (Fail due to shortage of attendance requiring, to repeat the course)"
  },
  {
    "id": "Q6",
    "category": "Easy",
    "question": "What is the course code and credit breakdown (L:T:P) of 'Lab on Software Tools and Techniques', and what minimum code size is specified for its three-lab project?",
    "gold_answer": "Course code PC209; 2.5 credits (L: 1, T: 0, P: 3); the three-lab project requires building a project worth at least 5000 lines.",
    "pdf_pages": [
      "PDF p. 85 (printed p. 84)"
    ],
    "evidence_quote": "Course Code : PC209 Course Title : Lab on Software Tools and Techniques Number of Credits : 2.5 (L: 1, T: 0, P: 3) ... A project worth three labs to build at least 5000 line worth project using the tools covered in this course."
  },
  {
    "id": "Q7",
    "category": "Easy",
    "question": "Which two textbooks (authors, titles, publishers, and years) are prescribed for the Program Core course 'Machine Learning' (PC208)?",
    "gold_answer": "1. Kevin Murphy, 'Machine Learning: A Probabilistic Perspective', MIT Press, 2012; 2. Jeeva Jose, 'Introduction to Machine Learning', Khanna Book Publishing Company, 2020.",
    "pdf_pages": [
      "PDF p. 96 (printed p. 95)"
    ],
    "evidence_quote": "Text Books: 1. Kevin Murphy, Machine Learning: A Probabilistic Perspective, MIT Press, 2012. 2. Jeeva Jose, Introduction to Machine Learning, Khanna Book Publishing Company, 2020"
  },
  {
    "id": "Q8",
    "category": "Easy",
    "question": "In 'Entrepreneurship and Startups' (HS301), who are the listed authors of 'The Startup Owner’s Manual' and 'The Innovator’s Dilemma'?",
    "gold_answer": "'The Startup Owner’s Manual' is authored by Steve Blank and Bob Dorf; 'The Innovator’s Dilemma' is authored by Clayton M. Christensen.",
    "pdf_pages": [
      "PDF p. 108 (printed p. 107)"
    ],
    "evidence_quote": "The Startup Owner’s Manual: The Step-by-Step Guide for Building a Great Company Steve Blank and Bob Dorf ... The Innovator’s Dilemma: The Revolutionary Book That Will Change the Way You Do Business Clayton M. Christensen"
  },
  {
    "id": "Q9",
    "category": "Easy",
    "question": "What are the NPTEL ID, course name, instructors, and host institute for the alternative NPTEL/SWAYAM course mapped to 'Indian Constitution' (AU301)?",
    "gold_answer": "NPTEL ID: 12910600; Course Name: 'CONSTITUTION OF INDIA AND ENVIRONMENTAL GOVERNANCE: ADMINISTRATIVE AND ADJUDICATORY PROCESS'; Instructors: Prof. Sairam Bhat and Prof. M. K. Ramesh; Host Institute: National Law School of India University.",
    "pdf_pages": [
      "PDF p. 109 (printed p. 108)"
    ],
    "evidence_quote": "1 12910600 CONSTITUTION OF INDIA AND ENVIRONMENTAL GOVERNANCE: ADMINISTRATIVE AND ADJUDICATORY PROCESS PROF. SAIRAM BHAT, PROF. M. K. RAMESH NATIONAL LAW SCHOOL OF INDIA UNIVERSITY"
  },
  {
    "id": "Q10",
    "category": "Easy",
    "question": "Under the Student Induction Program (SIP) Faculty Development guidelines, what faculty-to-student ratio must institutions maintain for UHV Faculty (Mentors), and what training is required as basic preparation?",
    "gold_answer": "A ratio of 1:20 (1 faculty member per 20 newly admitted students), with basic preparation being participation in an 8-day FDP-SI (UHV).",
    "pdf_pages": [
      "PDF p. 153 (printed p. 152)"
    ],
    "evidence_quote": "UHV Faculty (Mentors): Every institution is expected to prepare UHV Faculty in the ratio of 1:20 (1 faculty per 20 newly admitted students). Faculty from every teaching department are to be prepared. The basic preparation is participation in an 8-day FDP-SI (UHV)."
  },
  {
    "id": "Q11",
    "category": "Hard",
    "question": "By summing the semester-wise credit totals for each academic year (Year 1 = Sem I+II, Year 2 = Sem III+IV, Year 3 = Sem V+VI, Year 4 = Sem VII+VIII), which year carries the heaviest credit load, and what is the exact credit total of each year?",
    "gold_answer": "Year 2 carries the highest credit load with 48 credits. Year-wise totals: Year 1 = 42.0 (18.5 + 23.5); Year 2 = 48.0 (27.5 + 20.5); Year 3 = 39.0 (22 + 17); Year 4 = 34.0 (18 + 16), summing to 163 credits.",
    "pdf_pages": [
      "PDF p. 25 (printed p. 24)",
      "PDF p. 26 (printed p. 25)",
      "PDF p. 27 (printed p. 26)"
    ],
    "evidence_quote": "SEMESTER I ... TOTAL ... 18.5; SEMESTER II ... TOTAL ... 23.5; SEMESTER III ... TOTAL ... 27.5 [PDF p. 25]; SEMESTER IV ... TOTAL ... 20.5; SEMESTER V ... TOTAL ... 22 [PDF p. 26]; SEMESTER VI ... TOTAL ... 17; SEMESTER VII ... TOTAL ... 18; SEMESTER VIII ... TOTAL ... 16 [PDF p. 27]"
  },
  {
    "id": "Q12",
    "category": "Hard",
    "question": "How do the standard internal-versus-final exam weightages for lecture-based and laboratory-based courses invert each other, and which two individual humanities courses explicitly specify custom assessment splits that depart from the standard theory ratio?",
    "gold_answer": "Standard Theory uses 40% Internal / 60% End Semester Exam, whereas Practical courses invert this to 60% Internal / 40% End Semester Exam (both requiring at least 40% individually in each component to pass). The two custom exceptions are: (1) Universal Human Values-II (UHV-II / HSMC H-102) with a 50/50 split (10 faculty mentor + 10 self + 10 peer + 20 project/activities = 50 internal; 50 Semester End Exam; 40% overall pass); and (2) Engineering Economics (HS202) with Continuous Assessment (C.A.) 25 and End Semester Assessment (E.S.A.) 75.",
    "pdf_pages": [
      "PDF p. 21 (printed p. 20)",
      "PDF p. 72 (printed p. 71)",
      "PDF p. 98 (printed p. 97)"
    ],
    "evidence_quote": "For Theory Courses: (The weightage of Internal assessment is 40% and for End Semester Exam is 60%) ... For Practical Courses: (The weightage of Internal assessment is 60% and for End Semester Exam is 40%) [PDF p. 21]; Assessment by faculty mentor: 10 marks Self-assessment: 10 marks Assessment by peers: 10 marks Socially relevant project/Group Activities/Assignments: 20 marks Semester End Examination: 50 marks The overall pass percentage is 40%. [PDF p. 72]; Course Code : HS202 Course Title : Engineering Economics ... Continuous Assessment (C.A.) : 25 End Semester Assessment (E.S.A.) : 75 [PDF p. 98]"
  },
  {
    "id": "Q13",
    "category": "Hard",
    "question": "Compare the mandatory subject-pool restrictions on final-year Professional Electives in Semester VII versus Semester VIII across both the Semester-Wise Structure table and the detailed semester syllabi. What inconsistency exists for Semester VIII?",
    "gold_answer": "In Semester VII, both the overview table and detailed syllabus mandate that PE-III be chosen from {Computer Vision and Image Processing / NLP / Speech Processing} and PE-IV from {Genetic Algorithms / Hidden Markov Models / Artificial Neural Networks / Support Vector Machines}. For Semester VIII, however, the overview table lists PE-V and PE-VI without any topic restrictions, whereas the detailed Semester VIII syllabus imposes the exact same two subject-pool restrictions on PE-V and PE-VI.",
    "pdf_pages": [
      "PDF p. 27 (printed p. 26)",
      "PDF p. 121 (printed p. 120)",
      "PDF p. 125 (printed p. 124)"
    ],
    "evidence_quote": "SEMESTER VII ... Professional Elective –III (At least one out of Computer Vision and Image Processing/NLP/Speech Processing) ... Professional Elective – IV (At least of out of GA/HMM/ANN/SVM) ... SEMESTER VIII ... 1 XXNNN Professional Elective – V ... 2 XXNNN Professional Elective - VI [PDF p. 27]; Professional Elective III ... This professional elective should be one out of Computer Vision and Image processing / Natural Language Processing / Speech Processing. ... Professional Elective IV ... one out of Genetic Algorithms / Hidden Markov Models / Artificial Neural Networks / Support Vector Machines. [PDF p. 121]; SEMESTER VIII ... Professional Elective V ... Note: This professional elective should be one out of Computer Vision and Image processing / Natural Language Processing / Speech processing. ... Professional Elective VI ... Note: This professional elective should be one out of Genetic Algorithms / Hidden Marcov Models / Artificial Neural Networks / Support Vector Machines. [PDF p. 125]"
  },
  {
    "id": "Q14",
    "category": "Hard",
    "question": "Across all branch-specific and cross-disciplinary elective slots combined, how many total elective courses and credits must a student complete, what percentage of the 163-credit degree is this, and what eligibility rule governs cross-disciplinary elective selection?",
    "gold_answer": "11 elective courses totaling 33 credits (6 Professional Electives = 18 credits + 5 Open Electives = 15 credits), which is 20.25% of the 163-credit degree. For Open Electives, a student can choose any institute-wide course offered in programs other than CSE (AI&DS), provided the course matches the student's academic year level (e.g., OE-I in 5th semester / 3rd year must be a 3rd-year-level course from another department).",
    "pdf_pages": [
      "PDF p. 15 (printed p. 14)",
      "PDF p. 18 (printed p. 17)",
      "PDF p. 19 (printed p. 18)"
    ],
    "evidence_quote": "Professional Elective Courses (Branch specific) 18 ... Open Elective Courses (Cross Discipline Subjects) 15 ... TOTAL 163* [PDF p. 15]; Number of Professional Elective Courses: 6 (ii) Credits: 18 [PDF p. 18]; For these course the student can take any institute wide courses being offered in programs other than Computer Science and Engineering (AI&DS). In addition, the open elective courses are to be of the level as suitable for the level of the student. ... (i) Number of Open Elective Courses: 5 (ii) Credits: 15 [PDF p. 19]"
  },
  {
    "id": "Q15",
    "category": "Hard",
    "question": "Which Semester V core courses carry 4.5 credits in the semester structure table, and what specific hardware kits/languages or four practical AI problem domains are prescribed in their respective lab syllabi later in the PDF?",
    "gold_answer": "PC303 (Introduction to IoT and Embedded Computing, L:3 T:0 P:3) and PC305 (Applied AI, L:3 T:0 P:3). PC303 labs prescribe Raspberry Pi and Arduino kits using Python, Advanced C/Embedded C, and Arduino Programming IDE (covering home automation, smart city, environment, and agriculture use cases). PC305 labs prescribe 8 practicals (4 build + 4 accuracy-tuning pairs) across four domains: speech recognition, graph clustering/communities, image classification, and document sentiment analysis.",
    "pdf_pages": [
      "PDF p. 26 (printed p. 25)",
      "PDF p. 105 (printed p. 104)",
      "PDF p. 106 (printed p. 105)"
    ],
    "evidence_quote": "SEMESTER V ... 2 PC303 Introduction to IoT and Embedded Computing 6 3 0 3 4.5 3 PC305 Applied AI 6 3 0 3 4.5 [PDF p. 26]; IoT Labs using Raspberry Pi and Arduino: Introduction to Raspberry Pi and Arduino Kits, Programming Raspberry Pi with Python, Arduino Programming IDE ... Programming with Advanced C / Embedded C / Python [PDF p. 105]; 1. Acquire, clean and pre-process a speech recognition dataset ... 3. Acquire, clean and pre-process a graph dataset ... 5. Acquire, clean and pre-process an image dataset(s) ... 7. Acquire, clean and pre-process document dataset, compute features and develop models for sentiment analysis [PDF p. 106]"
  },
  {
    "id": "Q16",
    "category": "Hard",
    "question": "Contrast the curriculum's two mandatory summer industry-exposure courses (EEC301 and EEC403) across semester offered, credit weight, duration, summer break window, and permitted hosting venues.",
    "gold_answer": "Both last 3 to 4 weeks and reference the AICTE Internship Policy and Portal (www.internship.aicte-india.org), but differ in scale and venue scope: EEC301 (Summer Internship – I) is offered in Semester V for 1.5 credits (done between Sem IV and V) in an AI/DS industry, Start-up, Social Internship, or Work from Home Internship; EEC403 (Summer Internship – II) is offered in Semester VII for 3 credits (done between Sem VI and VII) in an industry, Start-up, research laboratory, or centre of excellence (in one's own institute or external institutions), preferably in AI & DS.",
    "pdf_pages": [
      "PDF p. 19 (printed p. 18)",
      "PDF p. 110 (printed p. 109)",
      "PDF p. 122 (printed p. 121)"
    ],
    "evidence_quote": "2 EEC301 Summer Internship - I ... V 1.5 ... 4 EEC403 Summer Internship - II ... VII 3 [PDF p. 19]; Course Code : EEC301 ... Number of Credits : 1.5 ... Internship of 3 to 4 Weeks to be performed by student in the summer break between Semester IV and V. Internship can be done preferably in an Artificial Intelligence or Data Science related industry or in a Start-up or a Social Internship or Work from Home Internship etc. [PDF p. 110]; Course Code : EEC403 ... Number of Credits : 3 ... Internship of 3 to 4 Weeks may be taken up by the student in the summer break between Semester VI and VII. Internship can be done in an industry OR Start-up OR at research laboratories OR centres of excellence in own institute or other institutions outside [PDF p. 122]"
  },
  {
    "id": "Q17",
    "category": "Hard",
    "question": "If a college implements all nine recommended modules of the three-week Student Induction Program in Appendix II at their full recommended hour allocations, what is the combined total of hours, and which two modules together account for over 50% of the entire program?",
    "gold_answer": "Total = 186 hours (22 + 51 + 6 + 10 + 6 + 6 + 30 + 49 + 6). Module 2 (Physical Health and Related Activities, 51 hours) and Module 8 (Creative Practices, 49 hours) together total 100 hours, accounting for 53.76% of the entire program.",
    "pdf_pages": [
      "PDF p. 150 (printed p. 149)",
      "PDF p. 151 (printed p. 150)"
    ],
    "evidence_quote": "SIP Module 1: Universal Human Values I (UHV I) 22 hours [PDF p. 150]; SIP Module 2: Physical Health and Related Activities 51 hours ... SIP Module 3: Familiarization of Department/ Branch and Innovation 06 hours ... SIP Module 4: Visit to a Local Area 10 hours ... SIP Module 5: Lectures by Eminent People 06 hours ... SIP Module 6: Proficiency Modules 06 hours ... SIP Module 7: Literature / Literary Activities 30 hours ... SIP Module 8: Creative Practices 49 hours ... SIP Module 9: Extra Curricular Activities 06 hours [PDF p. 151]"
  },
  {
    "id": "Q18",
    "category": "Hard",
    "question": "Identify the Semester IV core course dedicated to distributed big-data storage and processing platforms, and list every textbook it shares in common with the Semester V lab course PC301 ('Programming with Large Datasets Lab').",
    "gold_answer": "The Semester IV course is PC210 ('Architectures for Management of Large Datasets', 3 credits). It shares all three textbooks listed for PC301: (1) Michael Minelli, Michelle Chambers, and Ambiga Dhiraj, 'Big Data, Big Analytics' (Wiley, 2013); (2) P. J. Sadalage and M. Fowler, 'NoSQL Distilled' (Addison-Wesley Professional, 2012); and (3) Tom White, 'Hadoop: The Definitive Guide' (3/e, O'Reilly, 2012).",
    "pdf_pages": [
      "PDF p. 26 (printed p. 25)",
      "PDF p. 97 (printed p. 96)",
      "PDF p. 104 (printed p. 103)"
    ],
    "evidence_quote": "6 PC210 Architectures for Management of Large Datasets 3 3 0 0 3 [PDF p. 26]; Text Books: 1. Michael Minelli, Michelle Chambers, and Ambiga Dhiraj, \"Big Data, Big Analytics: Emerging Business Intelligence and Analytic Trends for Today's Businesses\", Wiley, 2013. ... 4. P. J. Sadalage, M. Fowler, \"NoSQL Distilled: A Brief Guide to the Emerging World of Polyglot Persistence\", Addison-Wesley Professional, 2012. 5. Tom White, \"Hadoop: The Definitive Guide\", 3/e, O'Reilly, 2012. [PDF p. 97]; Text Books: 1. Michael Minelli, Michelle Chambers, and Ambiga Dhiraj, \"Big Data, Big Analytics: ...\", Wiley, 2013. 2. P. J. Sadalage, M. Fowler, \"NoSQL Distilled: ...\", Addison-Wesley Professional, 2012. 3. Tom White, \"Hadoop: The Definitive Guide\", 3/e, O'Reilly, 2012. [PDF p. 104]"
  },
  {
    "id": "Q19",
    "category": "Hard",
    "question": "Beyond formal credit courses and the 3-week induction, what three recurring industry-engagement activities are mandatory under Section E, and what three-unit campus governance structure (plus student-buddy group size) does Appendix II specify to run ongoing induction, UHV, and club activities?",
    "gold_answer": "Section E mandates: (1) one industrial visit every semester per branch, (2) a one-week workshop during the winter break after 5th semester on professional/industry/entrepreneurial orientation, and (3) at least one domain-specific industry expert lecture per semester per branch. Appendix II prescribes a Student Activity Cell (SAC) chaired by the Director/Principal/Dean of Student Affairs with three units—Fostering Unit (student-managed with 1 faculty mentor across UHV, Health, and Career axes), SIP Cell (5 to 7 faculty members + student volunteers), and UHV Cell (UHV Convener/Coordinator under Director/Principal)—supported by 1 faculty mentor per ~20 students and 1 senior student buddy per ~5 students.",
    "pdf_pages": [
      "PDF p. 20 (printed p. 19)",
      "PDF p. 152 (printed p. 151)",
      "PDF p. 153 (printed p. 152)",
      "PDF p. 154 (printed p. 153)"
    ],
    "evidence_quote": "a. It is mandatory to arrange one industrial visit every semester for the students of each branch. b. It is mandatory to conduct a One-week workshop during the winter break after fifth semester on professional/industry/entrepreneurial orientation. c. It is mandatory to organize at least one expert lecture per semester for each branch by inviting resource persons from domain specific industry. [PDF p. 20]; associate one faculty mentor to every small groups of about 20 students; and also associate one senior student buddy to an even smaller groups of about 5 students [PDF p. 152]; Student Activity Cell will have three cells or units: Fostering Unit ... SIP Cell ... UHV Cell [PDF p. 153]; Director or Principal or Dean of Student affairs will be the Chairman of Student Activity Cell • SIP Cell (or Induction Unit) ... 5 to 7 faculty members will be the members. [PDF p. 154]"
  },
  {
    "id": "Q20",
    "category": "Hard",
    "question": "Cross-checking the summary curriculum tables against the detailed course syllabus pages, what internal credit-value contradictions appear for 'Mathematics – III' (BS201) and 'Project – II' (EEC402), and what header-versus-sum mismatch appears in the Program Core (PC) category table?",
    "gold_answer": "1. BS201 (Mathematics-III) is listed as 4 credits (L:3, T:1, P:0) in both the BS category table and Semester III table, but as 3 credits (L:3, T:0, P:0) in its detailed syllabus. 2. EEC402 (Project-II) is listed as 7 credits in both the EEC category table and Semester VIII table, but as 7.5 credits in its detailed syllabus. 3. The Program Core (PC) heading says 'Credits: 55', whereas its 16 courses sum to 54 and the table total prints 54.",
    "pdf_pages": [
      "PDF p. 17 (printed p. 16)",
      "PDF p. 18 (printed p. 17)",
      "PDF p. 19 (printed p. 18)",
      "PDF p. 25 (printed p. 24)",
      "PDF p. 27 (printed p. 26)",
      "PDF p. 76 (printed p. 75)",
      "PDF p. 125 (printed p. 124)"
    ],
    "evidence_quote": "5 BS201 Mathematics-III 3 1 0 III 4 ... PROGRAM CORE COURSES [PC] (i) Number of Program Core Courses: 16 (ii) Credits: 55 [PDF p. 17]; Total Credits 54 [PDF p. 18]; 5 EEC402 Project - II - - - VIII 7 [PDF p. 19]; 2 BS201 Mathematics – III (Probability and Statistics) 4 3 1 0 4 [PDF p. 25]; 4 EEC402 Project – II ... 7 [PDF p. 27]; Course Code : BS201 ... Number of Credits : 3 (L: 3, T: 0, P: 0) [PDF p. 76]; Course Code : EEC402 Course Title : Project II Number of Credits : 7.5 [PDF p. 125]"
  },
  {
    "id": "Q21",
    "category": "Unanswerable",
    "question": "What minimum attendance percentage (e.g., 75% or 80%) must a B.Tech AI&DS student maintain in each semester to avoid receiving the 'FR' grade?",
    "gold_answer": "Not found in the document",
    "pdf_pages": [],
    "evidence_quote": "Verification Note (Near-Miss Trap): Searched all 157 pages for 'attendance', '75%', '80%', and '85%'. 'Attendance' appears only twice—both on PDF p. 21 (printed p. 20), listing attendance as one factor in internal assessment and defining 'FR' as 'Fail due to shortage of attendance requiring, to repeat the course'—but no numeric attendance percentage cutoff is stated anywhere in the document."
  },
  {
    "id": "Q22",
    "category": "Unanswerable",
    "question": "What is the minimum monthly stipend or compensation that host companies or startups are required to pay students during Summer Internship – I (EEC301) and Summer Internship – II (EEC403)?",
    "gold_answer": "Not found in the document",
    "pdf_pages": [],
    "evidence_quote": "Verification Note (Near-Miss Trap): Checked all internship guidelines on PDF p. 21 (printed p. 20), PDF p. 110 (printed p. 109, EEC301), and PDF p. 122 (printed p. 121, EEC403), and searched the full PDF for 'stipend', 'remuneration', 'salary', 'paid internship', and 'unpaid'. While duration (3–4 weeks), credit values, venues, and the AICTE Internship Portal are specified, stipend or compensation amounts are completely absent."
  },
  {
    "id": "Q23",
    "category": "Unanswerable",
    "question": "Which exact Python version (e.g., Python 3.8+) and minimum GPU VRAM / NVIDIA CUDA hardware specifications are mandated by AICTE for the Machine Learning (PC208) and Applied AI (PC305) labs?",
    "gold_answer": "Not found in the document",
    "pdf_pages": [],
    "evidence_quote": "Verification Note (Near-Miss Trap): Searched all 157 pages for 'Python' (6 pages: PDF pp. 85, 93, 95, 97, 103, 105), 'GPU' (1 mention on PDF p. 96 / printed p. 95: 'How GPUs are used in Deep Learning Networks'), 'CUDA', 'VRAM', 'NVIDIA', and version numbers ('Python 3', 'TensorFlow 2', 'PyTorch'). Although Python, PyTorch, TensorFlow, and GPU concepts appear in course syllabi, no minimum Python version or GPU hardware/VRAM specification is stated."
  },
  {
    "id": "Q24",
    "category": "Unanswerable",
    "question": "What are the maximum annual tuition fees and hostel accommodation charges prescribed by AICTE for engineering colleges offering this B.Tech CSE (AI&DS) curriculum?",
    "gold_answer": "Not found in the document",
    "pdf_pages": [],
    "evidence_quote": "Verification Note (Near-Miss Trap): Searched all 157 pages for 'fee'/'fees' (0 hits), 'tuition' (0 hits; only matched inside 'intuition' on PDF p. 94), and 'hostel' (only 2 passing mentions in Appendix II SIP—'Hostel life' on PDF p. 150 and 'hostellers and day scholars' on PDF p. 152). Tuition fees and hostel fee structures are not included anywhere in this curriculum document."
  },
  {
    "id": "Q25",
    "category": "Unanswerable",
    "question": "How do the letter grades (AA/A+ through DD/D) convert to numeric 10-point Grade Points for calculating SGPA/CGPA, and what minimum CGPA is required to graduate with the B.Tech (AI&DS) degree?",
    "gold_answer": "Not found in the document",
    "pdf_pages": [],
    "evidence_quote": "Verification Note (Near-Miss Trap): Checked Section G ('Mapping of Marks to Grades') on PDF p. 21 (printed p. 20) and searched all 157 pages for 'CGPA', 'SGPA', 'grade point', 'credit point', and '10-point' (all 0 hits). While the document maps 100-mark ranges to letter grades (AA/A+ to FF/F and FR) and sets a 40% course pass cutoff, it never specifies numeric grade points or a minimum CGPA for degree award."
  }
]
```