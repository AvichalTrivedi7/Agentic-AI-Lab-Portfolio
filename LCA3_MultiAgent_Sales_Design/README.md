# LCA 3: Multi-Agent System Design for a Sales Report

Avichal Trivedi, 24215206, B.Sc. Data Science and Artificial Intelligence (Hons.)

## Task

Design a multi-agent system that processes a sales dataset and produces a meaningful report. For each agent, define its name, type, model, responsibility, input and output. Also define the team type and the configuration, and draw a diagram.

This is a design. I have not built or run it, so there are no outputs here. The patterns it uses (a group chat, termination conditions, an agent that checks the others) are the ones I built and tested in Lab 5.

## Dataset

The design expects a CSV of orders with these columns: `order_id`, `order_date`, `region`, `product`, `category`, `units`, `unit_price`, `discount`. Revenue is `units * unit_price * (1 - discount)`.

The report should answer: how much did we sell, how is it changing month by month, which products and regions do well or badly, what is wrong with the data, and what should we do next.

## Diagram

![architecture](architecture.png)

## Agents

| Name | Type | Model | Responsibility | Input | Output |
|---|---|---|---|---|---|
| user_proxy | UserProxyAgent | none (human) | gives the file and the question, reads the report, ends the run with APPROVE or sends feedback | the reviewed report | the task, then APPROVE or feedback |
| planner | AssistantAgent | gemini-3.5-flash-lite, temp 0.3 | breaks the question into numbered steps and names the agent for each step | the user's task | a short plan |
| data_analyst | AssistantAgent with tools | gemini-3.5-flash-lite, temp 0 | calls Python tools to clean the data and compute every number and chart | the plan and the file path | data quality notes, KPI table, top products and regions, monthly trend, chart files |
| strategist | AssistantAgent | gemini-3.5-flash-lite, temp 0.7 | says what the numbers mean and gives 3 recommendations, each tied to a number | the analyst's results | insights and recommendations |
| report_writer | AssistantAgent | gemini-3.5-flash-lite, temp 0.3 | writes the final report in a fixed structure | analyst results and strategist insights | `outputs/sales_report.md` |
| reviewer | AssistantAgent | gemini-3.5-flash-lite, temp 0 | checks every number in the report against the tool output and checks that each section is there | the report and the analyst's results | APPROVED, or REVISE: NUMBERS / REVISE: WORDING |

### Tools of the data_analyst

These are plain Python (pandas and matplotlib) functions registered as tools. The LLM chooses which tool to call, but the numbers come from the code, so the model cannot invent a total.

| Tool | Does |
|---|---|
| `load_sales(path)` | reads the CSV and checks the columns |
| `clean_sales()` | removes duplicate orders, drops rows with missing units or price, flags negative values, parses dates |
| `kpi_summary()` | total revenue, orders, units, average order value |
| `group_sales(by)` | revenue by product, category or region |
| `monthly_trend()` | revenue per month and the change from last month |
| `make_chart(kind)` | saves a bar or line chart to `outputs/charts/` |

## Team

- **Type:** `SelectorGroupChat`. All six agents share one thread. The selector (the same Gemini model) reads each agent's description and the conversation so far and picks who speaks next.
- **Normal order:** user_proxy -> planner -> data_analyst (tool calls) -> strategist -> report_writer -> reviewer -> user_proxy.
- **Feedback loops:**
  - the reviewer sends wrong or missing numbers back to the data_analyst;
  - it sends unclear or incomplete text back to the report_writer;
  - after 2 review rounds it passes the report on and lists what is still open.
- **Termination:** whichever comes first:
  - the user_proxy says APPROVE (`TextMentionTermination`);
  - 30 messages (`MaxMessageTermination`);
  - 10 minutes (`TimeoutTermination`).

  The limits protect the free quota if the agents keep disagreeing.

The full configuration is in [config.yaml](config.yaml).

## Report structure

1. Summary in three lines
2. Key numbers (KPI table)
3. Monthly trend with chart
4. Products and regions: best and worst
5. Data quality notes (what was removed or flagged)
6. Three recommendations, each with the number behind it

## Why I designed it this way

- **The numbers come from tools.** LLMs are bad at arithmetic over hundreds of rows. Here the analyst only calls tools and reports what they return.
- **Separate roles keep each prompt short and clear.** The strategist can be more creative (higher temperature) while the analyst and the reviewer stay at temperature 0.
- **A reviewer and a human at the end.** In Lab 5 my checking agent caught real mistakes but once gave a wrong reason. So the reviewer is not the last word: the human approves.
- **Why SelectorGroupChat and not RoundRobinGroupChat.** The order is not fixed when the reviewer sends work back, and round robin would make every agent speak even when it has nothing to add.

## Possible problems

- The selector might pick the wrong agent. A fix is a `selector_func` in Python for the fixed part of the order, as I did in Lab 5.
- Six agents reading a growing thread use many tokens. The analyst could share a short summary instead of raw tables.
- A large CSV cannot go into a prompt, which is another reason the data stays inside the tools.
