Here is your realistic, day-wise 2-week study plan. Designed for 3 hours a day, this plan front-loads your highest-priority gaps (SQL, pandas, and Power BI) so you can survive technical screenings and build a portfolio-ready foundation.

---

### **Week 1: High-Priority Technical Foundation (SQL, pandas, Power BI)**

#### **Day 1: SQL – Aggregations & Grouping**
* **Topic:** `GROUP BY`, `HAVING`, and aggregate functions (`COUNT`, `SUM`, `AVG`).
* **What to do:** Watch [freeCodeCamp's SQL Tutorial](https://www.youtube.com/watch?v=HXV3zeQKqGY) segments on grouping and aggregations. Practice writing queries that group transactional data by categories.
* **Small Task:** Write a SQL query that finds the average salary and total employee count per department from a sample table, filtering for departments with more than 5 employees using `HAVING`.

#### **Day 2: SQL – Joins**
* **Topic:** `INNER JOIN`, `LEFT/RIGHT JOIN`, and handling multiple tables.
* **What to do:** Read [Mode Analytics SQL Tutorial: Joins](https://mode.com/sql-tutorial/sql-joins/). Understand how primary and foreign keys link relational tables together.
* **Small Task:** Write a query that joins an `Orders` table with a `Customers` table to list each customer's name alongside their total purchase amounts.

#### **Day 3: SQL – Subqueries & Window Functions**
* **Topic:** Subqueries and `ROW_NUMBER()`, `RANK()`, `LEAD/LAG()`.
* **What to do:** Study [SQL Bolt Lesson 15 & 16](https://sqlbolt.com/) and review window function examples on LeetCode's easy/medium SQL problems.
* **Small Task:** Write a query using a window function (`ROW_NUMBER()`) to find the top-earning employee in each department.

#### **Day 4: Python (pandas) – Series & DataFrames**
* **Topic:** Introduction to pandas, loading CSVs, inspecting data (`head()`, `info()`, `describe()`).
* **What to do:** Complete the introductory modules on [Kaggle's Pandas Course](https://www.kaggle.com/learn/pandas). Focus on creating and indexing DataFrames.
* **Small Task:** Write a Python script to load a public CSV file (e.g., Titanic dataset), print its shape, and display the data types of each column.

#### **Day 5: Python (pandas) – Filtering & Cleaning**
* **Topic:** Handling missing values (`dropna`, `fillna`), filtering rows with boolean conditions, and renaming columns.
* **What to do:** Continue with [Kaggle's Pandas Course](https://www.kaggle.com/learn/pandas) on indexing, selecting, and assigning.
* **Small Task:** Write a script that removes rows with missing values in a specific column, replaces missing numeric values with the median, and filters for rows where a numerical value is above average.

#### **Day 6: Python (pandas) – Groupby & Merging**
* **Topic:** Aggregations using `groupby()`, joining dataframes with `merge()`, and creating calculated columns.
* **What to do:** Practice intermediate pandas operations using [Pandas Tutor](https://pandastutor.com/) to visualize how data transforms step-by-step.
* **Small Task:** Group a dataframe by a categorical column, calculate the mean of a numerical column, and merge the result back into the main dataframe.

#### **Day 7: Power BI – Interface & Data Connection**
* **Topic:** Downloading Power BI Desktop, connecting to data sources (CSV/Excel), and the Data View vs. Report View.
* **What to do:** Watch [Learners Point Power BI Full Course for Beginners](https://www.youtube.com/watch?v=AGsQvVYgY8c) (first 1 hour). Learn how to load data and check data types in Power Query.
* **Small Task:** Connect Power BI Desktop to a sample Excel or CSV file, clean one column using Power Query, and load it successfully.

---

### **Week 2: BI Dashboards, Statistics, Excel & Mock Prep**

#### **Day 8: Power BI – DAX & Relationships**
* **Topic:** Creating table relationships (1-to-many) and writing basic DAX measures (`SUMX`, `CALCULATE`, `DIVIDE`).
* **What to do:** Follow Microsoft’s guided learning modules on [Get started with data modeling in Power BI](https://learn.microsoft.com/en-us/training/paths/get-started-data-modeling-power-bi/).
* **Small Task:** Create a calculated DAX measure for "Profit Margin" (Total Profit / Total Sales) and add it to a card visual.

#### **Day 9: Power BI – Dashboard Design & Storytelling**
* **Topic:** Building interactive charts (bar charts, line graphs, slicers) and formatting for business users.
* **What to do:** Review the dashboard design principles in Maven Analytics' [Power BI Dashboard Design Guide](https://www.mavenanalytics.io/blog/power-bi-dashboard-design).
* **Small Task:** Build a basic 3-chart dashboard page with a date slicer and publish/export it as a PDF or image.

#### **Day 10: Basic Statistics – Descriptive Stats & Distributions**
* **Topic:** Mean, median, mode, standard deviation, variance, and identifying skewed distributions.
* **What to do:** Watch [Khan Academy’s Statistics and Probability](https://www.khanacademy.org/math/statistics-probability) videos on summarizing quantitative data.
* **Small Task:** Given a list of 10 numbers, write a short Python script using pandas/numpy to calculate the mean, median, standard deviation, and IQR manually.

#### **Day 11: Basic Statistics – A/B Testing & Correlation**
* **Topic:** Hypothesis testing, p-values, conversion rates, and correlation vs. causation.
* **What to do:** Read [GeeksforGeeks Intro to A/B Testing for Data Analysts](https://www.geeksforgeeks.org/a-b-testing-in-data-science/) to understand business experimentation.
* **Small Task:** Write a 4-sentence explanation in plain English of how you would evaluate if a website redesign successfully improved checkout conversion rates.

#### **Day 12: Excel – Advanced Lookups & Pivot Tables**
* **Topic:** `XLOOKUP`, `INDEX/MATCH`, and building Pivot Tables.
* **What to do:** Watch [ExcelIsFun's XLOOKUP & Pivot Tables Playlist](https://www.youtube.com/@excelisfun). Practice ad-hoc data slicing.
* **Small Task:** Open an Excel sheet, use `XLOOKUP` to pull a value from a separate table, and generate a Pivot Table summarizing sales by region.

#### **Day 13: End-to-End Integration Practice**
* **Topic:** Simulating a mini-project that combines SQL extraction, pandas cleaning, and a Power BI visualization.
* **What to do:** Pull a dataset from Kaggle, use Python to clean it, export it, and build a 2-chart summary dashboard in Power BI.
* **Small Task:** Complete the mini-pipeline and save the final `.pbix` file as proof of capability.

#### **Day 14: Mock Interview & Review**
* **Topic:** Behavioral/Technical interview prep, reviewing weak spots, and practicing live coding explanations.
* **What to do:** Re-test yourself on SQL JOIN logic and pandas groupby syntax without looking at notes. Use the checklist below to evaluate readiness.
* **Small Task:** Record yourself answering the interview question: *"Tell me about a time you had to clean messy data to find an insight."*

---

### **Mock-Interview Checklist for Data Analyst Readiness**
Use this checklist before your technical rounds to ensure your gaps are fully closed:

- [ ] **SQL:** Can you write a multi-table join with a `GROUP BY` and a `HAVING` clause off the top of your head?
- [ ] **SQL:** Do you know the difference between `RANK()`, `ROW_NUMBER()`, and `DENSE_RANK()`?
- [ ] **Python:** Can you explain what a pandas DataFrame is and how to filter rows based on multiple conditions?
- [ ] **Python:** Can you handle missing values using `fillna()` or `dropna()` comfortably?
- [ ] **Power BI/Tableau:** Can you connect a data source, model relationships between tables, and build at least 3 types of charts with a global filter (slicer)?
- [ ] **Statistics:** Can you explain what a $p$-value means to a non-technical stakeholder in simple terms?
- [ ] **Excel:** Can you write an `XLOOKUP` formula and build a Pivot Table without referencing a tutorial?