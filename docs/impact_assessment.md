# Impact Assessment – Green Inclusion Score (Team 386)

All figures come from open data (Global Findex, World Bank Enterprise Surveys) and from the Financial Inclusion in Africa survey. Scenario figures are estimates: every assumption is stated and can be changed in the app (page "Impact").

## 1. The size of the problem (Sub-Saharan Africa, latest year available per country)

| Metric | Value |
| --- | --- |
| Median share of adults with an account (42 countries) | 52% |
| Countries where most adults have no account | 17 of 42 |
| Countries where more firms use energy management measures than have a bank loan | 21 of 38 |
| Priority countries: sustainable potential above the regional median, inclusion below it | 9 |

Priority countries (share of firms with energy management measures, highest first): Malawi, Zimbabwe, Guinea, DR Congo, South Sudan, Benin, Madagascar, Somalia, Burundi.

Reading: in more than half of the countries, firms' green effort is ahead of their access to bank credit. Sustainable practices exist, but finance does not follow them.

## 2. Who is left out (survey of 23,524 adults in Kenya, Rwanda, Tanzania and Uganda)

| Group | Share with a bank account |
| --- | --- |
| All adults | 14% |
| Rural women | 8.5% |
| Urban men | 23.0% |
| Adults without a mobile phone | 1.7% |
| Adults with a mobile phone | 18.4% |

## 3. Scenario: a fintech scores 100,000 adults

Assumptions (editable in the app):
- Share of excluded adults with sustainable practices = share of firms using energy management measures in the country (data-based proxy).
- 30% of priority adults accept the offer.
- Average micro-loan of USD 150 (set by the lender).

| Country | Excluded adults found | Priority: sustainable but excluded | New clients | Credit directed to sustainable practices |
| --- | --- | --- | --- | --- |
| Liberia (52% with an account, 20% of firms with energy measures) | 47,800 | 9,560 | 2,868 | USD 430,200 |
| Nigeria (63% with an account, 41% of firms with energy measures) | 36,700 | 15,047 | 4,514 | USD 677,115 |

## 4. Environmental and operational impact

- Credit is directed first to people whose practices already save resources (stock control, energy-saving equipment, reuse and repair), instead of being spread blindly.
- The sustainability checklist gives the lender a simple indicator to follow over time, and a basis for better loan terms when practices improve.
- Operationally, the score helps the fintech target outreach (phone-based channels first, since phone access is the strongest signal of inclusion) and lowers the cost of finding eligible clients.

## 5. How the environmental impact is measured

The scenario above counts people and credit. In a pilot, the lender would also track these indicators, starting from the checklist answers at onboarding (baseline):

| Indicator | Source | Frequency |
| --- | --- | --- |
| Practices adopted per client (out of 5: stock control, energy-saving equipment, reuse or recycling, repair, records of sales and losses) | Checklist repeated at each loan renewal | Every 6 months |
| Share of new credit going to the "sustainable but excluded" and "green champions" segments | Lender's loan records | Monthly |
| Clients whose practice score improves and who get better loan terms | Lender's loan records | Every 6 months |
| Stock losses and spoilage reported by traders | Short question at each renewal | Every 6 months |
| Repayment rate by segment (checks that green credit is not riskier) | Lender's loan records | Monthly |

A pilot would also verify the self-declared practices with transaction data (for example purchases of energy-saving equipment).

## 6. Scalability

- The country index covers 158 countries and updates with one command (`python src/build_country_index.py`).
- To cover more countries, including Liberia and Nigeria, a new model can be trained on Global Findex 2025 individual data (141 economies). It would be a separate model, tested before use: that survey has fewer questions and also counts mobile money accounts (see [docs/model_card.md](model_card.md)).
- A fintech can plug the score into its onboarding through an API.

## 7. Limits

- Survey data, not real customer data: the model shows patterns; it does not decide who gets a loan.
- The survey measures bank accounts only; Global Findex also counts mobile money accounts, so country figures are higher.
- Country data come from different years (2014 to 2025) for some countries.
- The sustainability checklist is self-declared; a pilot would verify it with transaction data.
