# Riya’s 2-Week Data Skill-Up Plan

#### **Phase 1: High-Priority Gaps (SQL & Python)**

*   **Day 1: SQL Fundamentals – Multi-table JOINs**
    *   **What to do:** Learn INNER, LEFT, RIGHT, and FULL OUTER JOINs to combine multiple tables. 
    *   **Free Resource:** [Mode Analytics SQL Tutorial - Joining Data](https://mode.com/sql-tutorial/sql-joins)
    *   **Small Task:** Write a query that joins three tables (e.g., `users`, `orders`, `products`) and return total spending per user. Save the query text.
*   **Day 2: SQL – Aggregations & Grouping**
    *   **What to do:** Master `GROUP BY`, `HAVING`, and aggregate functions (`SUM`, `AVG`, `COUNT`).
    *   **Free Resource:** [SQLZoo - SUM and COUNT](https://sqlzoo.net/wiki/SUM_and_COUNT)
    *   **Small Task:** Write a query using `GROUP BY` and `HAVING` to find all product categories with an average price greater than $50.
*   **Day 3: SQL – Subqueries & Common Table Expressions (CTEs)**
    *   **What to do:** Learn how to write subqueries in the `WHERE` and `FROM` clauses, and clean up complex queries using `WITH` (CTEs).
    *   **Free Resource:** [DataCamp's Free SQL Course (Subqueries module)](https://www.datacamp.com/courses/intro-to-sql) *(Free tier)*
    *   **Small Task:** Write a query using a CTE to find customers who spent more than the overall average customer spend.
*   **Day 4: Python & Pandas – Dataframe Basics & Inspection**
    *   **What to do:** Learn how to load CSVs using Pandas, inspect dataframes (`head()`, `info()`, `describe()`), and select specific rows/columns.
    *   **Free Resource:** [Kaggle Pandas Course - Creating, Reading, and Writing](https://www.kaggle.com/learn/pandas)
    *   **Small Task:** Load a public CSV dataset into a Jupyter Notebook and write a line of code that outputs the shape and column data types.
*   **Day 5: Python & Pandas – Data Cleaning Workflows**
    *   **What to do:** Handle missing values (`dropna()`, `fillna()`), fix data types, and remove duplicates.
    *   **Free Resource:** [Real Python - Pandas Data Cleaning Tutorial](https://realpython.com/pandas-data-cleaning/)
    *   **Small Task:** Take a messy dataframe, drop duplicates, fill missing numerical values with the median, and output a clean summary.
*   **Day 6: Python & Pandas – Filtering, Grouping & Aggregating**
    *   **What to do:** Practice conditional filtering and using `.groupby()` in Pandas to mirror SQL aggregations.
    *   **Free Resource:** [Pandas Documentation - GroupBy: split-apply-combine](https://pandas.pydata.org/docs/user_guide/groupby.html)
    *   **Small Task:** Using a pandas dataframe, group data by a categorical column and calculate the mean of a numeric column. Screenshot your output.

---

#### **Phase 2: Medium-Priority Gaps (Power BI & Excel)**

*   **Day 7: Power BI / Tableau – Interface & Data Connection**
    *   **What to do:** Download Tableau Public (or Power BI Desktop), connect to a CSV file, and understand the basic canvas layout.
    *   **Free Resource:** [Tableau Free Training Videos - Getting Started](https://www.tableau.com/learn/training/20201)
    *   **Small Task:** Import a dataset into Tableau Public/Power BI and create a simple bar chart showing sales by region. Save the workbook.
*   **Day 8: Power BI / Tableau – Interactive Dashboards**
    *   **What to do:** Learn how to add filters, use tooltips, and link multiple charts together to build an interactive dashboard.
    *   **Free Resource:** [Maven Analytics Free Tableau/Power BI Dashboards Guide](https://www.mavenanalytics.io/blog) *(Search for beginner dashboard tutorials)*
    *   **Small Task:** Build a 2-chart dashboard with a global filter (e.g., date picker or region dropdown) that updates both charts simultaneously.
*   **Day 9: Excel – Advanced Lookups (XLOOKUP & VLOOKUP)**
    *   **What to do:** Master `XLOOKUP` (and understand legacy `VLOOKUP`/`HLOOKUP`) to pull data across different tables in Excel.
    *   **Free Resource:** [Microsoft Support - XLOOKUP Function Guide](https://support.microsoft.com/en-us/office/xlookup-function-b7fd680e-6d10-43e6-84f9-88eae8bf5929)
    *   **Small Task:** Create a mini spreadsheet with two tabs and use `XLOOKUP` to pull a specific product price from Tab 2 into Tab 1.
*   **Day 10: Excel – Pivot Tables & Basic Data Modeling**
    *   **What to do:** Learn how to summarize large datasets using Pivot Tables and set up simple relationships between tables in Excel.
    *   **Free Resource:** [Excel Easy - Pivot Tables Tutorial](https://www.excel-easy.com/data-analysis/pivot-tables.html)
    *   **Small Task:** Build a Pivot Table that displays total sales broken down by month and product category.

---

#### **Phase 3: Low-Priority Gaps (Stats & Communication) + Integration**

*   **Day 11: Basic Statistics – A/B Testing Concepts**
    *   **What to do:** Understand the core concepts of A/B testing: control vs. variant, conversion rates, and p-values (statistical significance).
    *   **Free Resource:** [Khan Academy - Significance Testing (Hypothesis Testing)](https://www.khan.academy/math/statistics-probability/significance-testing-one-sample)
    *   **Small Task:** Write a 3-sentence explanation of what a p-value means in the context of an A/B test for a new website checkout button.
*   **Day 12: Communication – Translating Technical Findings**
    *   **What to do:** Learn the "BLUF" (Bottom Line Up Front) method to summarize data findings for non-technical stakeholders without jargon.
    *   **Free Resource:** [Harvard Business Review - How to Make Data Talk](https://hbr.org/2013/04/how-to-make-data-talk)
    *   **Small Task:** Draft a 4-bullet Slack message to a Marketing Manager explaining a drop in user sign-ups using plain business language.
*   **Day 13: Capstone Mini-Project (Part 1 - Extraction & Cleaning)**
    *   **What to do:** Combine SQL and Python skills. Pull a dataset using a multi-table SQL query, export it, and clean it in a Pandas dataframe.
    *   **Free Resource:** Use previous resources as a reference guide.
    *   **Small Task:** Successfully execute a multi-table JOIN query, bring the output into Python, clean missing values, and print the `.info()` summary.
*   **Day 14: Capstone Mini-Project (Part 2 - Visualization & Communication)**
    *   **What to do:** Take the cleaned dataset from Day 13, build a quick visualization in Power BI/Tableau, and write up a 1-paragraph business summary.
    *   **Free Resource:** Review your Day 8 and Day 12 notes.
    *   **Small Task:** Complete the visualization, export an image of the dashboard, and write your final stakeholder summary. You are officially ready for the mock interview!

---

### **Mock-Interview Checklist**
Use this quick checklist to self-assess or run a mock interview before facing a technical hiring manager:

*   [ ] **SQL Confidence:** Can I live-code a `LEFT JOIN` combined with a `GROUP BY` and `HAVING` clause without looking up syntax?
*   [ ] **Pandas Fluency:** Can I explain how I handle missing values and drop duplicates in a dataframe step-by-step?
*   [ ] **Dashboard Walkthrough:** Can I open my Tableau/Power BI dashboard and explain *why* I chose specific charts to answer a business question?
*   [ ] **Excel Proficiency:** Can I comfortably explain the advantages of `XLOOKUP` over `VLOOKUP` and build a Pivot Table on the fly?
*   [ ] **Stakeholder Translation:** Can I explain a complex technical metric (like statistical significance/p-value) to someone with zero data background using simple analogies?