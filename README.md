<div align="center">

# 🧪 LLM Evaluation Framework
### Which AI summarizes the news best? Let the data decide.


*A data analytics capstone project by Zoë*

</div>

---

## 📖 The idea

Most people pick an AI tool because it is popular or because a friend recommended it. This project replaces that guesswork with evidence.

Four AI models read the **same 120 news articles**, write their own summaries, and get graded by two different scoring methods. The result is a side-by-side comparison of quality, accuracy, and consistency.

> **Think of it as a standardized test for AI models.**

---

## 🔄 How it works

```mermaid
flowchart LR
    A[📰 120 CNN/DailyMail<br/>articles] --> B[🤖 4 AI models<br/>write summaries]
    B --> C[📏 ROUGE<br/>word overlap]
    B --> D[⚖️ G-Eval<br/>Claude as judge]
    C --> E[📊 final_results.csv]
    D --> E
```

---

## 🥊 The contestants

| Model | Provider | Accessed through |
|:--|:--|:--|
| **Claude** | Anthropic | Anthropic API |
| **DeepSeek** | DeepSeek | DeepSeek API |
| **GPT-OSS** | OpenAI (open-weight) | Groq (`openai/gpt-oss-120b`) |
| **Gemini** | Google | Google AI Studio (`gemini-3.5-flash-lite`) |

---

## 📏 How summaries are scored

| Method | What it measures | Score range |
|:--|:--|:--|
| **ROUGE** (1, 2, L) | How closely the words match a human-written reference summary | 0 to 1 |
| **G-Eval** | An AI judge rates each summary on **coherence**, **relevance**, and **accuracy** | 1 to 10 |

> 🙈 **Fairness note:** the judge sees the article and the summary only. It is never told which model wrote it.

---

## 🏆 Results

*Averages across 120 articles per model.*

| Rank | Model | ROUGE-1 | ROUGE-L | Coherence | Relevance | Accuracy | **G-Eval avg** |
|:--:|:--|:--:|:--:|:--:|:--:|:--:|:--:|
| 🥇 | **Claude** | 0.31 | 0.20 | 8.93 | 8.97 | 8.71 | **8.87** |
| 🥈 | **DeepSeek** | 0.32 | 0.21 | 8.82 | 8.76 | 8.43 | **8.67** |
| 🥉 | **Gemini** | 0.32 | 0.22 | 8.71 | 8.49 | 8.11 | **8.44** |
| 4 | **GPT-OSS** | 0.28 | 0.18 | 8.54 | 8.53 | 7.28 | **8.12** |

*Ranked by G-Eval average.*

### 💡 Key takeaways

- **The AI judge ranked the models Claude, DeepSeek, Gemini, GPT-OSS**, and paired statistical tests showed every one of those differences is reliable.
- **Accuracy was the dividing line.** 22.5% of GPT-OSS summaries scored 6 or below on accuracy, compared with 7.5% for Gemini, 3.3% for DeepSeek, and 0% for Claude.
- **Claude was the most consistent model** (standard deviation 0.26 versus 0.49 to 0.70 for the others).
- **ROUGE could not separate Claude, DeepSeek, and Gemini**, and it barely correlated with the judge's scores (0.14). Word overlap and quality are not the same thing, and ROUGE rewards shorter summaries.

---

## ⚠️ Limitations

- **Claude is both a contestant and the judge**, so its lead over DeepSeek may be partly biased in its own favor. ROUGE, which uses no judge, did not rank Claude first.
- An early version of the pipeline saved 133 duplicated summaries. They were found with a duplicate check, removed, and regenerated, and all results above use the corrected data (see `diagnose.py` and `repair.py`).
- AI judges tend to give high scores, so the gaps between models are small.
- One task (news summarization) and one dataset only.
- Model versions change over time, so results may differ if rerun later.

---

## 🗂️ Project structure

```
llm-project/
├── get_articles.py      # Downloads and cleans the articles
├── get_summaries.py     # Collects summaries from all four models
├── rouge_scores.py      # Word-overlap scoring
├── geval_scores.py      # AI-judge scoring
├── combine_scores.py    # Merges everything into one file
├── diagnose.py          # Checks for repeated summaries
├── repair.py            # Removes repeated summaries and their judge scores
├── report_analysis.py   # Summary statistics, win rates, charts
├── extra_analysis.py    # Length, confidence intervals, significance tests
├── articles.csv         # The 120 cleaned articles
├── master_results.csv   # All 480 summaries
├── rouge_scores.csv     # ROUGE results
├── geval_scores.csv     # G-Eval results
└── final_results.csv    # Final combined results
```

---

## 🚀 Run it yourself

<details>
<summary><b>Click to expand setup steps</b></summary>

**1. Install the libraries**
```bash
pip3 install datasets pandas openai anthropic groq python-dotenv rouge-score
```

**2. Add your API keys**

Create a file named `.env` in the project folder:
```
ANTHROPIC_API_KEY=your_key_here
DEEPSEEK_API_KEY=your_key_here
GROQ_API_KEY=your_key_here
GEMINI_API_KEY=your_key_here
```

**3. Run the scripts in order**
```bash
python3 get_articles.py
python3 get_summaries.py
python3 rouge_scores.py
python3 geval_scores.py
python3 combine_scores.py
```

> 🔒 API keys are never stored in this repository. The `.env` file is excluded with `.gitignore`.

> 💡 The scripts save progress after every step, so if one stops, run it again and it continues where it left off.

</details>

---

## 🛠️ Built with

Python · Pandas · HuggingFace Datasets · ROUGE · Anthropic, DeepSeek, Groq, and Google AI APIs

**Data source:** [CNN/DailyMail dataset](https://huggingface.co/datasets/abisee/cnn_dailymail)

---

<div align="center">

*Built as a capstone project for a master's degree in data analytics.*

</div>
