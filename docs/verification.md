# Verification register

Every rate, cap and rule the model relies on, where it comes from and how far it has been
checked. Checked on **16 and 17 September 2026**; Germany and Spain on **23 October 2026**; the German and Spanish pay-gap costs (W15) on **6 November 2026**; the 2027 ceilings (W05b, W22b) on **2 December 2026**; the payroll calendar (W37-W45) and the 2027 rates (W46-W50) on **3 December 2026**. None of this is payroll or tax advice: a real
budget takes its rates from the payroll provider.

**Status key**

- **Primary** - read in the official text or on the issuing body's own site.
- **Sources agree** - two or more independent secondary sources say the same.
- **Recomputed** - reproduced from the source data in this session.
- **To verify** - found only in secondary sources, or the official text could not be opened from here.
- **Illustrative** - a stated assumption, not a fact. Replace it with the company's own figure.

## Italy

| # | Rule used in the model | Value | Source | Status |
|---|---|---|---|---|
| W01 | Employer share of the INPS pension contribution (IVS) for private-sector employees | 23.81% of the 33% total | [INPS contribution rates](https://www.inps.it/it/it/inps-comunica/diritti-e-obblighi-in-materia-di-sicurezza-sociale-nell-unione-e/per-le-imprese/aliquote-contributive.html); [CentroFiscale, 2026](https://centrofiscale.com/contributi-inps-busta-paga-2026/); [EPCloud](https://epcloud.it/contributo-ivs-in-busta-paga-guida-completa-al-calcolo) | Sources agree |
| W02 | Other INPS contributions and the INAIL premium | 6.0% of gross pay | They depend on the INPS classification of the company and on its INAIL risk rate | Illustrative |
| W03 | TFR accrues each year at annual pay divided by 13.5 | base pay / 13.5 | [Civil Code art. 2120, Gazzetta Ufficiale](https://www.gazzettaufficiale.it/atto/serie_generale/caricaArticolo?art.progressivo=0&art.idArticolo=2120&art.versione=5&art.codiceRedazionale=042U0262&art.dataPubblicazioneGazzetta=1942-04-04&art.idGruppo=267&art.idSottoArticolo1=10&art.idSottoArticolo=1&art.flagTipoArticolo=2) | Primary |

Art. 2120 counts every non-occasional pay element unless the collective agreement says otherwise.
The model applies the divisor to base pay only and ignores the annual
revaluation of the TFR fund (see [method](method.md#simplifications)).

## Poland (2026)

| # | Rule used in the model | Value | Source | Status |
|---|---|---|---|---|
| W04 | Employer pension (emerytalne) and disability (rentowe) contributions | 9.76% and 6.50% | [biznes.gov.pl](https://www.biznes.gov.pl/pl/portal/00274); [Poradnik Przedsiębiorcy](https://poradnikprzedsiebiorcy.pl/-skladki-zus-za-pracownikow-stopy-procentowe-i-zrodla-ich-finansowania) | Sources agree |
| W05 | Annual cap on the pension and disability contribution base: 30 times the projected average wage of 9,420 PLN | 282,600 PLN | Notice of the Minister of Family, Labour and Social Policy of 19 November 2025, as quoted by [e-prawapracownika.pl](https://e-prawapracownika.pl/10145/ograniczenie-podstawy-wymiaru-skladek-na-ubezpieczenia-spoleczne-w-2026-roku/) and [Poradnik Przedsiębiorcy](https://poradnikprzedsiebiorcy.pl/-roczne-ograniczenie-podstawy-wymiaru-skladek-na-ubezpieczenia-emerytalne-i-rentowe) | Sources agree |
| W05b | The same cap for 2027, 30 times the projected average wage of 10,033 PLN: published, not yet applied (cfo_memo section 11 states its effect) | 300,990 PLN | [Monitor Polski 2026 poz. 1098](https://eli.gov.pl/api/acts/MP/2026/1098/text/I/M20261098.pdf), notice of 3 November 2026, read 2 December 2026 | Primary |
| W06 | Accident contribution (wypadkowe): 1.67% is the reference rate; a payer with ten or more insured people has its own risk-based rate | 1.67% | [biznes.gov.pl](https://www.biznes.gov.pl/pl/portal/00274); [Symfonia, 2026](https://symfonia.pl/blog/firmy/male-firmy/skladki-zus-w-2026-r-dla-przedsiebiorcow-ile-wyniosa/) | Sources agree; the rate for this employer is illustrative |
| W07 | Labour Fund (Fundusz Pracy), not subject to the annual cap (art. 19(1), act on employment promotion) | 2.45% | [SD Worx](https://www.sdworx.pl/pl-pl/blog/place-benefity/fundusz-pracy); [PIT.pl](https://www.pit.pl/skladka-fundusz-pracy/) | Sources agree |
| W08 | Guaranteed Employee Benefits Fund (FGŚP), not subject to the annual cap (art. 29(1), act on the protection of employee claims) | 0.10% | [ZUS](https://www.zus.pl/en/pracujacy/fundusze-pozaubezpieczeniowe/fgsp); [Poradnik Przedsiębiorcy](https://poradnikprzedsiebiorcy.pl/-oplacanie-skladki-na-fgsp-aktualne-zasady) | Sources agree |
| W09 | PPK basic employer contribution; the 30-times cap does not apply to PPK payments | 1.5% | [mojeppk.pl, official PPK portal](https://www.mojeppk.pl/aktualnosci/limit-30-krotnosci-nie-dotyczy-wplat-ppk-1123.html) | Primary |
| W10 | Share of pay covered by PPK participants | 50% | Participation varies by employer | Illustrative |
| W11 | Monthly minimum wage from 1 January 2026 (Council of Ministers regulation of 11 September 2025) | 4,806 PLN | [Rzecznik MŚP](https://rzecznikmsp.gov.pl/placa-minimalna-wzrosnie-w-2026-r/); [Kadry w pigułce](https://kadrywpigulce.pl/minimalne-wynagrodzenie-2026-co-musi-wiedziec-kazdy-pracodawca-i-pracownik/) | Sources agree |
| W12 | Euro reference rate, monthly average for June 2026 | 4.2568 PLN per euro | [ECB Data Portal, series EXR.M.PLN.EUR.SP00.A](https://data.ecb.europa.eu/data/datasets/EXR/EXR.M.PLN.EUR.SP00.A) | Primary |

The model checks W11 on the Reconciliation sheet: no Polish full-time salary may fall below it.

## Germany (2026)

These rules price the Munich entity, and an employer's own staff in the
[People budget tool](https://d0m3n1c0x.github.io/workforce-cost-model/simulator/).

| # | Rule used | Value | Source | Status |
|---|---|---|---|---|
| W22 | Contribution ceilings 2026: pension and unemployment; health and long-term care (Sozialversicherungsrechengrößen-Verordnung 2026, cabinet 8 October 2025, Bundesrat 21 November 2025) | €101,400 and €69,750 a year (€8,450 and €5,812.50 a month) | [Bundesregierung](https://www.bundesregierung.de/breg-de/aktuelles/beitragsbemessungsgrenzen-2386514); [Deutsche Rentenversicherung](https://www.deutsche-rentenversicherung.de/DRV/DE/Ueber-uns-und-Presse/Presse/Meldungen/2025/250910-sv-rechengroessen-vo-2026.html) | Primary |
| W22b | Contribution ceilings 2027 (Sozialversicherungsrechengrößen-Verordnung 2027, cabinet 7 October 2026, Bundesrat consented): published, not yet applied (cfo_memo section 11 states their effect) | €106,200 and €76,500 a year (€8,850 and €6,375 a month) | [Bundesrat Drucksache 576/26](https://dserver.bundestag.de/brd/2026/0576-26.pdf), § 3 and § 4(1), read 2 December 2026 | Primary |
| W23 | Employer shares: pension 9.3% (of 18.6%), unemployment 1.3% (of 2.6%), health 7.3% (of 14.6%), long-term care 1.8% (of 3.6%; Saxony differs) | as stated | [Techniker Krankenkasse, rates 2026](https://www.tk.de/firmenkunden/versicherung/beitraege-faq/beitragssaetze/aktuelle-beitragssaetze-in-der-sozialversicherung-2031554) | Primary (statutory insurer) |
| W24 | Average additional health contribution 2026, set by the Ministry of Health; half is paid by the employer. Each insurer sets its own | 2.9% (employer 1.45%) | [Techniker Krankenkasse](https://www.tk.de/firmenkunden/versicherung/beitraege-faq/beitragssaetze/aktuelle-beitragssaetze-in-der-sozialversicherung-2031554) | Primary; the employer's own insurer is illustrative |
| W25 | Insolvency levy (U3) and maternity levy (U2), on pay up to the pension ceiling. U2 varies by insurer; U1 applies only to employers with up to 30 staff and is left out | 0.15% and 0.44% | [Techniker Krankenkasse](https://www.tk.de/firmenkunden/versicherung/beitraege-faq/beitragssaetze/aktuelle-beitragssaetze-in-der-sozialversicherung-2031554) | U3 primary; U2 illustrative |
| W26 | Accident insurance (Berufsgenossenschaft): average contribution of the trade associations in 2025, per €100 of payroll. The real rate depends on the sector's risk class | 1.08% | [DGUV, figures for 2025](https://dguv.de/de/mediencenter/pm/zahlen-2025.jsp) | Illustrative |

## Spain (2026)

| # | Rule used | Value | Source | Status |
|---|---|---|---|---|
| W27 | Employer shares, Régimen General: common contingencies 23.60%; intergenerational equity mechanism (MEI) 0.75% (art. 4 and 16) | as stated | [Orden PJC/297/2026, BOE 31 March 2026](https://www.boe.es/buscar/act.php?id=BOE-A-2026-7296) | Primary |
| W28 | Unemployment 5.50% (open-ended contract; 6.70% fixed-term), FOGASA 0.20%, vocational training 0.60%, on the same base as accidents (art. 33) | as stated | [Orden PJC/297/2026](https://www.boe.es/buscar/act.php?id=BOE-A-2026-7296) | Primary |
| W29 | Maximum contribution base | €5,101.20 a month | [Orden PJC/297/2026](https://www.boe.es/buscar/act.php?id=BOE-A-2026-7296), art. 2 and 3 | Primary |
| W30 | Solidarity contribution on pay above the maximum base, employer share by band: up to 10% above it 0.96%, from 10% to 50% above 1.04%, beyond 1.22% (art. 17.1) | as stated | [Orden PJC/297/2026](https://www.boe.es/buscar/act.php?id=BOE-A-2026-7296) | Primary |
| W31 | Accident and occupational disease premium (AT/EP) for office work (Cuadro II, letter a): 1.50% since 2019. Other jobs follow the activity's tariff | 1.50% | [Cuatrecasas](https://www.cuatrecasas.com/es/spain/laboral-1/art/que-trabajos-son-exclusivos-de-oficina-a-los-efectos-de-la-cotizacion-empresarial-por-accidentes-de-trabajo); [Andersen](https://es.andersen.com/criterio-preponderante-de-adecuacion-al-riesgo-existente-en-la-ocupacion-concreta-en-materia-de-cotizacion-por-accidentes-de-trabajo-y-enfermedad-profesional/) | Sources agree; illustrative for other jobs |

Annual pay is set against annual ceilings (twelve times the monthly ones), which is exact when pay is spread evenly;
Spanish minimum bases by professional group and the extra payments' prorating are not modelled.

## Payroll calendar (the cash view, cfo_memo section 7)

When the cost leaves the bank. These rules move cost between months; they do not change the year's total.

| # | Rule used in `src/cash.py` | Value | Source | Status |
|---|---|---|---|---|
| W37 | Italy: INPS contributions paid by F24 by the 16th of the month after the pay month | lag of one month | [INPS, payment of contributions](https://www.inps.it/it/it/dettaglio-scheda.it.schede-servizio-strumento.schede-servizi.pagamento-dei-contributi-previdenziali-50122.pagamento-dei-contributi-previdenziali.html) | Primary (INPS service page) |
| W38 | Italy: tredicesima in December and quattordicesima in July, CCNL Commercio e Terziario; other contracts differ (many have no fourteenth) | 14 salaries; a normal month pays 1/14 of annual base | CCNL Terziario, Distribuzione e Servizi, art. on the 13th and 14th month, as reported by payroll publishers | Sources agree; the contract applied is illustrative |
| W39 | Italy: employers with at least 50 employees pay the TFR not sent to a pension fund to the INPS Treasury Fund every month (L. 296/2006, art. 1(755)-(756)); the 2026 Budget Law (L. 199/2025, art. 1(203)) rewrote paragraph 756, and INPS reports a threshold of 60 for 2026-2027. The Milan entity, over 1,000 people, is above either | TFR paid monthly, with the F24, a month later | [INPS Circular 70/2007](https://servizi2.inps.it/circolariZip/Circolare%20numero%2070%20del%203-4-2007.pdf); [INPS news, February 2026](https://www.inps.it/it/it/inps-comunica/notizie/dettaglio-news-page.news.2026.02.fondo-di-tesoreria-nuove-soglie-dimensionali-dal-2026.html) | Primary for the rule; the 2026-2027 threshold to verify in INPS Circular 12/2026 |
| W40 | Poland: ZUS contributions of a legal-entity payer due by the 15th of the following month | lag of one month | ZUS guidance on payment deadlines (zus.pl could not be opened from this environment; confirmed by search) | To verify |
| W41 | Poland: the annual cap on pension and disability contributions (W05) runs per calendar year; once reached, those contributions stop until January | applied employee by employee, pay spread evenly | Ustawa o systemie ubezpieczeń społecznych, art. 19(1); [biznes.gov.pl](https://www.biznes.gov.pl/pl/portal/00274) | Sources agree |
| W42 | Germany: total social insurance contribution due on the third-last banking day of the month in which the work is done (§ 23(1) SGB IV) | same month | § 23 SGB IV (gesetze-im-internet.de returned an error from here; confirmed by the insurers' joint circular in search) | To verify |
| W43 | Spain: two pagas extraordinarias a year, one at Christmas, the other when the convenio sets; a convenio may prorate them over twelve months (Estatuto de los Trabajadores art. 31) | 14 payments, extras in December and June | [Estatuto de los Trabajadores, BOE](https://www.boe.es/buscar/act.php?id=BOE-A-2015-11430) | Primary for the rule; June is illustrative |
| W44 | Spain: contributions computed monthly on pay plus the prorated share of the pagas extraordinarias, paid in the month after | follow the accrual, one month later | Reglamento General de Recaudación de la Seguridad Social, art. 55-56, and LGSS art. 147 | To verify (deadline wording not confirmed from here) |
| W45 | Annual bonus paid once, in September, for the fiscal year just closed | fiscal month 3 | Company practice | Illustrative |

Taxes and employee contributions withheld from pay are paid later still and are left out: the cash view is the
employer's cost, not the whole payroll cash cycle.

## Rechecked on 3 December 2026: 2027 rates

Not applied to the model, which prices FY2027 on the 2026 rules (one rate set a year); listed so the next update
starts from the source.

| # | Rule | Value from 1 January 2027 | Source | Status |
|---|---|---|---|---|
| W46 | Poland: monthly minimum wage (Council of Ministers regulation of 14 September 2026, Dz.U. 2026 poz. 1213) | 4,950 PLN (W11 is 4,806 in 2026) | Official journal entry found in ISAP by search; text not opened | To verify |
| W47 | Germany: pension contribution rate | 18.6%, unchanged | Federal Ministry of Labour and Federal Government, via search | Sources agree |
| W48 | Germany: average additional health contribution, set by the Ministry of Health on 30 October 2026 | 2.9%, unchanged | Secondary reports of the ministry's notice | To verify |
| W49 | Germany: long-term care general rate (the childless surcharge is paid by the employee alone) | 3.6%; a reform bill (cabinet draft of 30 September 2026) is in Parliament | Secondary reports of the cabinet draft | To verify |
| W50 | Italy's 2027 INPS rates and thresholds | not yet published on 23 December 2026: the tool keeps 2026 | INPS searched | Checked: not published |
| W51 | Spain from January 2027: MEI | 1.00%, of which 0.83% employer (RDL 46/2026 of 15 December) | [Garrigues](https://www.garrigues.com/es_ES/noticia/actualizan-bases-cotizacion-espana-2027) | Secondary; BOE not read |
| W52 | Spain from January 2027: maximum base, and employer share of the solidarity contribution | €5,341.20 a month; 1.15%, 1.25% and 1.46% by band | Reports of the draft contribution order: [Afinom](https://afinom.es/bases-y-tipos-de-cotizacion-2027/), [Guiafiscal](https://guiafiscal.es/laboral/cotizaciones-seguridad-social/), [Escura](https://www.escura.com/es/subida-cotizaciones-2027-mei-cuota-solidaridad/) | Provisional until the order is published |
| W53 | Italy: pension ceiling for people first insured after 1995 | €122,295 in 2026 | INPS circular 6/2026, [copy](https://ascom.bo.it/wp-content/uploads/2026/02/Allegato-1-CIRCO-23-26_Circolare-INPS-n.-6-del-30-01-2026.pdf) | Primary, from a copy |
| W54 | Poland from January 2027: annual pension and disability ceiling | PLN 300,990 (M.P. 2026 item 1098); employer rates unchanged | [Finavi](https://finavi.pl/blog/30-krotnosc-zus-2027/) | Secondary |

## Pay transparency

| # | Rule used in the model | Source | Status |
|---|---|---|---|
| W13 | Employers with 250 or more workers report on the previous calendar year by 7 June 2027, then every year | Directive (EU) 2023/970, Art. 9(2); register entry V08 of [pay-transparency-readiness-kit](https://github.com/D0M3N1C0X/pay-transparency-readiness-kit/blob/main/docs/verification.md) | Primary |
| W14 | A category gap of at least 5% that is neither justified nor remedied within six months of reporting leads to a joint pay assessment | Art. 10(1); kit register V11 | Primary |
| W15 | Upper-bound annual cost of closing the flagged category gaps: €512,476.52 in Italy, €674,086.32 in Poland, €254,265.13 in Germany, €472,873.79 in Spain | `tableau/categories.csv` of pay-transparency-readiness-kit at commit [`95cdf8e`](https://github.com/D0M3N1C0X/pay-transparency-readiness-kit/blob/95cdf8e/tableau/categories.csv), summed by country | Recomputed |

## Company assumptions

Invented for the demonstration, set in [`src/config.py`](../src/config.py) and on the Settings
sheet, and marked there in yellow where they move the result most.

| # | Assumption | Value | Status |
|---|---|---|---|
| W16 | Target bonus by level, paid at target; paid in September for the year just closed (W45) | 0% to 20% (as in the kit) | Illustrative |
| W17 | FY2026 budget: FTE growth by department over the year | 0% to 6% | Illustrative |
| W18 | FY2027 growth by department | 0% to 5% | Illustrative |
| W19 | Pay review from January 2027 | 2.5% Italy, 5.0% Poland, 3.0% Germany and Spain | Illustrative |
| W20 | Share of leavers replaced, and months until the backfill starts | 90%, 2 months | Illustrative |
| W21 | External recruitment and onboarding cost per hire | €4,000 Italy, €2,500 Poland, €5,000 Germany, €3,000 Spain | Illustrative |
| W33 | Collective renewals, in scenarios that switch them on | 1.5% Italy from November 2026 (CCNL Terziario tranche, as a share of the whole payroll), 2.0% Germany and 1.0% Spain from January 2027, none in Poland | Illustrative |
| W34 | EUR/PLN in the Cost pressure scenario | 4.00 (the base rate is W12) | Illustrative |
| W35 | FY2027 closed months, July to October 2026 | Written by `src/ytd.py`: attrition × 1.5 in Customer Service, × 1.1 in Sales, × 0.85 in Tech; Tech hires 40% of planned growth; cost per FTE +1.2% in Poland, +0.4% in Germany | Synthetic |
| W36 | Headcount plan, June 2027 against June 2026 | Customer Service −3%, Tech +10%, Sales +5%, other departments flat | Illustrative |
| W32 | Starting values in the People budget tool: no unplanned leavers until you enter a rate, all replaced after 2 months, cost per hire as W21 | as stated | Illustrative, editable on the page |
