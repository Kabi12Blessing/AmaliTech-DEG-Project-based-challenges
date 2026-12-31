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

---

# Project Brief: The "Last Mile" Logistics Auditor

**Client:** Veridi Logistics (Global E-Commerce Aggregator)
**Deliverable:** Public Dashboard, Code Notebook & Insight Presentation

---

## 1. Business Context

**Veridi Logistics** manages shipping for thousands of online sellers. Recently, the CEO has noticed a spike in negative customer reviews. She has a "gut feeling" that the problem isn't just that packages are late, but that the estimated delivery dates provided to customers are wildly inaccurate (i.e., we are over-promising and under-delivering).

She needs you to audit the delivery data to find the root cause. She specifically wants to know: **"Are we failing specific regions, or is this a nationwide problem?"**

Your job is to build a "Delivery Performance" audit tool that connects the dots between **Logistics Data** (when a package arrived) and **Customer Sentiment** (how they rated the experience).

## 2. The Data

You will use the **Olist E-Commerce Dataset**, a real commercial dataset from a Brazilian marketplace. This is a relational database dump, meaning the data is split across multiple CSV files.

- **Source:** [Kaggle - Olist Brazilian E-Commerce Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
- **Key Files to Use:**
  - `olist_orders_dataset.csv` (The central table)
  - `olist_order_reviews_dataset.csv` (Sentiment)
  - `olist_customers_dataset.csv` (Location)
  - `olist_products_dataset.csv` (Categories)

## 3. Tooling Requirements

You have the flexibility to choose your development environment:

- **Option A (Recommended):** Use a cloud-hosted notebook like **Google Colab**, or **Deepnote**, etc.
- **Option B:** Use a local **Jupyter Notebook** or **VS Code**.
  - _Condition:_ If you choose this, you must ensure your code is reproducible. Do not reference local file paths (e.g., `C:/Downloads/...`). Assume the dataset is in the same folder as your notebook.
- **Dashboarding:** The final output must be a **publicly accessible link** (e.g., Tableau Public, Google Looker Studio, Streamlit Cloud, or PowerBI Web, etc.).

---

## 4. User Stories & Acceptance Criteria

### Story 1: The Schema Builder

**As a** Data Engineer,
**I want** to join the Orders, Reviews, and Customers tables into a single master dataset,
**So that** I can analyze a customer's location and their review score in the same row.

- **Acceptance Criteria:**
  - Load the raw CSVs into your notebook.
  - Perform the correct joins (e.g., join Reviews to Orders on `order_id`, join Customers to Orders on `customer_id`).
  - **Check:** Ensure you don't accidentally duplicate rows (a common error with 1-to-many joins).

### Story 2: The "Real" Delay Calculator

**As a** Logistics Manager,
**I want** to know the difference between the "Estimated Delivery Date" and the "Actual Delivery Date,"
**So that** I can see how often we are lying to customers.

- **Acceptance Criteria:**
  - Create a new calculated column: `Days_Difference` = `order_estimated_delivery_date` - `order_delivered_customer_date`.
  - Classify orders into statuses: "On Time", "Late", and "Super Late" (> 5 days late).
  - Handle missing values: Some orders were never delivered (`order_status` = 'canceled' or 'unavailable'). These should be excluded or flagged separately.

### Story 3: The Geographic Heatmap

**As a** Regional Director,
**I want** to see which specific States (`customer_state`) have the highest percentage of late deliveries,
**So that** I can focus my repair efforts on the worst regions.

- **Acceptance Criteria:**
  - Calculate the % of late orders per State.
  - Visualize this on a map or a bar chart.
  - **Insight:** Identify if "Remote" states (far from the distribution center) are disproportionately affected.

### Story 4: The Sentiment Correlation

**As a** Customer Success Lead,
**I want** to see if late deliveries actually cause bad reviews,
**So that** I can prove to the CEO that logistics is the problem.

- **Acceptance Criteria:**
  - Create a visualization comparing "Delivery Delay (Days)" vs "Average Review Score (1-5)".
  - Show the average review score for "On Time" orders vs. "Late" orders.

---

## 5. Bonus User Story: The "Translation" Challenge

**As a** Global Analyst,
**I want** to see product categories in **English**, not Portuguese,
**So that** I can understand if "Furniture" is harder to ship than "Electronics".

- **Acceptance Criteria:**
  - The `product_category_name` is in Portuguese (e.g., `cama_mesa_banho`).
  - Use the `product_category_name_translation.csv` file included in the dataset (or create your own mapping) to translate these into English for your final dashboard.

---

## 6. The "Candidate's Choice" Challenge

**As a** Creative Problem Solver,
**I want** to include one extra feature or analysis that adds specific business value,
**So that** I can demonstrate my ability to think beyond the basic requirements.

- **Instructions:**
  - Add one more metric, chart, or drill-down.
  - **Requirement:** You must justify _why_ this feature matters to the business in your README.

---

## 7. Submission Guidelines

Please edit this `README.md` file in your forked repository to include the following three sections at the top:

### A. The Executive Summary

- A 3-5 sentence summary of your findings.

### B. Project Links

- **Link to Notebook:** (e.g., Google Colab, etc.). _Ensure sharing permissions are set to "Anyone with the link can view"._
- **Link to Dashboard:** (e.g., Tableau Public, etc.).
- **Link to Presentation:** A link to a short slide deck (PDF/PPT) AND (Optional) a 2-minute video walkthrough (YouTube) explaining your results.

### C. Technical Explanation

- Briefly explain how you handled the "Data Cleaning".
- Explain your "Candidate's Choice" addition.

**Important Note on Code Submission:**

- Upload your `.ipynb` notebook file to the repo.
- **Crucial:** Also upload an **HTML or PDF export** of your notebook so we can see your charts even if GitHub fails to render the notebook code.
- Once you are ready, please fill out the [Official Submission Form Here](https://forms.cloud.microsoft/e/CeQN2mCyUr) with your links

---

## 🛑 CRITICAL: Pre-Submission Checklist

**Before you submit your form, you MUST complete this checklist.**

> ⚠️ **WARNING:** If you miss any of these items, your submission will be flagged as "Incomplete" and you will **NOT** be invited to an interview.
>
> **We do not accept "permission error" excuses. Test your links in Incognito Mode.**

### 1. Repository & Code Checks

- [ ] **My GitHub Repo is Public.** (Open the link in a Private/Incognito window to verify).
- [ ] **I have uploaded the `.ipynb` notebook file.**
- [ ] **I have ALSO uploaded an HTML or PDF export** of the notebook.
- [ ] **I have NOT uploaded the massive raw dataset.** (Use `.gitignore` or just don't commit the CSV).
- [ ] **My code uses Relative Paths.**

### 2. Deliverable Checks

- [ ] **My Dashboard link is publicly accessible.** (No login required).
- [ ] **My Presentation link is publicly accessible.** (Permissions set to "Anyone with the link can view").
- [ ] **I have updated this `README.md` file** with my Executive Summary and technical notes.

### 3. Completeness

- [ ] I have completed **User Stories 1-4**.
- [ ] I have completed the **"Candidate's Choice"** challenge and explained it in the README.

**✅ Only when you have checked every box above, proceed to the submission form.**

---
