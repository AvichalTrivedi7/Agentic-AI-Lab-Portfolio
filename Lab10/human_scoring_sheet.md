# Human scoring sheet (run 1 of every version and topic)

Score each criterion from 1 to 5 (2 and 4 are between the levels described).
1. correctness: 5 = every question and every answer is factually correct; 3 = one question or answer is wrong or misleading; 1 = two or more are wrong.
2. one_correct_good_distractors: 5 = every question has exactly one correct option and three believable wrong ones; 3 = one question has a second defensible answer or an obviously silly distractor; 1 = several questions have more than one correct option or useless distractors.
3. clarity: 5 = every question is short, unambiguous and readable for a 6th-semester student; 3 = one or two questions are wordy or ambiguous; 1 = most questions are unclear.
4. difficulty_match: 5 = every difficulty label fits the question and the set has a mix (about 2 easy, 2 medium, 1 hard); 3 = labels missing for some questions or one or two clearly wrong; 1 = no labels, or labels unrelated to the questions.
5. format: 5 = valid JSON only, with 5 questions, 4 options each, an answer copied from the options, an explanation and a difficulty for every question; 3 = the content is all there but the JSON is wrapped in extra text or one field is missing or misnamed; 1 = not JSON, or most fields missing.

## v1 | CrewAI processes (sequential and hierarchical)

```text
Here is a 5-question multiple-choice quiz on CrewAI processes, covering both sequential and hierarchical workflows. An answer key is provided at the bottom.

---

### **CrewAI Processes Quiz**

**1. In a standard CrewAI Sequential Process, how are tasks executed?**
A) By a central manager agent that delegates tasks based on real-time agent performance.
B) In a strict, predefined linear order where the output of one task becomes the input for the next.
C) Simultaneously by all agents, with their outputs merged at the end by the system.
D) Randomly, depending on which agent responds first to the prompt.

**2. What is the primary role of the "Manager Agent" in a Hierarchical Process within CrewAI?**
A) To act as a database connector for the crew.
B) To generate the final output without involving other agents.
C) To delegate tasks, review the work of other agents, and validate outputs before finalizing.
D) To translate the user's prompt into Python code for execution.

**3. Which of the following is REQUIRED when setting up a Hierarchical Process in CrewAI that is not strictly necessary for a Sequential Process?**
A) Specifying `process=Process.hierarchical` in the Crew configuration.
B) Providing a `manager_llm` (or a custom manager agent).
C) Having at least five agents in the crew.
D) Both A and B.

**4. When would you most likely choose a Sequential Process over a Hierarchical Process?**
A) When you need a complex workflow with dynamic delegation, quality control loops, and task re-assignment.
B) When your workflow is a straightforward, step-by-step pipeline (e.g., Research -> Write -> Edit).
C) When you have no idea which agent should perform which task.
D) When you want to minimize the number of API calls by bypassing agent interaction.

**5. Under the hood, how does the Manager Agent in a Hierarchical Process typically coordinate the worker agents?**
A) By using a hard-coded set of if-else statements defined by the developer.
B) By using a consensus voting algorithm among all agents.
C) By utilizing an LLM-driven agent framework (built on LangChain/CrewAI mechanics) to plan, delegate, and evaluate.
D) By executing tasks in parallel threads using standard multiprocessing libraries.

---

### **Answer Key**

1. **B** — *In a sequential process, tasks are executed in the exact order they are listed, passing context sequentially down the line.*
2. **C** — *The manager agent oversees the workflow, delegates tasks to co-workers, reviews their results, and ensures quality control.*
3. **D** — *You must explicitly declare the hierarchical process (`Process.hierarchical`) AND provide a language model for the manager (`manager_llm`) so it knows how to delegate.*
4. **B** — *Sequential processes are best for linear, predictable pipelines where steps naturally flow from one to the next without needing dynamic oversight.*
5. **C** — *The manager is an intelligent agent powered by an LLM that dynamically reasons about who should do the next task and reviews the output.*
```

## v1 | behavior trees (sequences, selectors and decorators)

```text
Here is a 5-question multiple-choice quiz on Behavior Trees, covering sequences, selectors, and decorators. An answer key is provided at the bottom.

---

### **Behavior Trees Quiz**

**1. What is the primary behavior of a Sequence node when it executes its children?**
* A) It executes all children concurrently until one fails.
* B) It executes children from left to right, stopping and returning `FAILURE` as soon as one child fails.
* C) It randomly selects one child to execute each tick.
* D) It executes children from right to left until one succeeds.

**2. How does a Selector (Fallback) node behave when one of its children returns `SUCCESS`?**
* A) It immediately stops executing remaining children and returns `SUCCESS` to its parent.
* B) It ignores the success and continues executing the next child.
* C) It forces all subsequent children to return `FAILURE`.
* D) It restarts the entire behavior tree from the root node.

**3. Which of the following best describes the function of a Decorator node?**
* A) It acts as a leaf node that performs a specific action in the game world.
* B) It has multiple children and determines which one to run based on priority.
* C) It has a single child and modifies its result, repeats it, or controls its execution flow.
* D) It is used exclusively to store blackboard data between ticks.

**4. If a Sequence node has three children that all return `SUCCESS` in a single tick, what does the Sequence node return to its parent?**
* A) `FAILURE`
* B) `RUNNING`
* C) `SUCCESS`
* D) It alternates between `SUCCESS` and `FAILURE`.

**5. You want to create a behavior where an AI agent repeats the "Patrol" action indefinitely until an enemy is spotted. Which node combination is most appropriate?**
* A) A Selector node with a "Patrol" child and an "Enemy Spotted" child.
* B) A Decorator node (like a Repeat Until) attached above the "Patrol" child.
* C) A Sequence node where "Patrol" is placed after "Enemy Spotted".
* D) A Decorator node that inverts the "Patrol" action.

---

### **Answer Key**

1. **B** — A Sequence node represents "AND" logic. It runs children sequentially and fails if *any* child fails.
2. **A** — A Selector represents "OR" logic. It tries children one by one and succeeds as soon as *one* child succeeds, stopping further evaluation.
3. **C** — Decorators always have exactly one child and are used to alter behavior (e.g., Inverter, Repeater, Timeout).
4. **C** — A Sequence only succeeds if *all* of its children succeed.
5. **B** — A Repeater (Decorator) is designed to run its single child (Patrol) over and over again.
```

## v1 | retrieval-augmented generation (RAG)

```text
Here is a 5-question multiple-choice quiz on Retrieval-Augmented Generation (RAG), complete with an answer key and explanations.

---

### **Retrieval-Augmented Generation (RAG) Quiz**

**1. What is the primary purpose of using RAG with Large Language Models (LLMs)?**
* A) To compress the size of the LLM so it runs faster on local hardware.
* B) To ground the LLM’s responses in external data, reducing hallucinations and providing up-to-date information.
* C) To completely replace the need for model training and fine-tuning.
* D) To convert unstructured text directly into SQL databases.

**2. Which of the following best describes the role of a "vector database" in a standard RAG pipeline?**
* A) It stores the exact prompts and responses for future caching.
* B) It acts as a firewall to block toxic or malicious user queries.
* C) It stores numerical embeddings of documents to enable fast semantic similarity search.
* D) It fine-tunes the LLM's weights in real-time based on user feedback.

**3. In a typical RAG workflow, what happens immediately *after* the user submits a query and relevant context documents are retrieved?**
* A) The documents are deleted to save memory.
* B) The retrieved documents and the user query are combined into a prompt and sent to the LLM.
* C) The LLM generates a response without seeing the retrieved documents.
* D) The user is asked to manually verify the sources.

**4. What is a major limitation or challenge often faced in RAG systems?**
* A) The LLM forgets how to generate human-like text.
* B) The system cannot handle languages other than English.
* C) Retrieval quality bottlenecks generation; if irrelevant documents are retrieved, the LLM may produce a poor or inaccurate answer ("garbage in, garbage out").
* D) Vector databases are completely insecure and prone to data leaks.

**5. Which of the following techniques is commonly used *before* retrieval to improve the quality of documents stored in a RAG system?**
* A) Quantization of the LLM weights.
* B) Chunking long documents into smaller, semantically meaningful segments.
* C) Increasing the temperature setting of the LLM to maximum.
* D) Translating all documents into binary code.

---

### **Answer Key & Explanations**

1. **B) To ground the LLM’s responses in external data, reducing hallucinations and providing up-to-date information.**
   * *Explanation:* LLMs are trained on static datasets and can hallucinate facts. RAG solves this by fetching relevant, external knowledge at query time and feeding it to the model.

2. **C) It stores numerical embeddings of documents to enable fast semantic similarity search.**
   * *Explanation:* Vector databases allow the system to compare the numerical representation (embedding) of a user's query against a library of documents to find the most conceptually relevant matches.

3. **B) The retrieved documents and the user query are combined into a prompt and sent to the LLM.**
   * *Explanation:* The "Augmented Generation" step involves taking the retrieved context, injecting it into a prompt template alongside the user's original question, and passing that to the LLM to generate the final answer.

4. **C) Retrieval quality bottlenecks generation; if irrelevant documents are retrieved, the LLM may produce a poor or inaccurate answer ("garbage in, garbage out").**
   * *Explanation:* A RAG system is only as good as its retriever. If the retrieval step fails to find the correct information, the LLM won't have the context it needs to give a correct answer.

5. **B) Chunking long documents into smaller, semantically meaningful segments.**
   * *Explanation:* Large documents must be broken down ("chunked") so that vector search can pinpoint specific paragraphs or sentences rather than trying to match an entire book or long PDF at once.
```

## v1 | PEAS descriptions of agents

```text
Here is a 5-question multiple-choice quiz on PEAS (Performance measure, Environment, Actuators, Sensors) descriptions of agents in Artificial Intelligence.

---

### **PEAS Descriptions of Agents Quiz**

**1. In the PEAS framework, what does the letter 'A' stand for twice?**  
A) Artificial and Agent  
B) Actuators and Actions  
C) Actuators and Agents  
D) Adaptation and Analysis  

**2. When designing a PEAS description for an automated taxi, which of the following best represents its **Sensors**?**  
A) Steering wheel, accelerator, brake  
B) Safe, fast, legal, comfortable trip  
C) Cameras, sonar, speedometer, GPS, accelerometer  
D) Roads, other traffic, pedestrians, weather  

**3. In a PEAS description for an automated medical diagnosis system, what typically defines the **Performance measure**?**  
A) Patient records, symptoms, lab results  
B) Display screen, printer, network messages  
C) Patient health, minimized costs, accurate diagnosis  
D) Keyboard, microphone, database queries  

**4. Consider an automated vacuum cleaner agent (like a Roomba). Which of the following correctly pairs an element with its correct PEAS category?**  
A) Environment: Dirt, obstacles, floor  
B) Actuators: Infrared sensors and bump sensors  
C) Sensors: Wheels and vacuum motor  
D) Performance measure: Dust bin capacity  

**5. Why is the PEAS framework important in Artificial Intelligence?**  
A) It measures the exact processing speed (in FLOPS) required for a machine learning model.  
B) It helps in strictly defining the task environment, which is the first step in designing rational agents.  
C) It determines whether an agent is capable of passing the Turing Test.  
D) It provides a mathematical formula to calculate the exact reward function of a Reinforcement Learning agent.  

---

### **Answer Key and Explanations**

1. **C) Actuators and Agents**  
   *Explanation:* PEAS stands for **P**erformance measure, **E**nvironment, **A**ctuators, and **S**ensors.

2. **C) Cameras, sonar, speedometer, GPS, accelerometer**  
   *Explanation:* Sensors are the devices the agent uses to perceive its environment. Cameras, GPS, and sonar are inputs, whereas the steering wheel and brakes are actuators (outputs).

3. **C) Patient health, minimized costs, accurate diagnosis**  
   *Explanation:* The performance measure evaluates how successful the agent is. For a medical system, health outcomes and diagnostic accuracy define success, not the hardware used to input or output data.

4. **A) Environment: Dirt, obstacles, floor**  
   *Explanation:* The environment is the external setting in which the agent operates. Wheels and vacuum motors are actuators, and infrared/bump sensors are sensors. 

5. **B) It helps in strictly defining the task environment, which is the first step in designing rational agents.**  
   *Explanation:* Before designing an agent, Russell and Norvig emphasize that you must first specify the task environment using PEAS to understand what the agent needs to achieve and interact with.
```

## v1 | reactive versus deliberative agents

```text
Here is a 5-question multiple-choice quiz on reactive versus deliberative agents in Artificial Intelligence. An answer key is provided at the bottom.

---

### **Reactive vs. Deliberative Agents Quiz**

**1. What is the primary characteristic of a purely reactive agent?**
A) It maintains a detailed internal model of the world and plans actions well in advance.
B) It operates on a strict "stimulus-response" basis without maintaining a long-term internal state.
C) It relies heavily on machine learning models to predict future global events.
D) It is incapable of operating in real-time environments.

**2. Which of the following best describes the architecture of a deliberative agent?**
A) Subsumption architecture
B) Reflex-only architecture
C) Belief-Desire-Intention (BDI) architecture
D) Finite State Machine (FSM) without memory

**3. What is a major drawback of deliberative (reasoning-based) agents?**
A) They are completely unable to handle complex goals.
B) They struggle to react quickly to rapid, unpredictable changes in the environment due to the time required for reasoning.
C) They require zero computational power.
D) They cannot communicate with other agents.

**4. Rodney Brooks is famous for criticizing traditional AI and proposing which type of agent architecture that avoids complex symbolic reasoning?**
A) Deliberative Architecture
B) Subsumption Architecture
C) Blackboard Architecture
D) Expert System Architecture

**5. Which scenario is best suited for a reactive agent rather than a deliberative agent?**
A) Playing a game of chess where deep look-ahead is required.
B) Planning a multi-city vacation itinerary over the span of a month.
C) A mobile robot navigating a crowded hallway and instantly dodging a sudden, fast-moving obstacle.
D) Managing a complex global supply chain logistics network.

---

### **Answer Key**

1. **B** – *It operates on a strict "stimulus-response" basis without maintaining a long-term internal state.* (Reactive agents act directly on current percepts).
2. **C** – *Belief-Desire-Intention (BDI) architecture*. (BDI is the classic model for deliberative agents, involving reasoning about beliefs, goals, and plans).
3. **B** – *They struggle to react quickly to rapid, unpredictable changes in the environment due to the time required for reasoning.* (Deliberation is computationally heavy and suffers from the "frame problem" in real-time settings).
4. **B** – *Subsumption Architecture*. (Brooks pioneered behavior-based, reactive robotics using layered, task-achieving behaviors).
5. **C** – *A mobile robot navigating a crowded hallway and instantly dodging a sudden, fast-moving obstacle.* (This requires immediate reflex action rather than slow, deliberative planning).
```

## v2 | CrewAI processes (sequential and hierarchical)

```text
**UNIVERSITY EXAMINATIONS – 6TH SEMESTER B.SC. DATA SCIENCE AND ARTIFICIAL INTELLIGENCE**  
**Course Code & Title:** DSAI-304: Agentic AI Systems  
**Module:** Multi-Agent Orchestration Frameworks (CrewAI)  
**Maximum Marks:** 20 | **Time Allowed:** 20 Minutes  

---

### **Instructions to Candidates:**
1. Answer all **5** questions. 
2. Each question carries **4 marks**. There is **no negative marking**.
3. Select the single best option for each question.

---

### **Quiz: CrewAI Processes (Sequential and Hierarchical)**

**Q1. In CrewAI, how is task execution primarily managed when a `Crew` is initialized with `process=Process.sequential`?**  
A) A central "Manager" agent dynamically delegates tasks to workers based on real-time evaluation of agent capabilities.  
B) Tasks are executed strictly in the order they are defined in the task list, with the output of one task automatically serving as context for the next.  
C) All agents execute their assigned tasks simultaneously in asynchronous threads to minimize overall latency.  
D) Tasks are distributed randomly across the agent pool until a consensus score threshold is met.  

---

**Q2. When utilizing the hierarchical process in CrewAI (`Process.hierarchical`), what is the mandatory requirement for the `Crew` configuration, and what is its primary function?**  
A) It requires a custom-coded `Manager Agent` (or uses an LLM as a manager) whose sole job is to delegate tasks, review outputs, and coordinate the crew.  
B) It requires a human-in-the-loop validation step between every agent interaction to prevent hallucinations.  
C) It requires all agents to share the exact same system prompt to maintain uniform tone and execution logic.  
D) It requires the tasks to be pre-compiled into a Directed Acyclic Graph (DAG) using external libraries like NetworkX.  

---

**Q3. Consider a CrewAI pipeline configured with `Process.sequential`. Agent 1 produces a data-cleaning report, and Agent 2 is tasked with generating a predictive model based on that report. By default, how does Agent 2 receive the context from Agent 1?**  
A) Agent 2 must query a vector database where Agent 1 stores its intermediate outputs.  
B) The framework automatically appends the output of Agent 1 as context to the input of Agent 2, unless explicitly overridden in the task definition.  
C) The hierarchical manager injects the context via prompt engineering during runtime.  
D) Sequential processes do not pass context automatically; developers must manually write Python glue code between task executions.  

---

**Q4. Which of the following scenarios best justifies switching from a `sequential` process to a `hierarchical` process in a complex CrewAI application?**  
A) When you want to minimize token consumption by forcing all agents to use a smaller, local LLM.  
B) When the workflow is linear, highly deterministic, and requires exactly three steps: Scraping $\rightarrow$ Summarizing $\rightarrow$ Formatting.  
C) When the workflow requires dynamic task allocation, quality control, error correction, and synthesis by a supervisory agent based on intermediate results.  
D) When you need to bypass the CrewAI memory system to ensure stateless execution across tasks.  

---

**Q5. In a CrewAI hierarchical process, if the default manager agent fails to delegate a subtask properly or produces an invalid JSON delegation structure, what mechanism does CrewAI typically fall back on?**  
A) It crashes the entire Python runtime with a `DelegationError`.  
B) It forces the process to automatically downgrade to a sequential execution of remaining tasks.  
C) It triggers the manager's internal error-handling loop, prompting the LLM to re-evaluate and correct its delegation output format.  
D) It routes the task to the lowest-indexed worker agent by default.  

---
---

### **Answer Key & Examiner Notes (For Faculty Use Only):**

* **Q1: B**  
  * *Explanation:* Sequential processes strictly follow the list order (`tasks=[t1, t2, t3]`), passing the output of $t_n$ as context to $t_{n+1}$.
* **Q2: A**  
  * *Explanation:* Hierarchical processes require a manager (either custom-defined or automatically spawned using OpenAI/supported LLMs) to handle planning, delegation, and validation.
* **Q3: B**  
  * *Explanation:* CrewAI's sequential execution automatically chains outputs as context for subsequent tasks unless `context` parameters are explicitly manipulated.
* **Q4: C**  
  * *Explanation:* Hierarchical setups are designed for complex, non-linear workflows requiring management, quality assurance, and dynamic routing that sequential flows cannot handle.
* **Q5: C**  
  * *Explanation:* CrewAI leverages the self-correction capabilities of LLMs within the agent execution loops to parse and fix formatting/delegation errors via tool-calling or structured output parsing attempts.
```

## v2 | behavior trees (sequences, selectors and decorators)

```text
**University Examination: B.Sc. Data Science and Artificial Intelligence**
**Semester:** 6th  
**Course:** Advanced Agentic AI and Autonomous Systems  
**Module:** Decision-Making Architectures – Behavior Trees  

---

### **Instructions:**
* Answer all **5** questions.
* Each question carries equal weight.
* Select the single best option for each question.

---

#### **Q1. Execution Flow of a Fallure-Tolerant Sequence**
Consider a standard Behavior Tree Sequence node with three ordered children: $C_1$, $C_2$, and $C_3$. During a tick, $C_1$ returns `FAILURE`, $C_2$ returns `SUCCESS`, and $C_3$ has not yet been executed. What is the overall return status of the Sequence node, and which child will be ticked on the *subsequent* tick (assuming memory/state is enabled)?

A) Returns `FAILURE`; $C_1$ will be ticked again next.  
B) Returns `FAILURE`; $C_2$ will be ticked again next.  
C) Returns `SUCCESS`; $C_3$ will be ticked next.  
D) Returns `RUNNING`; $C_3$ will be ticked next.  

---

#### **Q2. Selector Node Short-Circuiting**
In an agentic decision-making framework, a Selector (Fallback) node is used to implement prioritized behavior. If a Selector has children $A$, $B$, and $C$ (in that order), under what condition will child $C$ be evaluated?

A) If both $A$ and $B$ return `SUCCESS`.  
B) If both $A$ and $B$ return `FAILURE`.  
C) If $A$ returns `SUCCESS` and $B$ returns `RUNNING`.  
D) If $A$ returns `RUNNING` and $B$ returns `SUCCESS`.  

---

#### **Q3. Decorator Node Mechanics**
An AI agent uses a Behavior Tree to manage navigation. The developer wraps a goal-seeking Action node with an **Inverter** decorator, followed by a **Repeat Until Successful** decorator above that. If the inner Action node successfully reaches the target and returns `SUCCESS`, what does the Inverter pass to the Repeat Until Successful decorator, and how does the outer decorator react?

A) Inverter passes `FAILURE`; Repeat Until Successful terminates and returns `SUCCESS`.  
B) Inverter passes `FAILURE`; Repeat Until Successful continues to tick the child.  
C) Inverter passes `SUCCESS`; Repeat Until Successful terminates and returns `SUCCESS`.  
D) Inverter passes `RUNNING`; Repeat Until Successful halts execution.  

---

#### **Q4. Managing Asynchronous States (`RUNNING`)**
Unlike Finite State Machines (FSMs), Behavior Trees handle non-blocking, asynchronous actions natively via the `RUNNING` status. In a Sequence node containing a `RUNNING` action $A_2$ at index 2 (out of 3), what happens when the Behavior Tree is ticked again on the next frame?

A) The Sequence resets and re-evaluates child $A_1$ from the beginning.  
B) The Sequence completely skips $A_1$ and $A_2$, directly ticking $A_3$.  
C) The Sequence bypasses $A_1$ (assuming it previously succeeded) and resumes ticking $A_2$.  
D) The Sequence throws a state-collision exception because actions cannot be asynchronous.  

---

#### **Q5. Decorators and Policy Enforcements**
You are designing an autonomous LLM-powered agentic workflow structured as a Behavior Tree. You need to ensure that a specific tool-calling action node cannot be executed more than 3 times to prevent infinite token loops. Which type of decorator node should you employ, and what is its primary mechanism?

A) A **Rate Limiter** decorator that introduces a time-based delay between ticks.  
B) A **Max Retries** decorator that halts and returns `FAILURE` once the child has failed a specified number of times.  
C) A **Cooldown** decorator that forces the tree to sleep after a `SUCCESS` state.  
D) A **Limit** decorator that tracks the total number of times a child returns `SUCCESS` or `FAILURE` and halts execution once the threshold is met.  

---
---

### **Answer Key & Examiner Notes:**

1. **A** | **Explanation:** A Sequence node fails immediately upon the first `FAILURE`. With memory enabled, the node remembers that $C_1$ failed (or rather, since it failed, the tree resets or halts, but standard stateful sequences remember running nodes; for a pure failure, the execution halts and returns failure. *Correction nuance:* Standard memory sequences remember `RUNNING` states, but a failure typically resets the sequence or returns failure. Looking strictly at the mechanics: A Sequence returns `FAILURE` as soon as $C_1$ fails. On the next tick, without a reset decorator, a standard memory sequence starts from the beginning ($C_1$). Thus, **A** is correct.
2. **B** | **Explanation:** A Selector iterates through its children until it finds one that succeeds (`SUCCESS`) or is running (`RUNNING`). It only moves to the next child if the current child fails (`FAILURE`). Therefore, $C$ is only reached if both $A$ and $B$ fail.
3. **B** | **Explanation:** The Inverter flips `SUCCESS` to `FAILURE`. The "Repeat Until Successful" decorator loops *until* it receives `SUCCESS` from its child. Because the Inverter keeps feeding it `FAILURE`, the outer decorator will continue ticking the subtree indefinitely.
4. **C** | **Explanation:** State retention in a memory-enabled Sequence allows the tree to remember which child returned `RUNNING`. It does not re-evaluate already-succeeded nodes ($A_1$), maintaining efficiency in reactive planning.
5. **D** | **Explanation:** A `Limit` decorator restricts the maximum number of times a child node can be ticked (or executed successfully/unsuccessfully), making it ideal for budget or loop-constraint management in agentic workflows.
```

## v2 | retrieval-augmented generation (RAG)

```text
**UNIVERSITY EXAMINATION**
**Degree:** B.Sc. Data Science and Artificial Intelligence (6th Semester)
**Course:** Agentic AI and Autonomous Systems
**Module:** Advanced Knowledge Retrieval & RAG Architectures
**Max Marks:** 25 (5 marks per question)
**Instructions:** Answer all questions. Each question carries 5 marks. There is only one correct option per question.

---

### **Q1. In the context of Agentic RAG workflows, how does Self-RAG fundamentally differ from traditional Naive RAG?**
A) Self-RAG relies entirely on a pre-trained vector database without utilizing an LLM for generation.  
B) Self-RAG incorporates special reflection tokens that allow the LLM to dynamically evaluate the relevance of retrieved documents, the factual accuracy of its own generation, and the utility of the output.  
C) Self-RAG completely eliminates the retriever component, replacing it with a massively expanded parametric memory in the LLM.  
D) Self-RAG uses reinforcement learning to update the weights of the vector database in real-time based on user feedback.  

---

### **Q2. You are designing an Agentic RAG system where an agent must handle complex, multi-hop queries that require gathering information from multiple distinct documents across different time periods. Which retrieval strategy and agentic pattern combination is most appropriate?**
A) A single-shot dense retrieval using a standard cosine similarity threshold, followed by greedy decoding.  
B) A Plan-and-Solve agent architecture that decomposes the query into sub-questions, executes iterative retrieval steps, and synthesizes the intermediate answers into a working memory graph.  
C) Keyword-based BM25 retrieval combined with a rigid prompt template that forbids the agent from making more than one external API call.  
D) Random sampling of chunks from the vector store until the context window of the LLM is fully saturated.  

---

### **Q3. When evaluating the performance of a production-grade Agentic RAG pipeline using the RAG Triad (Context Relevance, Groundedness, and Answer Relevance), a low "Groundedness" score typically indicates which of the following failure modes?**
A) The retriever is fetching documents that have low semantic similarity to the user’s original query.  
B) The LLM is generating responses that are factually unsupported by the retrieved context (hallucinating outside the provided knowledge base).  
C) The user query is too ambiguous for the agent to form a coherent execution plan.  
D) The embedding model is operating at too high a dimensionality, causing numerical instability in the vector space.  

---

### **Q4. GraphRAG approaches (such as those combining Knowledge Graphs with Vector RAG) are particularly advantageous over traditional chunk-based vector RAG for which of the following scenarios?**
A) Storing and retrieving unstructured, high-resolution image and video embeddings.  
B) Answering global, collection-level summarization queries that require synthesizing relationships and themes across an entire enterprise document corpus.  
C) Minimizing the storage footprint of raw text data by converting everything into binary bit-streams.  
D) Eliminating the need for any form of prompt engineering or system instructions.  

---

### **Q5. In an advanced Agentic RAG system featuring query transformation, what is the primary purpose of employing "Hypothetical Document Embeddings" (HyDE)?**
A) To compress the vector database by replacing real documents with synthetically generated placeholder vectors.  
B) To prompt the LLM to generate a hypothetical answer to the user query first, and then use the embedding of that *hypothetical answer* to retrieve real documents that share a similar semantic space.  
C) To encrypt sensitive user queries before they are sent to a third-party vector search engine.  
D) To automatically rewrite user queries to remove spelling errors and grammatical inconsistencies before tokenization.  

---
---

### **Answer Key & Brief Explanations (For Examiner Use Only):**

* **Q1: B** — Self-RAG uses critique/reflection tokens (like `[Retrieval]`, `[Relevant]`, `[Supported]`) to give the agent metacognitive control over when to retrieve and how to verify its outputs.
* **Q2: B** — Multi-hop and complex queries require iterative reasoning and planning (Plan-and-Solve / ReAct loops) where the agent breaks down the problem and chains multiple retrieval actions together.
* **Q3: B** — Groundedness measures whether the generated answer can be strictly inferred from the retrieved context. A low score means the model is hallucinating information not present in the sources.
* **Q4: B** — GraphRAG excels at global queries and traversing entity relationships, whereas standard vector RAG often struggles with holistic summarization across disparate documents.
* **Q5: B** — HyDE bridges the semantic gap between short, ambiguous queries and dense document chunks by generating a pseudo-document whose embedding often retrieves better semantic matches.
```

## v2 | PEAS descriptions of agents

```text
**Course:** Agentic AI (6th-Semester B.Sc. Data Science and Artificial Intelligence)  
**Examiner:** University Examination Board  
**Topic:** PEAS Descriptions of Agents  
**Instructions:** Answer all 5 questions. Each question carries equal weight. Select the *best* possible answer.

---

### **Question 1**
In the standard PEAS (Performance measure, Environment, Actuators, Sensors) framework for designing rational agents, what does the **Performance measure** primarily evaluate?

* A) The computational efficiency and time complexity of the agent’s underlying machine learning model.
* B) How successfully the agent achieves its desired objectives from an external, designer-defined perspective.
* C) The physical power consumption and hardware limitations of the agent's deployment platform.
* D) The speed and bandwidth with which the agent processes incoming sensor data streams.

---

### **Question 2**
Consider an autonomous drone designed to inspect high-voltage power lines. Which of the following sets represents the most accurate **Actuators** for this agent?

* A) LiDAR, high-definition RGB cameras, thermal sensors, and an IMU (Inertial Measurement Unit).
* B) Brushless motors for propulsion, gimbal-mounted cameras, an onboard emergency parachute, and directional warning speakers.
* C) Clear skies, high winds, electromagnetic interference, and physical power line obstacles.
* D) Minimizing inspection time, avoiding collisions, maximizing battery efficiency, and capturing clear anomaly images.

---

### **Question 3**
You are tasked with designing an AI agent that acts as an automated algorithmic stock trading bot in a volatile cryptocurrency exchange. Which of the following best describes the **Environment** for this PEAS model?

* A) Fully observable, deterministic, static, and discrete.
* B) Partially observable, stochastic, sequential, and continuous.
* C) Fully observable, deterministic, episodic, and static.
* D) Partially observable, deterministic, static, and discrete.

---

### **Question 4**
When defining a PEAS description for an **AI-driven Autonomous Healthcare Triage Nurse** in a hospital emergency room, which combination correctly maps to the **Sensors** component?

* A) Patient vital-sign monitors, electronic health record (EHR) database feeds, microphone for speech input, and optical cameras for visual assessment.
* B) Automated prescription dispensers, hospital PA system, electronic referral generators, and display monitors.
* C) Minimizing patient wait times, accurate severity classification, and adherence to clinical safety protocols.
* D) Emergency room layout, incoming ambulance telemetry, fluctuating patient influx, and hospital bed availability.

---

### **Question 5**
In the context of multi-agent reinforcement learning and autonomous systems, why is formulating a precise **PEAS** description considered a critical foundational step before implementing the agent architecture?

* A) It automatically eliminates the need for reward shaping by hardcoding the policy function directly into the sensors.
* B) It guarantees that the agent will achieve Artificial General Intelligence (AGI) by structuring the state space.
* C) It rigorously defines the agent's operational boundaries, optimization criteria, and interaction interfaces, preventing misalignment between the designer's intent and the agent's execution.
* D) It converts a partially observable Markov decision process (POMDP) into a purely supervised learning problem.

---
---

### **Answer Key & Examiner's Notes:**

1. **Answer: B**  
   *Explanation:* The performance measure evaluates the external success or utility of the agent's behavior, not its internal computational metrics.
2. **Answer: B**  
   *Explanation:* Actuators are the mechanisms by which the agent affects its environment (motors, speakers, gimbals). Option A lists sensors, C lists the environment, and D lists the performance measure.
3. **Answer: B**  
   *Explanation:* Crypto markets cannot be fully observed at any single instant (partially observable), are unpredictable (stochastic), depend on past actions (sequential/dynamic over time), and involve continuous price/time values.
4. **Answer: A**  
   *Explanation:* Sensors are how the agent perceives its environment (monitors, databases, mics, cameras). Option B lists actuators, C lists performance criteria, and D describes aspects of the environment.
5. **Answer: C**  
   *Explanation:* A PEAS description formally bounds the problem scope, ensuring that the objective function (Performance) aligns with how the agent interacts with and perceives the world.
```

## v2 | reactive versus deliberative agents

```text
**University Examination Paper**

**Degree:** B.Sc. Data Science and Artificial Intelligence  
**Semester:** 6th  
**Course Code & Title:** DS304 - Agentic AI: Architectures and Frameworks  
**Topic:** Reactive vs. Deliberative Agents  
**Instructions:** Answer all questions. Each question carries equal marks. Choose the *best* possible option.

---

### **Q1. Which of the following best characterizes a purely reactive agent architecture?**
A) It maintains an internal symbolic world model and uses planning algorithms to achieve long-term goals.  
B) It operates on a strict stimulus-response mapping without maintaining a persistent state or world model.  
C) It relies heavily on reinforcement learning to optimize a value function over extended episodes.  
D) It continuously updates a knowledge graph to reason through logical deductions before acting.  

**Correct Answer:** B  
*Examiner’s Rationale:* Purely reactive agents (such as subsumption architecture layers) act directly on current percepts without internal state, memory, or complex deliberation.

---

### **Q2. The primary drawback of deliberative agent architectures in highly dynamic, real-time environments is:**
A) Their inability to handle symbolic logic and predicate calculus.  
B) The "transduction problem," which is the difficulty of translating raw sensor data into symbolic representations.  
C) The high computational overhead and latency associated with searching large state spaces and generating plans.  
D) Their complete reliance on reflex rules, leading to myopic decision-making.  

**Correct Answer:** C  
*Examiner’s Rationale:* Deliberative agents require significant computational resources for planning and reasoning, making them notoriously slow and prone to failure in fast-paced, unpredictable environments where conditions change before a plan can be computed.

---

### **Q3. Hybrid agent architectures, such as the TouringMachines or InterRAP, were specifically designed to bridge the gap between reactive and deliberative agents by:**
A) Eliminating the need for any internal state while maximizing deep neural network training time.  
B) Layering a fast, low-level reactive subsystem for immediate survival with a slower, high-level deliberative subsystem for goal-directed planning.  
C) Replacing symbolic reasoning entirely with reactive stimulus-response loops to reduce latency.  
D) Using a centralized monolithic planner that occasionally delegates tasks to a reactive reflex engine.  

**Correct Answer:** B  
*Examiner’s Rationale:* Hybrid architectures combine the strengths of both paradigms: a reactive layer handles urgent, unexpected events to ensure real-time responsiveness, while a deliberative layer handles long-term strategic planning.

---

### **Q4. In the context of the classical Belief-Desire-Intention (BDI) architecture—a prominent model for deliberative agents—what does an "Intention" represent?**
A) The raw sensory inputs currently perceived by the agent's environment sensors.  
B) A set of all logically possible future states the agent *could* theoretically reach.  
C) The specific desires that the agent has permanently discarded due to resource constraints.  
D) A chosen subset of desires that the agent has committed to achieving and around which it builds plans.  

**Correct Answer:** D  
*Examiner’s Rationale:* In BDI theory, desires are potential states to achieve, but *intentions* are those desires that have been filtered and committed to, forming the basis for ongoing action and planning.

---

### **Q5. Consider an autonomous mobile robot navigating a crowded hallway that suddenly encounters a person stepping directly into its path. A reactive agent module handles this by executing an immediate stop-or-swerve reflex, whereas a deliberative module would typically:**
A) Ignore the person because they are not part of the initial global navigation goal.  
B) Re-evaluate the global path map, compute a new trajectory considering the dynamic obstacle, and update the plan.  
C) Terminate execution immediately to prevent a stack overflow in the symbolic reasoning engine.  
D) Convert the physical person into a purely random noise variable for a reinforcement learning baseline.  

**Correct Answer:** B  
*Examiner’s Rationale:* While a reactive layer handles the immediate collision-avoidance reflex, a deliberative layer processes the structural change to the environment, recalculates the long-term route, and updates the strategic plan.
```

## v3 | CrewAI processes (sequential and hierarchical)

```text
{"topic": "CrewAI Processes: Sequential and Hierarchical", "questions": [{"question": "In CrewAI, what is the default execution process used when no specific process is defined for a crew?", "options": ["Hierarchical process", "Sequential process", "Parallel execution process", "Event-driven process"], "answer": "Sequential process", "explanation": "CrewAI defaults to the sequential process, where tasks are executed one after another in the exact order they are listed.", "difficulty": "easy"},-{"question": "How does the hierarchical process in CrewAI manage task assignment and execution?", "options": ["Tasks are executed simultaneously by all agents without a manager.", "A designated manager agent delegates tasks to workers, reviews output, and synthesizes results.", "Tasks are handed off in a strict round-robin fashion regardless of agent roles.", "The system randomly assigns tasks to available agents based on token usage."], "answer": "A designated manager agent delegates tasks to workers, reviews output, and synthesizes results.", "explanation": "The hierarchical process relies on a manager agent (either custom or automatically spawned) to coordinate worker agents and oversee task completion.", "difficulty": "medium"},-{"question": "Which parameter is strictly required when initializing a hierarchical CrewAI crew that is not mandatory for a sequential crew?", "options": ["manager_llm", "verbose", "memory", "max_rpm"], "answer": "manager_llm", "explanation": "A hierarchical crew requires a language model for the manager agent (via manager_llm or a custom manager_agent) to coordinate the workflow.", "difficulty": "hard"},-{"question": "What is the primary role of the output of a preceding task in a CrewAI sequential process?", "options": ["It is permanently deleted to save context window space.", "It automatically becomes the input or context available to the next task in line.", "It triggers an immediate shutdown of the crew if it contains an error.", "It is sent directly to the user's terminal while bypassing subsequent tasks."], "answer": "It automatically becomes the input or context available to the next task in line.", "explanation": "In a sequential process, the output of each task flows naturally into the context of the subsequent tasks to maintain continuity.", "difficulty": "easy"},-{"question": "Which of the following best describes the structural difference between sequential and hierarchical processes in CrewAI?", "options": ["Sequential uses a manager-worker topology, while hierarchical uses a strict linear pipeline.", "Sequential operates as a linear chain of tasks, whereas hierarchical introduces a supervisory tier for delegation and quality control.", "Hierarchical processes do not allow agents to use tools, unlike sequential processes.", "Sequential processes can only have up to two agents, while hierarchical processes support unlimited agents."], "answer": "Sequential processes operate as a linear chain of tasks, whereas hierarchical processes introduce a supervisory tier for delegation and quality control.", "explanation": "Sequential is pipeline-based with tasks executed in order, while hierarchical introduces a manager to delegate and review work among agents.", "difficulty": "medium"}]}
```

## v3 | behavior trees (sequences, selectors and decorators)

```text
{
  "topic": "Behavior Trees in Agentic AI",
  "questions": [
    {
      "question": "What is the primary execution behavior of a Fallback (Selector) node when it encounters a child node that returns Running?",
      "options": [
        "It immediately fails the entire behavior tree.",
        "It stops execution and returns Running without evaluating subsequent children.",
        "It skips that child and proceeds to evaluate the next child.",
        "It resets the entire tree to its initial state."
      ],
      "answer": "It stops execution and returns Running without evaluating subsequent children.",
      "explanation": "A Selector node yields 'Running' to its parent when one of its children is currently executing, halting further evaluation until the next tick.",
      "difficulty": "easy"
    },
    {
      "question": "In a standard Sequence node, what happens if the second child returns Success, given that the first child also returned Success?",
      "options": [
        "The Sequence node immediately halts and returns Success.",
        "The Sequence node resets and starts over from the first child.",
        "The Sequence node proceeds to evaluate the third child (if any).",
        "The Sequence node returns Failure because it expects all children to execute simultaneously."
      ],
      "answer": "The Sequence node proceeds to evaluate the third child (if any).",
      "explanation": "A Sequence node iterates through its children from left to right as long as they return Success, moving to the next child until one fails, runs, or all succeed.",
      "difficulty": "easy"
    },
    {
      "question": "How does a Reactive Selector (also known as a Priority Selector with memory vs without memory) differ fundamentally from a non-reactive Fallback node?",
      "options": [
        "A reactive selector never forgets previously successful children.",
        "A reactive selector re-evaluates all children from the beginning on every tick, regardless of previously running nodes.",
        "A reactive selector only executes children that have a higher priority than the currently running task.",
        "A reactive selector converts Failure states into Success states automatically."
      ],
      "answer": "A reactive selector re-evaluates all children from the beginning on every tick, regardless of previously running nodes.",
      "explanation": "Reactive selectors check higher-priority conditions on every tick, allowing agents to interrupt lower-priority tasks immediately when a better opportunity arises.",
      "difficulty": "medium"
    },
    {
      "question": "Consider a Decorator node configured as a 'Inverter' (or Not). If its single child node returns Success, what status does the Inverter decorator return to its parent?",
      "options": [
        "Success",
        "Failure",
        "Running",
        "Error"
      ],
      "answer": "Failure",
      "explanation": "An Inverter decorator flips the result of its child; thus, a Success becomes a Failure, and vice versa.",
      "difficulty": "medium"
    },
    {
      "question": "You are designing an agent that must retry a failing action up to 3 times before finally returning Failure. Which combination of nodes is architecturally correct?",
      "options": [
        "A Sequence node containing the action node repeated 3 times.",
        "A Fallback node with a Retry Decorator wrapped around the action node.",
        "A Retry Decorator (with a limit of 3) wrapped around the action node.",
        "An Inverter Decorator wrapped around a Sequence of 3 action nodes."
      ],
      "answer": "A Retry Decorator (with a limit of 3) wrapped around the action node.",
      "explanation": "A Retry decorator explicitly catches Failure status from its child and re-executes it up to a specified limit before propagating the Failure upwards.",
      "difficulty": "hard"
    }
  ]
}
```

## v3 | retrieval-augmented generation (RAG)

```text
{
  "topic": "Retrieval-Augmented Generation (RAG)",
  "questions": [
    {
      "question": "What is the primary purpose of integrating retrieval into a generative language model architecture?",
      "options": [
        "To fine-tune the model's core weights on domain-specific corpora permanently",
        "To provide external, up-to-date context and reduce hallucinations during generation",
        "To compress the input prompt size before it reaches the transformer layers",
        "To eliminate the need for any pre-training phase in large language models"
      ],
      "answer": "To provide external, up-to-date context and reduce hallucinations during generation",
      "explanation": "RAG enhances generative models by fetching relevant external knowledge at inference time, grounding responses and mitigating hallucinations.",
      "difficulty": "easy"
    },
    {
      "question": "In a standard Agentic RAG pipeline, which component is typically responsible for converting user queries and document chunks into dense vector representations?",
      "options": [
        "A transformer-based cross-encoder reranker",
        "A sequence-to-sequence summarization model",
        "An embedding model",
        "A token classification parser"
      ],
      "answer": "An embedding model",
      "explanation": "Embedding models map both text queries and documents into a shared vector space to enable semantic similarity search.",
      "difficulty": "easy"
    },
    {
      "question": "When implementing hybrid search in a retrieval system for RAG, what two distinct search paradigms are typically combined?",
      "options": [
        "Sparse keyword-based search (e.g., BM25) and dense vector similarity search",
        "Supervised classification and unsupervised clustering",
        "Forward-pass autoregression and backward-pass gradient clipping",
        "Rule-based regex matching and deep reinforcement learning policy rollout"
      ],
      "answer": "Sparse keyword-based search (e.g., BM25) and dense vector similarity search",
      "explanation": "Hybrid search leverages the exact keyword matching of sparse algorithms (like BM25) alongside the semantic understanding of dense vector search.",
      "difficulty": "medium"
    },
    {
      "question": "What is a primary limitation of the traditional 'Naïve RAG' approach when handling complex, multi-hop reasoning questions?",
      "options": [
        "It requires continuous online backpropagation updates to the generator weights.",
        "It fails because a single retrieval step often misses necessary interconnected context spread across multiple documents.",
        "It suffers from infinite generation loops due to lack of a stop token.",
        "It only supports unstructured audio inputs and cannot parse textual data."
      ],
      "answer": "It fails because a single retrieval step often misses necessary interconnected context spread across multiple documents.",
      "difficulty": "medium"
    },
    {
      "question": "How do advanced Agentic RAG frameworks (such as Self-RAG or Corrective RAG) dynamically handle retrieved documents before passing them to the generator?",
      "options": [
        "By routing all documents through a fixed-size context window via random downsampling",
        "By using a critic/evaluation model to assess relevance, filter out noise, and trigger supplementary web searches if needed",
        "By instantly executing weight updates via gradient descent using the retrieved text as pseudo-labels",
        "By compressing the vectors using PCA and discarding all text metadata to save memory"
      ],
      "answer": "By using a critic/evaluation model to assess relevance, filter out noise, and trigger supplementary web searches if needed",
      "explanation": "Agentic RAG introduces feedback loops where a critic evaluates retrieved chunks, discards irrelevant ones, and dynamically decides if further retrieval is necessary.",
      "difficulty": "hard"
    }
  ]
}
```

## v3 | PEAS descriptions of agents

```text
{
  "topic": "PEAS Descriptions of Agents in Agentic AI",
  "questions": [
    {
      "question": "In the PEAS framework for an automated taxi driver, what does the 'Actuators' component represent?",
      "options": [
        "Sensors and cameras fitted on the roof",
        "Steering wheel, accelerator, brakes, and signal lights",
        "Safety, passenger comfort, and fuel efficiency",
        "Road conditions, pedestrians, and traffic lights"
      ],
      "answer": "Steering wheel, accelerator, brakes, and signal lights",
      "explanation": "Actuators are the mechanisms the agent uses to exert physical action on the environment.",
      "difficulty": "easy"
    },
    {
      "question": "When designing a PEAS description for an autonomous medical diagnosis system, which of the following best represents the 'Environment'?",
      "options": [
        "Patient health records, hospital databases, and live patient vitals",
        "Doctors, nurses, hospital rooms, and medical bills",
        "Diagnostic accuracy, treatment speed, and patient survival rate",
        "Display screens, recommendation printers, and drug dispensers"
      ],
      "answer": "Patient health records, hospital databases, and live patient vitals",
      "explanation": "The environment is the external world through which the agent moves and from which it receives inputs.",
      "difficulty": "medium"
    },
    {
      "question": "For a web-scraping price comparison agent, what should be categorized under 'Sensors'?",
      "options": [
        "Network bandwidth and CPU usage of the host machine",
        "HTML parsers, API endpoints, and web page loaders",
        "HTTP requests sent to target e-commerce websites",
        "Total money saved for the user and execution speed"
      ],
      "answer": "HTML parsers, API endpoints, and web page loaders",
      "explanation": "Sensors define how the agent perceives its environment, which in software agents includes incoming data streams and web interfaces.",
      "difficulty": "medium"
    },
    {
      "question": "Why is it important to define the 'Performance measure' separately from the 'Environment' in a PEAS description?",
      "options": [
        "To ensure the agent has enough memory to store training data",
        "To evaluate the success of the agent's behavior objectively from an external viewpoint rather than the agent's internal state",
        "To determine which programming language should be used for implementation",
        "To list the physical hardware components required for deployment"
      ],
      "answer": "To evaluate the success of the agent's behavior objectively from an external viewpoint rather than the agent's internal state",
      "explanation": "The performance measure sets the criteria for success, serving as an objective evaluation metric independent of the agent's internal mechanisms.",
      "difficulty": "hard"
    },
    {
      "question": "In the PEAS framework for an interactive chess-playing agent, what constitutes the 'Actuators'?",
      "options": [
        "The game board, clock, and opponent's moves",
        "Winning the game, minimizing move time, and capturing pieces",
        "The screen display and mouse/keyboard inputs used to make moves",
        "Software routines that execute legal chess moves on the board interface"
      ],
      "answer": "Software routines that execute legal chess moves on the board interface",
      "explanation": "In software agents like a chess player, actuators are the mechanisms to output decisions, such as placing a piece on the virtual board.",
      "difficulty": "easy"
    }
  ]
}
```

## v3 | reactive versus deliberative agents

```text
{
  "topic": "Reactive versus Deliberative Agents",
  "questions": [
    {
      "question": "Which of the following best defines a purely reactive agent?",
      "options": [
        "An agent that maintains a complex internal world model to plan future actions.",
        "An agent that selects actions based solely on the current percept, using condition-action rules.",
        "An agent that relies entirely on deep reinforcement learning with long-term episodic memory.",
        "An agent that communicates its internal goals to other agents before executing a task."
      ],
      "answer": "An agent that selects actions based solely on the current percept, using condition-action rules.",
      "explanation": "Purely reactive agents operate on a direct stimulus-response mechanism without maintaining internal state or history.",
      "difficulty": "easy"
    },
    {
      "question": "What is a primary limitation of purely reactive architectures in complex environments?",
      "options": [
        "They suffer from high computational overhead during deliberation phases.",
        "They require massive amounts of labeled training data for every possible state.",
        "They struggle in partially observable environments because they lack memory of past percepts.",
        "They are inherently incapable of executing low-level motor commands."
      ],
      "answer": "They struggle in partially observable environments because they lack memory of past percepts.",
      "explanation": "Without an internal state to track historical information, reactive agents cannot effectively handle environments where the current percept is incomplete.",
      "difficulty": "medium"
    },
    {
      "question": "In the context of agent architectures, what distinguishes a deliberative agent from a reactive one?",
      "options": [
        "Deliberative agents use symbolic reasoning and maintain an internal world model to plan ahead.",
        "Deliberative agents are strictly hardcoded and cannot adapt to dynamic environments.",
        "Deliberative agents operate entirely asynchronously without any sensory input.",
        "Deliberative agents do not use utility functions or goals."
      ],
      "answer": "Deliberative agents use symbolic reasoning and maintain an internal world model to plan ahead.",
      "explanation": "Deliberative agents (such as Belief-Desire-Intention agents) explicitly reason about goals and future states using an internal model.",
      "difficulty": "easy"
    },
    {
      "question": "What is the primary motivation for introducing hybrid agent architectures?",
      "options": [
        "To completely eliminate the need for any sensory input processing.",
        "To combine the speed and survival capabilities of reactive layers with the goal-directed planning of deliberative layers.",
        "To reduce the system memory footprint to zero by outsourcing computation to the cloud.",
        "To replace all machine learning algorithms with deterministic lookup tables."
      ],
      "answer": "To combine the speed and survival capabilities of reactive layers with the goal-directed planning of deliberative layers.",
      "explanation": "Hybrid architectures leverage reactive components for fast, real-time responses to emergencies while utilizing deliberative layers for long-term strategic planning.",
      "difficulty": "medium"
    },
    {
      "question": "Which architectural challenge is most prominent when integrating a deliberative reasoning layer on top of a reactive layer in a real-time robotic system?",
      "options": [
        "Ensuring that the slow, deliberative planning cycle does not conflict with or override the fast, time-critical safety responses of the reactive layer.",
        "Preventing the reactive layer from constantly modifying the source code of the deliberative planner at runtime.",
        "Eliminating the requirement for any communication bus between the hardware actuators and software layers.",
        "Ensuring the deliberative layer runs at a strictly higher frequency than the reactive sensors."
      ],
      "answer": "Ensuring that the slow, deliberative planning cycle does not conflict with or override the fast, time-critical safety responses of the reactive layer.",
      "explanation": "The speed mismatch between slow deliberative planning and fast reactive execution is a central coordination problem in hybrid agent design.",
      "difficulty": "hard"
    }
  ]
}
```

## v4 | CrewAI processes (sequential and hierarchical)

```text
{
  "topic": "CrewAI Processes: Sequential and Hierarchical",
  "questions": [
    {
      "question": "In CrewAI, what is the default execution process when a new crew is instantiated without specifying a process type?",
      "options": [
        "Hierarchical process",
        "Sequential process",
        "Concurrent process",
        "Autonomous consensus process"
      ],
      "answer": "Sequential process",
      "explanation": "CrewAI defaults to a sequential process where tasks are executed one after another in a linear order.",
      "difficulty": "easy"
    },
    {
      "question": "How does the Hierarchical process in CrewAI manage task delegation and execution among agents?",
      "options": [
        "Tasks are executed simultaneously and results are merged via voting.",
        "A designated manager agent plans tasks, delegates them to coworkers, and validates outputs.",
        "Agents bid for tasks using an internal auction mechanism based on their current load.",
        "Tasks are hard-coded into a directed acyclic graph that agents must follow blindly."
      ],
      "answer": "A designated manager agent plans tasks, delegates them to coworkers, and validates outputs.",
      "explanation": "The hierarchical process relies on a manager agent (either custom or built-in using LLMs) to coordinate the crew's workflow.",
      "difficulty": "medium"
    },
    {
      "question": "What is a mandatory requirement when configuring a CrewAI crew to use a Hierarchical process?",
      "options": [
        "Defining a custom manager_llm or manager_agent to oversee the workflow",
        "Setting the maximum execution time to under 60 seconds",
        "Ensuring all agents belong to the exact same department category",
        "Writing all task descriptions in strict JSON format"
      ],
      "answer": "Defining a custom manager_llm or manager_agent to oversee the workflow",
      "explanation": "A hierarchical crew needs a manager (or a model configuration to create one) to coordinate the hierarchical structure.",
      "difficulty": "medium"
    },
    {
      "question": "Which of the following best describes how information flows between tasks in a CrewAI Sequential process?",
      "options": [
        "Every agent shares a global mutable database updated in real-time.",
        "The output of each task automatically becomes the context/input for the immediately succeeding task.",
        "Tasks operate completely in isolation and only communicate at the very end.",
        "Agents must explicitly call an API endpoint to fetch previous task outputs."
      ],
      "answer": "The output of each task automatically becomes the context/input for the immediately succeeding task.",
      "explanation": "In a sequential process, CrewAI passes the output of a completed task downstream to serve as context for subsequent tasks.",
      "difficulty": "easy"
    },
    {
      "question": "In a deeply complex CrewAI hierarchical setup with multiple sub-agents, how does the system prevent infinite delegation loops by the manager agent?",
      "options": [
        "By enforcing a strict timeout limit at the crew level only",
        "By utilizing internal guardrails and stop tokens within the manager's prompt template and task evaluation loops",
        "By terminating the Python script automatically after 10 steps",
        "By forcing agents to use a random number generator to skip steps"
      ],
      "answer": "By utilizing internal guardrails and stop tokens within the manager's prompt template and task evaluation loops",
      "explanation": "CrewAI's manager implementation uses structured prompting and execution guardrails to keep delegation focused and prevent infinite loops.",
      "difficulty": "hard"
    }
  ]
}
```

## v4 | behavior trees (sequences, selectors and decorators)

```text
{
  "topic": "Behavior Trees in Agentic AI",
  "questions": [
    {
      "question": "What is the primary execution rule for a Selector node in a behavior tree?",
      "options": [
        "It executes all children in order until one succeeds, and returns success.",
        "It executes all children concurrently and succeeds only if all succeed.",
        "It executes children in order until one fails, and returns failure.",
        "It randomly selects a child to execute on every tick."
      ],
      "answer": "It executes all children in order until one succeeds, and returns success.",
      "explanation": "A Selector node (fallback) iterates through its children from left to right, returning success immediately upon the first successful child.",
      "difficulty": "easy"
    },
    {
      "question": "How does a Sequence node behave when one of its children returns a Running status?",
      "options": [
        "It ignores the running child, treats it as a failure, and moves to the next node.",
        "It halts execution and immediately returns Running up the tree.",
        "It restarts the entire sequence from the first child on the next tick.",
        "It treats the running child as a success and continues execution."
      ],
      "answer": "It halts execution and immediately returns Running up the tree.",
      "explanation": "When a child of a Sequence returns Running, the Sequence pauses and propagates Running upward, resuming from that same child on subsequent ticks.",
      "difficulty": "medium"
    },
    {
      "question": "Which decorator node is best suited to implement a retry mechanism for an unstable action like an API call?",
      "options": [
        "Inverter Decorator",
        "Succeeder Decorator",
        "Repeat Decorator",
        "Rate Limiter Decorator"
      ],
      "answer": "Repeat Decorator",
      "explanation": "A Repeat decorator (or Retry until success variant) re-executes its child node a set number of times or until a specific status is returned.",
      "difficulty": "medium"
    },
    {
      "question": "In a behavior tree, what does a leaf node typically represent?",
      "options": [
        "A conditional check or a concrete execution action",
        "A routing mechanism that controls traversal flow",
        "A parallel process that spawns multiple sub-trees",
        "A memory buffer storing historical states"
      ],
      "answer": "A conditional check or a concrete execution action",
      "explanation": "Leaf nodes consist of conditions (checks) and actions (executables), sitting at the bottom of the tree as the actual work units.",
      "difficulty": "easy"
    },
    {
      "question": "Consider a Selector node with three children: C1 (fails), C2 (returns Running), and C3 (succeeds). If this Selector is ticked, what status does it return and which children are ticked?",
      "options": [
        "Returns Running; C1, C2, and C3 are all ticked.",
        "Returns Success; C1 is ticked, C2 is ticked, and C3 is ticked.",
        "Returns Running; C1 is ticked and C2 is ticked, but C3 is not ticked.",
        "Returns Failure; C1 and C2 are ticked, but C3 is skipped."
      ],
      "answer": "Returns Running; C1 is ticked and C2 is ticked, but C3 is not ticked.",
      "explanation": "C1 fails so C2 is ticked and returns Running; the Selector stops there, returns Running, and does not reach C3 on this tick.",
      "difficulty": "hard"
    }
  ]
}
```

## v4 | retrieval-augmented generation (RAG)

```text
{
  "topic": "Retrieval-Augmented Generation (RAG)",
  "questions": [
    {
      "question": "What is the primary purpose of integrating retrieval into a generative language model (RAG)?",
      "options": [
        "To compress the size of the neural network weights",
        "To provide external, factual knowledge beyond the model's training data",
        "To replace the need for prompt engineering completely",
        "To speed up the text generation token rate"
      ],
      "answer": "To provide external, factual knowledge beyond the model's training data",
      "explanation": "RAG bridges the gap between static model weights and dynamic external data sources to reduce hallucinations.",
      "difficulty": "easy"
    },
    {
      "question": "In a standard RAG pipeline, which component is typically responsible for converting documents into dense vector representations?",
      "options": [
        "A transformer-based cross-encoder",
        "A generative language model like GPT-4",
        "An embedding model",
        "A tokenization parser"
      ],
      "answer": "An embedding model",
      "explanation": "Embedding models map text chunks into high-dimensional vector spaces where semantic similarity can be computed.",
      "difficulty": "easy"
    },
    {
      "question": "What is a major limitation of using naive top-$k$ similarity search in RAG when dealing with long, multi-topic documents?",
      "options": [
        "It requires fine-tuning the base LLM on every query",
        "It completely ignores vector database indexing structures",
        "It retrieves irrelevant context or misses crucial information if chunks are split poorly",
        "It prevents the generation of natural-sounding sentences"
      ],
      "answer": "It retrieves irrelevant context or misses crucial information if chunks are split poorly",
      "explanation": "Naive chunking can break semantic boundaries, leading to fragmented context retrieval that hurts generation quality.",
      "difficulty": "medium"
    },
    {
      "question": "How does Advanced RAG with a 're-ranking' step differ from standard RAG?",
      "options": [
        "It eliminates the need for a vector database by using graph databases instead",
        "It uses a more powerful scoring model to re-order the retrieved chunks based on relevance before passing them to the generator",
        "It generates answers first and then retrieves documents to validate them",
        "It replaces the vector embeddings with keyword-based BM25 permanently"
      ],
      "answer": "It uses a more powerful scoring model to re-order the retrieved chunks based on relevance before passing them to the generator",
      "explanation": "Re-rankers (like cross-encoders) process the query and top retrieved documents jointly to filter out noise before the LLM step.",
      "difficulty": "medium"
    },
    {
      "question": "When implementing Corrective RAG (CRAG) or Self-RAG, what mechanism is introduced to handle retrieved documents of low quality?",
      "options": [
        "An automated feedback loop that evaluates retrieval utility and can trigger web searches or knowledge refinement",
        "A hard system crash that halts generation when cosine similarity falls below 0.5",
        "A mandatory gradient descent update on the frozen LLM parameters",
        "An adversarial discriminator that penalizes the embedding space"
      ],
      "answer": "An automated feedback loop that evaluates retrieval utility and can trigger web searches or knowledge refinement",
      "explanation": "Self-corrective architectures assess the relevance of retrieved content on-the-fly to dynamically adjust the generation strategy.",
      "difficulty": "hard"
    }
  ]
}
```

## v4 | PEAS descriptions of agents

```text
{"topic": "PEAS Descriptions of Agents", "questions": [{"question": "In the PEAS framework for an automated taxi driver, what does the 'A' stand for and what does it typically represent?", "options": ["Actuators; steering, accelerator, brake, and signal", "Agents; the autonomous car itself", "Actions; driving forward, turning, and stopping", "Assessment; evaluating road safety conditions"], "answer": "Actuators; steering, accelerator, brake, and signal", "explanation": "Actuators are the mechanisms by which the agent affects the environment, such as the steering wheel and brakes.", "difficulty": "easy"},}, {"question": "When defining a PEAS description for an interactive online medical diagnosis chatbot, which of the following best represents the 'Environment'?", "options": ["Patients, chat interface, medical database, and symptom inputs", "The diagnostic accuracy score and response time", "Text generation models and symptom-checking algorithms", "The chatbot software running on a cloud server"], "answer": "Patients, chat interface, medical database, and symptom inputs", "explanation": "The environment consists of everything outside the agent that it interacts with, including users, interfaces, and external data sources.", "difficulty": "medium"},}, {"question": "For an automated chess-playing agent, what constitutes the 'Sensors' in its PEAS description?", "options": ["The internal heuristic evaluation function and search algorithms", "The board state, move history, and opponent's transmitted moves", "The display screen and the clock timer", "The robotic arm used to physically move the chess pieces"], "answer": "The board state, move history, and opponent's transmitted moves", "explanation": "Sensors are how the agent perceives its environment, which in digital games includes the current game state and inputs from the opponent.", "difficulty": "medium"},}, {"question": "Consider an autonomous drone designed for reforestation that flies over terrain and drops seed pods. Which of the following accurately captures its 'Actuators'?", "options": ["GPS receiver, LIDAR, and optical cameras", "Seed release mechanism, rotor motors, and onboard camera gimbal", "Terrain map, wind speed sensor, and battery level monitor", "Flight path planner and collision avoidance software"], "answer": "Seed release mechanism, rotor motors, and onboard camera gimbal", "explanation": "Actuators are the physical components (like motors and release mechanisms) that allow the drone to take action upon the environment.", "difficulty": "easy"},}, {"question": "When designing a multi-agent automated stock trading system, why is defining the 'Environment' often more challenging than for a single-agent vacuum cleaner?", "options": ["Because the environment is partially observable, stochastic, and dynamic due to other agents and market forces", "Because the actuators cannot directly modify the market prices, only place orders", "Because the performance measure must constantly adapt to changing monetary currencies", "Because the sensors are entirely restricted to historical numerical data rather than real-time feeds"], "answer": "Because the environment is partially observable, stochastic, and dynamic due to other agents and market forces", "explanation": "Multi-agent and competitive domains introduce complexity because other agents actively change the environment, making it dynamic and multi-agent.", "difficulty": "hard"}]}
```

## v4 | reactive versus deliberative agents

```text
{
  "topic": "Reactive versus Deliberative Agents",
  "questions": [
    {
      "question": "Which of the following best characterizes a purely reactive agent?",
      "options": [
        "It maintains an internal world model and plans sequences of actions.",
        "It selects actions based on current percepts using condition-action rules.",
        "It relies heavily on reinforcement learning with deep neural networks for long-term strategy.",
        "It uses symbolic reasoning to solve complex multi-step theorem proving tasks."
      ],
      "answer": "It selects actions based on current percepts using condition-action rules.",
      "explanation": "Purely reactive agents operate on a direct mapping from situations to actions without maintaining a complex internal state or planning.",
      "difficulty": "easy"
    },
    {
      "question": "What is the primary limitation of deliberative agents in dynamic, real-time environments?",
      "options": [
        "They cannot process natural language inputs effectively.",
        "They suffer from the frame problem and high computational overhead for planning.",
        "They completely lack the ability to store historical data.",
        "They are unable to utilize heuristic search algorithms."
      ],
      "answer": "They suffer from the frame problem and high computational overhead for planning.",
      "explanation": "Deliberative agents build and update internal models, which can be computationally expensive and too slow for fast-paced, real-time changes.",
      "difficulty": "medium"
    },
    {
      "question": "Which architectural paradigm successfully combines the fast response of reactive agents with the long-term planning of deliberative agents?",
      "options": [
        "Monolithic deliberative architecture",
        "Pure stimulus-response behaviorism",
        "Hybrid agent architecture",
        "Stateless functional architecture"
      ],
      "answer": "Hybrid agent architecture",
      "explanation": "Hybrid architectures typically use a layered approach, coupling a reactive layer for immediate threats with a deliberative layer for goal-oriented planning.",
      "difficulty": "easy"
    },
    {
      "question": "In the context of reactive agents, what is the main risk associated with having no internal state?",
      "options": [
        "They require excessive memory storage on edge devices.",
        "They can easily fall into infinite loops when encountering ambiguous environments.",
        "They cannot execute basic arithmetic operations.",
        "They are vulnerable to catastrophic forgetting during backpropagation."
      ],
      "answer": "They can easily fall into infinite loops when encountering ambiguous environments.",
      "explanation": "Without internal state or history, a purely reactive agent may repeatedly execute the same action if the current percept does not change despite its previous move.",
      "difficulty": "medium"
    },
    {
      "question": "How does a deliberative agent typically handle the 'transduction' bottleneck when interfacing with complex real-world sensors?",
      "options": [
        "By bypassing the sensor layer entirely through direct neural telepathy",
        "By converting continuous, raw sensory data into symbolic representations suitable for logical reasoning",
        "By converting high-level goals into raw voltage signals without feedback loops",
        "By ignoring symbolic logic and relying strictly on reactive reflex arcs"
      ],
      "answer": "By converting continuous, raw sensory data into symbolic representations suitable for logical reasoning",
      "explanation": "Deliberative agents require transduction to bridge the gap between continuous physical percepts and the discrete symbols used in symbolic AI planning.",
      "difficulty": "hard"
    }
  ]
}
```

## v5 | CrewAI processes (sequential and hierarchical)

```text
{
  "topic": "CrewAI Processes",
  "questions": [
    {
      "question": "In CrewAI, what is the primary characteristic of a sequential process?",
      "options": [
        "Tasks are executed concurrently across all available agents",
        "Tasks are executed one after the other in a predefined order",
        "Agents negotiate dynamically to determine who takes the next task",
        "Tasks are assigned entirely at random without a manager"
      ],
      "answer": "Tasks are executed one after the other in a predefined order",
      "explanation": "A sequential process ensures that tasks flow in a strict, linear order defined by the developer.",
      "difficulty": "easy"
    },
    {
      "question": "Which component is strictly required to orchestrate a hierarchical process in CrewAI?",
      "options": [
        "A human-in-the-loop validation step",
        "A vector database for long-term memory",
        "A manager agent to delegate tasks",
        "An external LLM router API"
      ],
      "answer": "A manager agent to delegate tasks",
      "explanation": "Hierarchical processes require a manager agent (or a designated LLM) to coordinate and delegate tasks among the workers.",
      "difficulty": "easy"
    },
    {
      "question": "How does the manager agent in a CrewAI hierarchical process typically assign tasks to worker agents?",
      "options": [
        "Using a round-robin scheduling algorithm",
        "By broadcasting the task to all agents simultaneously",
        "By evaluating agent descriptions and delegating based on capability",
        "By relying on a hardcoded static workflow configuration file"
      ],
      "answer": "By evaluating agent descriptions and delegating based on capability",
      "explanation": "The manager LLM reviews the goals and backstories of the available crew members to delegate the current subtask to the most suitable agent.",
      "difficulty": "medium"
    },
    {
      "question": "When configuring a hierarchical process in CrewAI, what happens if you do not explicitly provide a manager_llm or a custom manager_agent?",
      "options": [
        "CrewAI automatically falls back to a sequential process",
        "CrewAI throws a configuration error because a manager is mandatory",
        "CrewAI uses the default OpenAI model as the manager",
        "The crew runs in parallel mode instead"
      ],
      "answer": "CrewAI uses the default OpenAI model as the manager",
      "explanation": "If no manager LLM is explicitly defined, CrewAI defaults to using OpenAI's standard model to act as the hierarchical manager.",
      "difficulty": "medium"
    },
    {
      "question": "In a complex CrewAI workflow utilizing a sequential process, how does output pass from one task to the next?",
      "options": [
        "It is stored in a shared global database accessible via SQL queries",
        "It is automatically appended as context to the input of the subsequent task",
        "It must be explicitly printed to stdout and parsed by the next agent's tool",
        "It is discarded unless explicitly saved to a local file by the agent"
      ],
      "answer": "It is automatically appended as context to the input of the subsequent task",
      "explanation": "CrewAI's sequential process automatically injects the output of completed tasks as context into the execution flow of downstream tasks.",
      "difficulty": "hard"
    }
  ]
}
```

## v5 | behavior trees (sequences, selectors and decorators)

```text
{
  "topic": "Behavior Trees in Agentic AI",
  "questions": [
    {
      "question": "What is the primary execution behavior of a Sequence node in a behavior tree when one of its children returns SUCCESS?",
      "options": [
        "It halts execution and returns SUCCESS immediately.",
        "It proceeds to execute the next child node in order.",
        "It loops back and re-executes the first child node.",
        "It reverses execution to the previous child node."
      ],
      "answer": "It proceeds to execute the next child node in order.",
      "explanation": "A Sequence node runs its children sequentially from left to right as long as they return SUCCESS, moving to the next child upon success.",
      "difficulty": "easy"
    },
    {
      "question": "How does a Selector (Fallback) node behave when one of its children returns SUCCESS?",
      "options": [
        "It continues executing the remaining child nodes.",
        "It returns FAILURE to the parent node.",
        "It halts execution and returns SUCCESS to its parent immediately.",
        "It forces a reset of the entire behavior tree."
      ],
      "answer": "It halts execution and returns SUCCESS to its parent immediately.",
      "explanation": "A Selector node tries children one by one and short-circuits with SUCCESS as soon as any child succeeds.",
      "difficulty": "easy"
    },
    {
      "question": "In a behavior tree, what is the standard behavior of an Inverter decorator node if its child returns SUCCESS?",
      "options": [
        "It returns SUCCESS.",
        "It returns RUNNING.",
        "It returns FAILURE.",
        "It crashes the tree."
      ],
      "answer": "It returns FAILURE.",
      "explanation": "An Inverter decorator negates the result of its child, turning SUCCESS into FAILURE and vice versa.",
      "difficulty": "medium"
    },
    {
      "question": "Consider a Sequence node containing three children (A, B, C) where A returns SUCCESS, B returns RUNNING, and C has not yet executed. What does the Sequence node return to its parent?",
      "options": [
        "SUCCESS",
        "FAILURE",
        "RUNNING",
        "ERROR"
      ],
      "answer": "RUNNING",
      "explanation": "If a child returns RUNNING, the Sequence halts further evaluation and returns RUNNING, resuming from that child on the next tick.",
      "difficulty": "medium"
    },
    {
      "question": "You need to implement a behavior that repeatedly ticks a child node until it returns FAILURE, at which point the decorator itself returns SUCCESS. Which decorator pattern best achieves this?",
      "options": [
        "A Repeat Until Fail decorator",
        "An Inverter decorator combined with a Force Success decorator",
        "A Succeeder decorator wrapping a Retry decorator",
        "A Time-out decorator with zero tolerance"
      ],
      "answer": "A Repeat Until Fail decorator",
      "explanation": "A Repeat Until Fail decorator keeps executing its child until the child fails, converting that final failure into a success for the parent.",
      "difficulty": "hard"
    }
  ]
}
```

## v5 | retrieval-augmented generation (RAG)

```text
{
  "topic": "Retrieval-Augmented Generation (RAG)",
  "questions": [
    {
      "question": "What is the primary purpose of integrating retrieval into a generative language model architecture?",
      "options": [
        "To compress the size of the neural network weights",
        "To provide external, up-to-date knowledge beyond the model's training data",
        "To replace the need for the transformer attention mechanism",
        "To increase the token generation speed during inference"
      ],
      "answer": "To provide external, up-to-date knowledge beyond the model's training data",
      "explanation": "RAG bridges the gap between static model weights and dynamic, external data sources by retrieving relevant documents to ground the generation.",
      "difficulty": "easy"
    },
    {
      "question": "In a standard RAG pipeline, which component is responsible for turning the retrieved text chunks and the user query into a coherent response?",
      "options": [
        "The retriever",
        "The vector database",
        "The generator (LLM)",
        "The reranker"
      ],
      "answer": "The generator (LLM)",
      "explanation": "The generator takes the prompt augmented with retrieved context and synthesizes the final answer.",
      "difficulty": "easy"
    },
    {
      "question": "Why is a cross-encoder model often preferred over a bi-encoder model specifically for the reranking stage in advanced RAG?",
      "options": [
        "Cross-encoders are significantly faster for large-scale initial document retrieval.",
        "Cross-encoders evaluate the query and document jointly, capturing finer semantic interactions at the cost of higher computation.",
        "Cross-encoders do not require any training data and rely purely on lexical matching.",
        "Cross-encoders compress vector embeddings into binary codes to save memory."
      ],
      "answer": "Cross-encoders evaluate the query and document jointly, capturing finer semantic interactions at the cost of higher computation.",
      "explanation": "By processing the query and document together through self-attention, cross-encoders achieve higher accuracy in relevance scoring compared to independent bi-encoder embeddings.",
      "difficulty": "medium"
    },
    {
      "question": "What is a major failure mode known as 'lost in the middle' in RAG systems?",
      "options": [
        "The retriever fails to find any documents matching the user query's embedding.",
        "The LLM tends to ignore relevant information placed in the middle of a long context window, focusing mostly on the beginning and end.",
        "The vector database runs out of RAM during similarity search.",
        "The generation process halts prematurely due to token limit violations."
      ],
      "answer": "The LLM tends to ignore relevant information placed in the middle of a long context window, focusing mostly on the beginning and end.",
      "explanation": "Transformer architectures often exhibit recency and primacy biases, meaning context placed in the middle of extensive retrieved text is frequently underutilized.",
      "difficulty": "medium"
    },
    {
      "question": "How does Self-RAG mitigate the hallucination problem in standard generation?",
      "options": [
        "By training the generator to dynamically output special reflection tokens that evaluate its own retrieval necessity and output accuracy",
        "By completely bypassing the retriever when confidence scores exceed a predefined threshold",
        "By executing multiple independent model instances and applying a majority vote on the token level",
        "By fine-tuning the base LLM on a larger corpus of Wikipedia articles using contrastive learning"
      ],
      "answer": "By training the generator to dynamically output special reflection tokens that evaluate its own retrieval necessity and output accuracy",
      "explanation": "Self-RAG introduces critique tokens that let the model judge its own generation steps and retrieved passages, ensuring factual grounding on the fly.",
      "difficulty": "hard"
    }
  ]
}
```

## v5 | PEAS descriptions of agents

```text
{"topic": "PEAS Descriptions of Agents", "questions": [{"question": "In the PEAS framework for an autonomous taxi, what does the 'A' stand for and represent?", "options": ["Agent, representing the central processing unit", "Actuators, representing components like steering, accelerator, and brakes", "Actions, representing the set of all legal maneuvers", "Assessment, representing the internal evaluation of safety"], "answer": "Actuators, representing components like steering, accelerator, and brakes", "explanation": "In PEAS, 'A' stands for Actuators, which are the physical mechanisms the agent uses to affect its environment.", "difficulty": "easy"},}, {"question": "When designing a PEAS description for an automated medical diagnosis agent, which of the following best represents the 'Environment'?", "options": ["The patient's vital signs and medical history", "The hospital database, patient symptoms, and lab test results", "The doctors, nurses, and hospital administrators", "The diagnosis algorithm and inference engine"], "answer": "The hospital database, patient symptoms, and lab test results", "explanation": "The environment encompasses the external world with which the agent interacts, including data inputs like symptoms, tests, and databases.", "difficulty": "medium"},}, {"question": "For an automated stock trading agent, which choice correctly pairs a PEAS component with its description?", "options": ["Performance measure: Execution speed of the algorithm", "Environment: Stock market fluctuations, news feeds, and competing traders", "Actuators: Historical stock prices and financial reports", "Sensors: Buying and selling stocks"], "answer": "Environment: Stock market fluctuations, news feeds, and competing traders", "explanation": "The environment includes all external elements the agent operates within and responds to, such as market conditions and news.", "difficulty": "easy"},}, {"question": "Consider an AI agent designed to autonomously clean a cluttered office desk. Which of the following represents the most appropriate 'Performance measure'?", "options": ["The robotic arms, vacuum nozzle, and gripper fingers", "Percentage of trash removed, neatness score, and time taken", "Cameras, tactile sensors, and infrared depth scanners", "The physical desk surface and scattered stationery"], "answer": "Percentage of trash removed, neatness score, and time taken", "explanation": "The performance measure evaluates how well the agent achieves its overarching goals, such as cleanliness and efficiency.", "difficulty": "medium"},}, {"question": "Why is defining the PEAS framework considered a crucial precursor to formulating a rational agent design?", "options": ["It dictates the exact neural network architecture and hyperparameter choices required for implementation.", "It mathematically proves that the agent will achieve complete autonomy in stochastic environments.", "It explicitly separates task-environment constraints from internal software design, preventing subjective metric definitions.", "It replaces the need for state-space search algorithms by automatically generating the transition model."], "answer": "It explicitly separates task-environment constraints from internal software design, preventing subjective metric definitions.", "explanation": "PEAS structures the problem space by clearly delineating Performance, Environment, Actuators, and Sensors before diving into internal algorithmic design.", "difficulty": "hard"}]}
```

## v5 | reactive versus deliberative agents

```text
{
  "topic": "Reactive versus Deliberative Agents in Agentic AI",
  "questions": [
    {
      "question": "What is the primary characteristic of a purely reactive agent?",
      "options": [
        "It maintains a complex internal world model to plan future actions.",
        "It selects actions based entirely on the current percept, without internal state or planning.",
        "It relies on reinforcement learning to optimize a long-term discount factor.",
        "It uses symbolic reasoning and first-order logic for goal deduction."
      ],
      "answer": "It selects actions based entirely on the current percept, without internal state or planning.",
      "explanation": "Purely reactive agents operate on a strict stimulus-response paradigm (condition-action rules) without maintaining an internal model of the world.",
      "difficulty": "easy"
    },
    {
      "question": "Which architecture is most classically associated with deliberative agents?",
      "options": [
        "Subsumption Architecture",
        "Stimulus-Response Reflex Loops",
        "Believe-Desire-Intention (BDI) Architecture",
        "End-to-End Deep Q-Networks"
      ],
      "answer": "Believe-Desire-Intention (BDI) Architecture",
      "explanation": "The BDI architecture models agents using mental attitudes of beliefs, desires, and intentions, which is foundational for deliberative reasoning and planning.",
      "difficulty": "easy"
    },
    {
      "question": "What is a major limitation of deliberative agents compared to reactive agents in highly dynamic environments?",
      "options": [
        "They are incapable of handling multi-step long-term goals.",
        "They suffer from high computational overhead during planning, leading to slow response times.",
        "They cannot integrate any form of symbolic knowledge representation.",
        "They always fail to learn from historical data."
      ],
      "answer": "They suffer from high computational overhead during planning, leading to slow response times.",
      "explanation": "Deliberative agents must search through state spaces and formulate plans, which can be too slow when reacting to fast-changing, real-time environments.",
      "difficulty": "medium"
    },
    {
      "question": "How do hybrid agent architectures attempt to bridge the gap between reactive and deliberative agents?",
      "options": [
        "By completely eliminating the need for any internal state representation.",
        "By replacing all reactive rules with a single monolithic deep neural network.",
        "By layering a deliberative planner on top of a reactive subsystem to handle both rapid reflexes and long-term goals.",
        "By executing all reasoning tasks sequentially using deterministic finite automata."
      ],
      "answer": "By layering a deliberative planner on top of a reactive subsystem to handle both rapid reflexes and long-term goals.",
      "explanation": "Hybrid architectures (like layered architectures) use reactive layers for quick, low-level survival actions and deliberative layers for goal-directed, strategic planning.",
      "difficulty": "medium"
    },
    {
      "question": "In the context of the Brooks Subsumption Architecture, how are agent behaviors structured?",
      "options": [
        "As a sequential pipeline of perceive, think, and act modules.",
        "As a hierarchy of task-accomplishing behaviors where higher levels can suppress or subsume lower level behaviors.",
        "As a centralized utility maximization function evaluated over a time horizon.",
        "As a semantic knowledge graph updated via Bayesian belief revision."
      ],
      "answer": "As a hierarchy of task-accomplishing behaviors where higher levels can suppress or subsume lower level behaviors.",
      "explanation": "Brooks' Subsumption Architecture organizes behavior into asynchronous layers, where higher-level competences can take over control from lower-level reactive layers when necessary.",
      "difficulty": "hard"
    }
  ]
}
```
