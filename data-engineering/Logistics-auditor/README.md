# Last Mile Logistics Auditor: Submission

**Candidate:** Eileen Blessing Mbong Kabi
**Track:** Data Engineering

## A. Executive Summary

Late deliveries are concentrated in a few states, mostly in the Northeast. Nationally, 6.8% of delivered orders arrived after the estimated date, but the late rate is 12.7% in the Northeast and 21.4% in Alagoas (AL), against less than 4% in AM, RO, AP and AC. Estimated dates are generous for most orders (the median order arrives 12 days early), but AL, MA and SE get the smallest buffer between the estimate and the real delivery time, and they have the highest late rates. Late deliveries clearly hurt reviews: on-time orders average 4.29 stars, late orders 2.99 and super late orders 1.74, and late orders are 6.7% of reviewed orders but 32.5% of all 1-2 star reviews. A second cause sits outside logistics: orders with products from several sellers get a 1-2 star review 46.9% of the time even when they arrive on time, against 8.7% for single-seller orders.

## B. Project Links

| Deliverable | Link |
|---|---|
| Notebook (Google Colab) | [Logistics_eCommerce_Eileen.ipynb](https://colab.research.google.com/drive/1qNNxrxNfk64jf_T8E4N39WuWdwMTGFhW?usp=sharing) |
| Notebook in this repo | [Logistics_eCommerce_Eileen.ipynb](Logistics_eCommerce_Eileen.ipynb) and [HTML export](Logistics_eCommerce_Eileen.html) |
| Dashboard (Streamlit) | [lastmile-logistics-auditor.streamlit.app](https://lastmile-logistics-auditor.streamlit.app/) |
| Presentation (slides, PDF) | [Last_Mile_Logistics_Audit.pdf](Last_Mile_Logistics_Audit.pdf) |
| Video walkthrough (2 min) | [YouTube](https://youtu.be/azOOJxMqOIg) |

The dashboard code and the data it reads are in [`dashboard/`](dashboard/). To run it locally: `pip install -r dashboard/requirements.txt`, then `streamlit run dashboard/app.py`.

## C. Technical Explanation

### Data cleaning

**Building the master table (Story 1).** I loaded the orders, customers and reviews tables with relative paths. The reviews table has 99,224 rows for 98,673 orders, because some orders were reviewed more than once (551 extra rows). Joining it straight onto orders would have duplicated those orders, so I kept only the most recent review for each order, using `review_answer_timestamp`. I then left-joined customers on `customer_id` and reviews on `order_id`. The master table has 99,441 rows, the same as the orders table, and every `order_id` appears once. 768 orders have no review and keep an empty `review_score`.

**Delivery delay (Story 2).** `Days_Difference` is `order_estimated_delivery_date` minus `order_delivered_customer_date`, calculated on calendar dates, so an order delivered on the evening of its estimated day still counts as on time. Orders are On Time (0 or more days), Late (1 to 5 days late) or Super Late (more than 5 days late). Only orders with status `delivered` and a delivery date can be measured, which leaves 96,470 orders. I excluded 2,963 orders that were never delivered (canceled, unavailable, still marked as shipped and similar statuses), including 6 canceled orders that had a delivery date, and 8 orders marked delivered with no delivery date.

**Location and categories (Story 3 and Bonus).** I grouped the 27 states into Brazil's five regions to compare them. For the Bonus, I linked order items to products and to `product_category_name_translation.csv`. Categories with no translation keep their Portuguese name, and products with no category are labelled `unknown`. An order with products from two categories counts once in each, and categories with fewer than 300 delivered orders are left out of the comparison.

### Candidate's Choice: why do customers leave bad reviews?

Story 4 shows that late deliveries account for 32.5% of 1-2 star reviews. That leaves two thirds of bad reviews on orders that arrived on time, and fixing delivery alone will not reach them. My extra analysis looks for those other causes, in two parts.

**1. What unhappy customers write.** I read the 1-2 star review comments (in Portuguese) and tagged them with keyword lists, after removing accents so words like "não" and "nao" match. Across all bad comments, the most common topics are delivery delay or non-receipt (33%), returns, refunds and seller service (24%), missing items (14%), wrong items (13%) and product defects (11%). On orders that arrived on time, the top complaints are about the seller and the product: returns and seller service (25%), missing items (17.8%) and wrong items (17.4%).

**2. Orders from several sellers.** Missing items stood out, so I checked how many sellers each order had. On-time orders with products from more than one seller get a 1-2 star review 46.9% of the time (average 2.87 stars, 1,249 orders), against 8.7% for single-seller orders (average 4.31 stars, 88,194 orders). These orders ship as separate packages, so the order can be marked delivered while part of it is still missing.

**Why it matters to the business.** It gives Veridi two fixes that do not depend on carriers: track multi-seller orders as one delivery, with a date for each package, and follow up with sellers who get repeated complaints about refunds, missing items or wrong items. The dashboard shows both results in the Candidate's Choice section. Keyword matching is approximate: 33.8% of bad comments on on-time orders matched no topic, so these shares are a lower bound.

### Repository contents

| Path | What it is |
|---|---|
| `Logistics_eCommerce_Eileen.ipynb` | Full analysis: EDA, Stories 1-4, Bonus, Candidate's Choice, summary and data export |
| `Logistics_eCommerce_Eileen.html` | HTML export of the notebook with all outputs |
| `Last_Mile_Logistics_Audit.pdf` | Presentation slides |
| `dashboard/app.py` | Streamlit dashboard |
| `dashboard/*.csv`, `dashboard/brazil_states.geojson` | Cleaned data exported from the notebook, and the state map outlines |

The raw Olist CSV files are not in this repo. Download them from [Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and place them in the same folder as the notebook to run it.
